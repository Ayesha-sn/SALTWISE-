

import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import date

from config import SALINITY_LEVELS
from utils import classify_salinity


# ------------------------------------------------------------------
# 1. SETTINGS
# ------------------------------------------------------------------

FOREST = "#2D5A3D"
OLIVE = "#6B7B3A"
SAND = "#C9B98A"

REVIEW_COLUMNS = [
    "review_status",
    "status",
    "review",
    "needs_review",
]

DATE_COLUMNS = [
    "assessment_date",
    "sample_date",
    "measurement_date",
    "date",
]

# Changes smaller than this are described as unchanged.
UNCHANGED_TOLERANCE = 0.1


# ------------------------------------------------------------------
# 2. SESSION SETUP
# ------------------------------------------------------------------

def setup_session():
    """Follow-up assessments are stored per field for this session only."""

    if "followups" not in st.session_state:
        st.session_state["followups"] = {}

    if "monitoring_flash" not in st.session_state:
        st.session_state["monitoring_flash"] = None


def get_followups(field_id):
    """Get follow-up assessments for the selected field."""

    return st.session_state["followups"].setdefault(
        field_id, []
    )


# ------------------------------------------------------------------
# 3. HELPERS
# ------------------------------------------------------------------

def first_existing(field, columns, default):
    """Return the first available non-empty value from a dataframe row."""

    for column in columns:
        if column in field.index and pd.notna(field[column]):
            return field[column]

    return default


def build_history(field):
    """
    Combine the baseline measurement with follow-ups entered this session.

    The baseline comes from the field dataset. No historical values
    are automatically generated.
    """

    baseline_date = first_existing(
        field,
        DATE_COLUMNS,
        "Not recorded",
    )

    rows = [
        {
            "Assessment": "Baseline",
            "Date": str(baseline_date)[:10],
            "ECe": float(field["ece"]),
            "Notes": "Initial field measurement",
        }
    ]

    for i, entry in enumerate(
        get_followups(field["field_id"]),
        start=1,
    ):
        rows.append(
            {
                "Assessment": f"Follow-up {i}",
                "Date": entry["date"].isoformat(),
                "ECe": entry["ece"],
                "Notes": entry["notes"] or "—",
            }
        )

    history = pd.DataFrame(rows)

    history["Change vs previous"] = history["ECe"].diff()

    # Use the shared classification function from utils.py.
    history["Classification"] = history["ECe"].apply(
        classify_salinity
    )

    return history


# ------------------------------------------------------------------
# 4. CALLBACKS
# ------------------------------------------------------------------

def add_followup(field_id):
    """Save a follow-up assessment in session state."""

    entry = {
        "date": st.session_state[f"fu_date_{field_id}"],
        "ece": round(
            float(st.session_state[f"fu_ece_{field_id}"]),
            2,
        ),
        "notes": st.session_state[f"fu_notes_{field_id}"].strip(),
    }

    followups = get_followups(field_id)

    followups.append(entry)

    # Keep follow-ups in date order.
    followups.sort(key=lambda e: e["date"])

    st.session_state["monitoring_flash"] = (
        "Follow-up assessment recorded for this session. "
        "It has not been saved to the SALTWISE database."
    )


def remove_latest_followup(field_id):
    """Remove the most recently dated follow-up for the selected field."""

    followups = get_followups(field_id)

    if followups:
        followups.pop()

        st.session_state["monitoring_flash"] = (
            "Latest follow-up removed."
        )


# ------------------------------------------------------------------
# 5. FIELD OVERVIEW
# ------------------------------------------------------------------

def show_field_overview(field, history):

    st.subheader(
        f"{field['field_id']} — {field['location']}"
    )

    latest = history["ECe"].iloc[-1]

    delta = None

    if len(history) > 1:
        delta = (
            f"{latest - history['ECe'].iloc[-2]:+.2f} dS/m "
            "vs previous"
        )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Current ECe",
        f"{latest:.2f} dS/m",
        delta=delta,
        delta_color="off",
    )

    col2.metric(
        "Classification",
        classify_salinity(latest),
    )

    # Read the existing review status from the dataframe.
    review_value = first_existing(
        field,
        REVIEW_COLUMNS,
        "Not recorded",
    )

    if isinstance(review_value, bool):
        review_value = (
            "Needs review"
            if review_value
            else "No review needed"
        )

    col3.metric(
        "Review status",
        str(review_value),
    )

    col4.metric(
        "Assessments",
        len(history),
    )


# ------------------------------------------------------------------
# 6. MONITORING CHART
# ------------------------------------------------------------------

def show_chart(history):

    st.subheader("Monitoring History")

    if len(history) == 1:
        st.info(
            "Only the baseline measurement exists so far. "
            "Record a follow-up assessment below to start a trend."
        )

    fig = px.line(
        history,
        x="Assessment",
        y="ECe",
        markers=True,
        text="ECe",
        hover_data={
            "Date": True,
            "Classification": True,
        },
    )

    fig.update_traces(
        line_color=FOREST,
        marker=dict(
            size=10,
            color=FOREST,
        ),
        textposition="top center",
        texttemplate="%{y:.2f}",
    )

    # Add guide lines using the shared configuration thresholds.
    y_max = history["ECe"].max() * 1.25 + 1

    for upper_limit in sorted(SALINITY_LEVELS.values()):

        if upper_limit < y_max:

            fig.add_hline(
                y=upper_limit,
                line_dash="dot",
                line_color=SAND,
                annotation_text=f"{upper_limit} dS/m",
                annotation_position="bottom right",
                annotation_font_color=OLIVE,
            )

    fig.update_layout(
        xaxis_title="Assessment",
        yaxis_title="Soil salinity, ECe (dS/m)",
        yaxis_range=[0, y_max],
        plot_bgcolor="white",
        paper_bgcolor="white",
    )

    fig.update_xaxes(
        categoryorder="array",
        categoryarray=history["Assessment"].tolist(),
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
    )

    st.caption(
        "Dotted lines mark salinity class boundaries. "
        "Only real entries are plotted: the baseline from the dataset "
        "and any follow-ups you record."
    )


# ------------------------------------------------------------------
# 7. PROGRESS INTERPRETATION
# ------------------------------------------------------------------

def show_interpretation(history):

    st.subheader("Progress Interpretation")

    if len(history) < 2:
        st.write(
            "Record at least one follow-up to compare assessments."
        )
        return

    previous = history["ECe"].iloc[-2]
    latest = history["ECe"].iloc[-1]

    change = latest - previous

    if abs(change) < UNCHANGED_TOLERANCE:

        message = (
            f"➡️ **Unchanged.** ECe is {latest:.2f} dS/m, "
            f"effectively the same as the previous assessment "
            f"({previous:.2f} dS/m)."
        )

    elif change > 0:

        message = (
            f"⬆️ **Increased** by {change:.2f} dS/m, from "
            f"{previous:.2f} to {latest:.2f} dS/m."
        )

    else:

        message = (
            f"⬇️ **Decreased** by {abs(change):.2f} dS/m, from "
            f"{previous:.2f} to {latest:.2f} dS/m."
        )

    st.info(message)

    st.caption(
        "A single change between two measurements is not proof of a trend. "
        "ECe can vary with sampling location, soil moisture and season, so "
        "comparisons are most reliable when measured the same way each time."
    )


# ------------------------------------------------------------------
# 8. ASSESSMENT HISTORY TABLE
# ------------------------------------------------------------------

def show_history_table(history):

    st.subheader("Assessment History")

    st.dataframe(
        history,
        use_container_width=True,
        hide_index=True,
        column_config={
            "ECe": st.column_config.NumberColumn(
                "ECe (dS/m)",
                format="%.2f",
            ),
            "Change vs previous": st.column_config.NumberColumn(
                "Change vs previous (dS/m)",
                format="%+.2f",
            ),
        },
    )


# ------------------------------------------------------------------
# 9. FOLLOW-UP ASSESSMENT FORM
# ------------------------------------------------------------------

def show_followup_form(field_id):

    st.subheader("Record a Follow-up Assessment")

    with st.form(
        f"followup_form_{field_id}",
        clear_on_submit=True,
    ):

        st.date_input(
            "Assessment date",
            value=date.today(),
            max_value=date.today(),
            key=f"fu_date_{field_id}",
        )

        st.number_input(
            "New ECe measurement (dS/m)",
            min_value=0.0,
            max_value=50.0,
            value=0.0,
            step=0.1,
            format="%.2f",
            key=f"fu_ece_{field_id}",
        )

        st.text_area(
            "Observation or notes (optional)",
            placeholder=(
                "e.g. Sampled near the irrigation channel after rain"
            ),
            key=f"fu_notes_{field_id}",
        )

        st.form_submit_button(
            "Add assessment",
            on_click=add_followup,
            args=(field_id,),
        )

    # Display feedback from the form callback.
    flash = st.session_state["monitoring_flash"]

    if flash:
        st.success(flash)
        st.session_state["monitoring_flash"] = None

    st.button(
        "Remove latest follow-up",
        on_click=remove_latest_followup,
        args=(field_id,),
        disabled=not get_followups(field_id),
        key=f"remove_followup_{field_id}",
    )


# ------------------------------------------------------------------
# 10. MAIN PAGE
# ------------------------------------------------------------------

def show_progress_monitoring(df):

    setup_session()

    st.title("📈 Progress Monitoring")

    st.write(
        "Track how soil salinity changes in a field by recording "
        "follow-up assessments over time."
    )

    st.info(
        "The baseline is the field measurement in the SALTWISE prototype "
        "dataset. Follow-up assessments you enter are kept for this session "
        "only and are not saved to the database."
    )

    st.divider()

    # Prevent errors when no field records are available.
    if df.empty:
        st.info(
            "No field records available for monitoring."
        )
        return

    selected_field = st.selectbox(
        "Select a field",
        df["field_id"].tolist(),
    )

    field = df[
        df["field_id"] == selected_field
    ].iloc[0]

    history = build_history(field)

    # Field overview
    show_field_overview(
        field,
        history,
    )

    st.divider()

    # Chart and interpretation
    show_chart(history)

    show_interpretation(history)

    st.divider()

    # Assessment history
    show_history_table(history)

    st.divider()

    # Add or remove follow-up assessments
    show_followup_form(selected_field)

    st.caption(
        "Prototype only: follow-up entries are not verified or permanently "
        "stored, and should not be treated as official field records."
    )
