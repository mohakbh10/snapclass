import streamlit as st

from src.components.dialog_attendance_results import attendance_result_dialog
from src.components.dialog_add_photo import add_photos_dialog
from src.components.dialog_create_subject import create_subject_dialog
from src.ui.base_layout import style_background_dashboard, style_base_layout
from src.components.header import header_dashboard
from src.components.footer import footer_dashboard
from src.components.subject_card import subject_card
from src.components.dialog_share_subject import share_subject_dialog
from src.database.db import (
    check_teacher_exists,
    create_teacher,
    teacher_login,
    get_teacher_subjects,
    get_attendance_for_teacher,
)

from src.pipelines.face_pipeline import predict_attendance
import numpy as np
from src.database.config import supabase
from datetime import datetime

from src.components.dialog_voice_attendance import voice_attendance_dialog
from src.session_state import clear_attendance_state, clear_user_state, clear_voice_attendance_state

import pandas as pd

def teacher_screen():
    style_background_dashboard()
    style_base_layout()
    if "teacher_data" in st.session_state:
        teacher_dashboard()
    elif 'teacher_login_type' not in st.session_state or st.session_state.teacher_login_type=="login":
        teacher_screen_login()
    elif st.session_state.teacher_login_type == "register":
        teacher_screen_register()
    

def teacher_dashboard():
    teacher_data = st.session_state.teacher_data
    c1, c2 = st.columns(2, vertical_alignment='center', gap='xxlarge')

    with c1:
        header_dashboard()

    with c2:
        st.subheader("Welcome, " + teacher_data['name'] + "!", text_alignment='center')

        if st.button("Logout",type='secondary',key='loginbackbtn',shortcut="ctrl+backspace",):
            clear_user_state(st.session_state)
            st.rerun()

    st.space()

    if "current_teacher_tab" not in st.session_state:
        st.session_state.current_teacher_tab = 'take_attendance'

    tab1, tab2, tab3 = st.columns(3)


    with tab1:

        type1 = "primary" if st.session_state.current_teacher_tab == 'take_attendance' else "tertiary"

        if st.button('Take Attendance',type=type1, width='stretch', icon=':material/ar_on_you:'):
            st.session_state.current_teacher_tab = 'take_attendance'
            st.rerun()



    with tab2:

        type2 = "primary" if st.session_state.current_teacher_tab == 'manage_subjects' else "tertiary"

        if st.button('Manage Subjects', type=type2, width='stretch', icon=':material/book_ribbon:'):
            st.session_state.current_teacher_tab = 'manage_subjects'
            st.rerun()



    with tab3:

        type3 = "primary" if st.session_state.current_teacher_tab == 'attendance_records' else "tertiary"

        if st.button('Attendance Records',type=type3, width='stretch', icon=':material/cards_stack:'):
            st.session_state.current_teacher_tab = 'attendance_records'
            st.rerun()

    st.divider()

    if st.session_state.current_teacher_tab == "take_attendance":
        teacher_tab_take_attendance()

    if st.session_state.current_teacher_tab == "manage_subjects":
        teacher_tab_manage_subjects()

    if st.session_state.current_teacher_tab == "attendance_records":
        teacher_tab_attendance_records()

    footer_dashboard()
    
def teacher_tab_take_attendance():
    teacher_id = st.session_state.teacher_data['teacher_id']
    st.header('Take AI Attendance')

    if 'attendance_images' not in st.session_state:
        st.session_state.attendance_images = []

    subjects = get_teacher_subjects(teacher_id)

    if not subjects:
        st.warning('You havent created any subjects yet! Please create one to begin!')
        return

    subject_options = {f"{s['name']} - {s['subject_code']}": s['subject_id'] for s in subjects}

    col1, col2 = st.columns([3,1], vertical_alignment='bottom')

    with col1:
        selected_subject_label = st.selectbox('Select Subject', options=list(subject_options.keys()))

    with col2:
        if st.button('Add Photos', type='primary', icon=':material/photo_prints:', width='stretch'):
            add_photos_dialog()

    selected_subject_id = subject_options[selected_subject_label]
    if st.session_state.get('attendance_subject_id') != selected_subject_id:
        clear_attendance_state(st.session_state)
        st.session_state['attendance_subject_id'] = selected_subject_id

    st.divider()

    if st.session_state.attendance_images:
        st.header('Added Photos')
        gallery_cols = st.columns(4)

        for idx, img in enumerate(st.session_state.attendance_images):
            with gallery_cols[idx % 4 ]:
                st.image(img, width='stretch', caption=f'Photo {idx+1}')

    has_photos = bool(st.session_state.attendance_images)

    c1, c2, c3 = st.columns(3)

    with c1:
        if st.button('Clear all photos', width='stretch', type='tertiary', icon=':material/delete:', disabled=not has_photos):
            st.session_state.attendance_images = []
            st.rerun()


    with c2:
        
        if st.button('Run Face Analysis', width='stretch', type='secondary', icon=':material/analytics:', disabled=not has_photos):
            with st.spinner('Deep scanning classroom photos...'):
                all_detected_ids = {}

                for idx, img in enumerate(st.session_state.attendance_images):
                    img_np = np.array(img.convert('RGB'))
                    detected, _, _ = predict_attendance(img_np)


                    if detected:
                        for sid in detected.keys():
                            student_id = int(sid)

                            all_detected_ids.setdefault(student_id, []).append(f"Photo {idx+1}")

                enrolled_res = supabase.table('subject_students').select("*, students(*)").eq('subject_id',selected_subject_id ).execute()
                enrolled_students = enrolled_res.data

                if not enrolled_students:
                    st.warning('No students enrolled in this course')
                    return

                else:
                    results, attendance_to_log = [], []

                    current_timestamp = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")

                    for node in enrolled_students:
                        student = node['students']
                        sources = all_detected_ids.get(int(student['student_id']), [])
                        is_present = len(sources) > 0

                        results.append({
                            "Name": student['name'],
                            "ID": student['student_id'],
                            "Source": ", ".join(sources) if is_present else "--",
                            "Status": "✅ Present" if is_present else "❌ Absent"
                        })

                        attendance_to_log.append({
                            'student_id': student['student_id'],
                            'subject_id': selected_subject_id,
                            'timestamp': current_timestamp,
                            'is_present': bool(is_present)
                        })

                attendance_result_dialog(pd.DataFrame(results), attendance_to_log)
    with c3:
        if st.button('Use Voice Attendance', type='primary', width='stretch', icon=':material/mic:'):
            clear_voice_attendance_state(st.session_state)
            voice_attendance_dialog(selected_subject_id)




def teacher_tab_manage_subjects():
    teacher_id = st.session_state.teacher_data['teacher_id']

    col1, col2 = st.columns(2)
    with col1:
        st.header('Manage Subjects', width='stretch')
    with col2:

        if st.button('Create New Subject', width='stretch'):
            create_subject_dialog(teacher_id)

    # LIST all SUBJECTS
    subjects = get_teacher_subjects(teacher_id)

    if subjects:
        for sub in subjects:

            stats = [
                ("👥", "Students", sub['total_students']),
                ("📦", "Classes", sub['total_classes']),
            ]

            def share_btn():
                if st.button(f"Share Code: {sub['name']}", key=f"share_{sub['subject_code']}", icon=":material/share:"):
                    share_subject_dialog(sub['name'], sub['subject_code'])

            st.space()

            subject_card(
                name = sub['name'],
                code = sub['subject_code'],
                section = sub['section'],
                stats=stats,
                footer_callback=share_btn
            )

    else:
        st.info("NO SUBJECTS FOUND. CREATE ONE ABOVE")            
def teacher_tab_attendance_records():
    st.header('Attendance Records')

    teacher_id = st.session_state.teacher_data['teacher_id']

    records = get_attendance_for_teacher(teacher_id)

    if not records:
        st.info('No attendance sessions have been recorded yet.')
        return
    
    data = []

    for r in records:
        ts = r.get('timestamp')

        data.append({
            "ts_group": ts.split(".")[0] if ts else None, #grouping timestamp by second to aggregate attendance records for the same class session together, since multiple students will have the same timestamp for a given attendance session, we can use this to group them together and display attendance stats for each session
            "Time": datetime.fromisoformat(ts).strftime("%Y-%m-%d %I:%M %p") if ts else "N'A", #formatting the timestamp into a more readable format for display purposes, showing date and time in 12-hour format with AM/PM
            "Subject": r['subjects']['name'], #displaying the subject name associated with each attendance record for better readability, instead of just showing subject_id, we can show the actual name of the subject which is more meaningful to the teacher when reviewing attendance records
            "Subject Code":r['subjects']['subject_code'], #including the subject code in the attendance records display to provide additional context and make it easier for teachers to quickly identify which subject the attendance record belongs to, especially if they have multiple subjects with similar names. This allows for better organization and clarity when reviewing past attendance sessions.
            "is_present": bool(r.get('is_present', False)) #indicating whether the student was marked as present or absent in each attendance record, this will be used to calculate attendance statistics such as total students present and total students absent for each class session when we group the records together
        }) #summary- group records by timestamp, subject, and subject code, and count how many students were present in each group. This will allow us to display attendance stats for each class session


    df = pd.DataFrame(data)



    summary = (
        df.groupby(['ts_group', 'Time', 'Subject', 'Subject Code'])
        .agg(
            Present_Count = ('is_present', 'sum'), #counting the number of students marked as present in each group to calculate the total number of students present for each class session, this is done by summing the boolean values in the 'is_present' column where True is treated as 1 and False is treated as 0, so we get a count of how many students were present in each session
            Total_Count =('is_present', 'count') #counting the total number of attendance records in each group to calculate the total number of students for each class session, this is done by counting the number of entries in the 'is_present' column for each group, which gives us the total number of students that were marked as either present or absent in each session. This is important for calculating attendance percentages and understanding overall attendance for each class session
        ).reset_index()

    )

    summary['Attendance Stats'] = (
        "✅ " + summary['Present_Count'].astype(str) + " /" #creating a new column 'Attendance Stats' in the summary dataframe to display the attendance statistics for each class session in a more readable format, showing the number of students present out of the total number of students for each session, this is done by concatenating the 'Present_Count' and 'Total_Count' values into a string format like "✅ 15 / 20 Students" which indicates that 15 out of 20 students were present in that session, providing a quick visual representation of attendance for each class session when reviewing past records
        + summary['Total_Count'].astype(str) + ' Students' #final format of the 'Attendance Stats' column will look like "✅ 15 / 20 Students" which indicates that 15 out of 20 students were present in that session, providing a quick visual representation of attendance for each class session when reviewing past records
    )

    display_df = ( summary.sort_values(by='ts_group' ,ascending=False)
                    [['Time', 'Subject', 'Subject Code', 'Attendance Stats']]
                )
    #displaying the attendance records in a table format sorted by timestamp in descending order to show the most recent attendance sessions at the top, and only showing relevant columns such as Time, Subject, Subject Code, and Attendance Stats for better readability and easier review of past attendance records by the teacher. This allows teachers to quickly scan through their attendance history and see how each class session's attendance was without being overwhelmed by too much information.
    
    st.dataframe(display_df, width='stretch', hide_index=True)


def login_teacher(username, password):
    if not username or not password:
        return False
    
    teacher = teacher_login(username, password)
    if teacher:
        st.session_state.user_role = 'teacher'
        st.session_state.teacher_data = teacher
        st.session_state.is_logged_in = True
        return True
    return False


def teacher_screen_login():

    c1, c2 = st.columns(2, vertical_alignment='center', gap='xxlarge')

    with c1:
        header_dashboard()

    with c2:
        if st.button(
            "Go back to Home",
            type='secondary',
            key='loginbackbtn',
            shortcut="ctrl+backspace",
        ):
            st.session_state['login_type'] = None
            st.rerun()

    st.header('Login using password', text_alignment='center')

    st.space()
    st.space()

    teacher_username = st.text_input(
        "Enter username",
        placeholder='ananyaroy'
    )

    teacher_pass = st.text_input(
        "Enter password",
        type='password',
        placeholder="Enter password"
    )

    st.divider()

    btnc1, btnc2 = st.columns(2)

    with btnc1:
        if st.button('Login',icon=':material/passkey:',shortcut='control+enter',width='stretch'):
            if login_teacher(teacher_username, teacher_pass):
                st.toast("Welcome back, " + teacher_username + "!", icon="👋")
                import time
                time.sleep(1)
                st.rerun()
            else:
                st.error("Invalid username or password")


    with btnc2:
        if st.button('Register Instead',type="primary",icon=':material/passkey:',width='stretch'):
            st.session_state.teacher_login_type = "register"
    footer_dashboard()

def register_teacher(teacher_username, teacher_name, teacher_pass, teacher_pass_confirm):
    teacher_username = teacher_username.strip()
    teacher_name = teacher_name.strip()
    if not teacher_username or not teacher_pass or not teacher_name:
        return False, "Please fill all the fields"
    if len(teacher_pass.encode("utf-8")) > 72:
        return False, "Password must be 72 UTF-8 bytes or fewer. Please choose a shorter password."
    if teacher_pass != teacher_pass_confirm:
        return False, "Passwords do not match"
    try:
        if check_teacher_exists(teacher_username):
            return False, "Username already taken, please choose another one"
        create_teacher(teacher_username, teacher_pass, teacher_name)
        return True, "Teacher registered successfully, please login now"
    except Exception:
        return False, "Registration could not be completed. Try again or choose another username."

def teacher_screen_register():

    c1, c2 = st.columns(2, vertical_alignment='center', gap='xxlarge')

    with c1:
        header_dashboard()

    with c2:
        if st.button("Go back to Home",type='secondary',key='registerbackbtn',shortcut="ctrl+backspace",):
            st.session_state['login_type'] = None
            st.rerun()

    st.header('Register your teacher profile')

    st.space()
    st.space()

    teacher_username = st.text_input(
        "Enter username",
        placeholder='ananyaroy'
    )
    teacher_name= st.text_input(
        "Enter name",
        placeholder='Ananya Roy'
    )
    teacher_pass = st.text_input(
        "Enter password",
        type='password',
        placeholder="Enter password" 
    )
    teacher_pass_confirm = st.text_input(
        "Confirm password",
        type='password',    
        placeholder="Confirm password"
    )
    st.divider()
    btnc1, btnc2 = st.columns(2)
    with btnc1:
        if st.button('Register Now',icon=':material/passkey:',shortcut='control+enter',width='stretch'):
            success,message = register_teacher(teacher_username, teacher_name, teacher_pass, teacher_pass_confirm)
            if success:
                st.success(message)
                import time
                time.sleep(2)
                st.session_state.teacher_login_type = "login"
                st.rerun()
            else:
                st.error(message)

    with btnc2:
        if st.button('Login Instead',type="primary",icon=':material/passkey:',width='stretch'):
            st.session_state.teacher_login_type = "login"
