
import streamlit as st
import pandas as pd
import plotly.express as px


def show_progress_monitoring(df):

    st.title("📈 Progress Monitoring")

    st.write(
        "Track changes in soil salinity and explore "
        "long-term field conditions."
    )

    st.info(
        "The assessment history below is illustrative "
        "demonstration data, not actual historical measurements."
    )

    st.divider()

    selected_field = st.selectbox(
        "Select a field",
        df["field_id"].tolist()
    )

    field = df[df["field_id"] == selected_field].iloc[0]

    st.subheader(
        f"{field['field_id']} — {field['location']}"
    )

    # Illustrative historical measurements
    history = pd.DataFrame({
        "Date": [
            "2026-03-10",
            "2026-06-10",
            "2026-09-10",
            "2026-12-10"
        ],
        "ECe": [
            field["ece"] + 2.0,
            field["ece"] + 1.2,
            field["ece"] + 0.5,
            field["ece"]
        ]
    })

    history["Date"] = pd.to_datetime(history["Date"])

    st.metric(
        "Latest Soil Salinity",
        f"{field['ece']} dS/m"
    )

    st.subheader("Soil Salinity Trend")

    fig = px.line(
        history,
        x="Date",
        y="ECe",
        markers=True,
        title="Illustrative ECe Trend"
    )

    fig.update_layout(
        xaxis_title="Assessment Date",
        yaxis_title="Soil Salinity (dS/m)",
        plot_bgcolor="white",
        paper_bgcolor="white"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.subheader("Assessment History")

    st.dataframe(
        history,
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        "Illustrative values are generated for the prototype "
        "to demonstrate how monitoring could work. "
        "They must not be interpreted as evidence of actual "
        "soil improvement."
    )
