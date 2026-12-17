

import streamlit as st
import pandas as pd

from styles import apply_custom_styles
from sample_data import get_sample_fields
from database import (
    initialise_database,
    save_sample_fields,
    get_all_fields,
    get_connection
)
# Load regional GIS salinity results
gis_data = pd.read_csv("data/wrm_salinity_by_category.csv")

# Remove summary row
gis_data = gis_data[gis_data["CATEGORY"] != "TOTAL"].copy()

from utils import (
    add_salinity_classification,
    needs_further_assessment
)
from views.overview import show_overview
from views.land_passport import show_land_passport
from views.management_pathways import show_management_pathways
from views.progress_monitoring import show_progress_monitoring
from views.community_action import show_community_action
from views.regional_map import render_regional_map
from sidebar_farm import decorate_sidebar


# 1. Configure the application
st.set_page_config(
    page_title="SALTWISE",
    page_icon="🌱",
    layout="wide"
)

# 2. Apply visual styling
apply_custom_styles()

# 3. Initialise database
initialise_database()

# Load sample data if the database is empty
conn = get_connection()

field_count = conn.execute(
    "SELECT COUNT(*) FROM fields"
).fetchone()[0]

conn.close()

if field_count == 0:
    sample_df = get_sample_fields()
    save_sample_fields(sample_df)

# 4. Retrieve and process field data
df = get_all_fields()

df = add_salinity_classification(df)

df["needs_review"] = df.apply(
    needs_further_assessment,
    axis=1
)

# 5. Sidebar navigation
# 5. Sidebar navigation
with st.sidebar:
    st.title("🌱 SALTWISE")

    st.caption("Soil Intelligence Platform")

    st.divider()

    selected_page = st.radio(
        "NAVIGATION",
        [
            "Overview",
            "Regional Soil Salinity Map",
            "Land Passport",
            "Management Pathways",
            "Progress Monitoring",
            "Community Action"
        ]
    )

    st.divider()

    st.caption("Al Dhafra | Environment Track")

decorate_sidebar()


# 6. Display selected page
if selected_page == "Overview":
    show_overview(df, gis_data)

elif selected_page == "Land Passport":
    show_land_passport(df)

elif selected_page == "Management Pathways":
    show_management_pathways(df)

elif selected_page == "Progress Monitoring":
    show_progress_monitoring(df)

elif selected_page == "Community Action":
    show_community_action()

elif selected_page == "Regional Soil Salinity Map":
    render_regional_map()

    