import streamlit as st

def style_background_home():
    st.markdown("""
    <style>
        .stApp {
            background: #5865F2 !important;
        }

        /* Keep the two portal choices card-like without affecting nested columns elsewhere. */
        .stApp [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
            background: #E0E3FF !important;
            padding: clamp(1.25rem, 4vw, 2.5rem) !important;
            border-radius: 1.5rem !important;
            border: 1px solid rgba(35, 43, 43, 0.12);
        }

        /* Portal cards are light even when the browser prefers a dark theme. */
        .stApp [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] h1,
        .stApp [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] h2,
        .stApp [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] h3,
        .stApp [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] p {
            color: #263243 !important;
        }

        @media (max-width: 640px) {
            .block-container {
                padding-left: 1rem !important;
                padding-right: 1rem !important;
            }
        }
    </style>
                """

    ,unsafe_allow_html=True)


def style_background_dashboard():
    st.markdown("""
    <style>

        .stApp{
                background: #E0E3FF !important;
                }
    </style>
                """

    ,unsafe_allow_html=True)

def style_base_layout():
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Climate+Crisis:YEAR@1979&family=Montserrat:ital,wght@0,100..900;1,100..900&display=swap');            
    @import url('https://fonts.googleapis.com/css2?family=Climate+Crisis:YEAR@1979&family=Montserrat:ital,wght@0,100..900;1,100..900&family=Outfit:wght@100..900&display=swap');
                
        /* Hide top bar of default Streamlit layout */
            #MainMenu, footer, header {
                visibility: hidden;
            }
                
            .block-container {
                max-width: 1100px;
                padding: 1rem 1.5rem 2rem !important;
            }
                
            h1{
                font-family: 'Climate Crisis', sans-serif !important;
                font-size: 3.5rem !important;
                line-height: 1.1 !important;
                margin-bottom: 0rem !important;
            }
            h2{
                font-family: 'Climate Crisis', sans-serif !important;
                color: #232b2b;
                font-size: 2rem !important;
                line-height: 0.9 !important;
                margin-bottom: 0rem !important;
            }
                
            h3, h4, p{
                font-family: 'Outfit', sans-serif;
                }
            button{
                border-radius: 1.5rem !important;
                background-color: #5865F2 !important;
                color: white !important;
                padding: 10px 20px !important;
                border: none !important;
                transition: background-color 0.2s ease, box-shadow 0.2s ease !important;
                }
            button[kind="secondary"]{
                border-radius: 1.5rem !important;
                background-color: #EB459E !important;
                color: white !important;
                padding: 10px 20px !important;
                border: none !important;
                transition: background-color 0.2s ease, box-shadow 0.2s ease !important;
                }
            button[kind="tertiary"]{
                border-radius: 1.5rem !important;
                background-color: black !important;
                color: white !important;
                padding: 10px 20px !important;
                border: none !important;
                transition: background-color 0.2s ease, box-shadow 0.2s ease !important;
                }
            /* Use shadow for feedback so hover does not resize buttons or move nearby content. */
            button:hover{
                box-shadow: 0 4px 12px rgba(35, 43, 43, 0.18) !important;
                }
    </style>
                """

    ,unsafe_allow_html=True)
