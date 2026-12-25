ATTENDANCE_STATE_KEYS = (
    "attendance_images",
    "attendance_subject_id",
    "voice_attendance_results",
    "voice_attendance_no_match_review",
    "photo_tab",
    "dialog_cam_last_bytes",
    "dialog_upload_last_names",
    "dialog_cam",
    "dialog_upload",
)

USER_STATE_KEYS = (
    "student_data",
    "teacher_data",
    "is_logged_in",
    "user_role",
    "teacher_login_type",
    "current_teacher_tab",
)


def clear_voice_attendance_state(session_state):
    # Streamlit's session-state proxy supports mapping deletion but not dict.pop.
    for key in ("voice_attendance_results", "voice_attendance_no_match_review"):
        if key in session_state:
            del session_state[key]


def clear_attendance_state(session_state):
    for key in ATTENDANCE_STATE_KEYS:
        if key in session_state:
            del session_state[key]


def clear_user_state(session_state):
    for key in USER_STATE_KEYS:
        if key in session_state:
            del session_state[key]
    clear_attendance_state(session_state)
