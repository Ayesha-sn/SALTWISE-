
import streamlit as st
from config import COLORS


def apply_custom_styles():
    st.markdown(
        f"""
        <style>
        /* Main application background */
        .stApp {{
            background-color: {COLORS["offwhite"]};
            color: {COLORS["text"]};
        }}

        /* Main content area */
        .block-container {{
            padding-top: 2rem;
            padding-bottom: 3rem;
            max-width: 1200px;
        }}

        /* Sidebar */
        [data-testid="stSidebar"] {{
            background-color: {COLORS["forest"]};
        }}

        [data-testid="stSidebar"] * {{
            color: white;
        }}

        /* Metric cards */
        [data-testid="stMetric"] {{
            background-color: white;
            border: 1px solid {COLORS["border"]};
            padding: 18px;
            border-radius: 12px;
        }}

        /* Buttons */
        .stButton > button {{
            background-color: {COLORS["forest"]};
            color: white;
            border-radius: 8px;
            border: none;
            padding: 0.5rem 1rem;
        }}

        .stButton > button:hover {{
            background-color: {COLORS["olive"]};
            color: white;
            border: none;
        }}

        /* Headings */
        h1, h2, h3 {{
            color: {COLORS["forest"]};
        }}

        /* Dividers */
        hr {{
            border-color: {COLORS["border"]};
        }}
        </style>
        """,
        unsafe_allow_html=True
    )
