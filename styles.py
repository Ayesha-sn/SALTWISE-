import streamlit as st
from config import COLORS


def apply_custom_styles():
    st.markdown(
        """
        <style>
        /* Overall application */
        .stApp {
            background-color: #F7F8F6;
            color: #26332D;
        }

        /* Main content */
        .block-container {
            padding-top: 2.2rem;
            padding-bottom: 3rem;
            max-width: 1350px;
        }

        /* Light sidebar */
        [data-testid="stSidebar"] {
            background-color: #FFFFFF;
            border-right: 1px solid #E3E8E3;
        }

        [data-testid="stSidebar"] * {
            color: #26332D;
        }

        /* Sidebar navigation */
        [data-testid="stSidebar"] [data-testid="stRadio"] label {
            font-size: 0.95rem;
        }

        /* Cleaner metric styling */
        [data-testid="stMetric"] {
            background-color: #FFFFFF;
            border: 1px solid #E3E8E3;
            padding: 16px 18px;
            border-radius: 8px;
        }

        [data-testid="stMetricLabel"] {
            color: #68766D;
            font-size: 0.85rem;
        }

        [data-testid="stMetricValue"] {
            color: #26332D;
            font-weight: 600;
        }

        /* Buttons */
        .stButton > button {
            background-color: #557C63;
            color: white;
            border-radius: 6px;
            border: none;
        }

        .stButton > button:hover {
            background-color: #3F654D;
            color: white;
        }

        /* Headings */
        h1, h2, h3 {
            color: #26332D;
            font-weight: 600;
        }

        /* Captions */
        [data-testid="stCaptionContainer"] {
            color: #718078;
        }

        /* Dividers */
        hr {
            border-color: #E3E8E3;
        }
        </style>
        """,
        unsafe_allow_html=True
    )
