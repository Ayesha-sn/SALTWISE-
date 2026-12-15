
import streamlit as st


def show_land_passport(df):

    st.title("🌾 Digital Land Passport")

    st.write(
        "Explore individual field profiles and their soil conditions."
    )

    st.divider()

    # Select a field
    field_ids = df["field_id"].tolist()

    selected_field = st.selectbox(
        "Select a field",
        field_ids
    )

    # Retrieve the selected field
    field = df[df["field_id"] == selected_field].iloc[0]

    st.subheader(
        f"Field {field['field_id']} — {field['location']}"
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("Soil Salinity (ECe)", f"{field['ece']} dS/m")
    col2.metric("Water Salinity (ECw)", f"{field['ecw']} dS/m")
    col3.metric("Salinity Level", field["salinity_level"])

    st.divider()

    st.subheader("🪪 Passport Progress")

    total_fields = len(df)

    st.caption(
    f"Field profiles available to explore: {total_fields}"
)

    st.progress(1 / total_fields if total_fields > 0 else 0)

    st.info(
    f"🌱 You are viewing field {selected_field}. "
    "Each field profile is a step towards understanding "
    "regional soil conditions."
)


    st.subheader("Field Information")

    info_col1, info_col2 = st.columns(2)

    with info_col1:
        st.write(f"**Location:** {field['location']}")
        st.write(f"**Crop:** {field['crop']}")
        st.write(f"**Land Use:** {field['land_use']}")

    with info_col2:
        st.write(f"**Drainage:** {field['drainage']}")
        st.write(f"**Field ID:** {field['field_id']}")
        st.write("**Data Type:** Demonstration data")

    st.divider()

    with st.container(border=True):
        st.subheader("💡 Did You Know?")
        st.write(
        "Soil salinity is commonly assessed using electrical "
        "conductivity (ECe). Higher ECe values indicate more "
        "dissolved salts in the soil."
    )

        st.caption(
        "Why it matters: High soil salinity can make it harder "
        "for plants to absorb water."
    )

    st.subheader("Assessment Status")

    if field["needs_review"]:
        st.warning(
            "This field requires further assessment. "
            "Review its salinity measurement and drainage condition."
        )
    else:
        st.success(
            "No automatic review flag was triggered by "
            "the current screening rules."
        )

    st.caption(
        "These are fictional demonstration records. "
        "Screening classifications do not replace laboratory "
        "testing or expert agronomic assessment."
    )
