
import math
from datetime import date

import pandas as pd
import plotly.express as px
import streamlit as st

from views import theme
from config import SALINITY_LEVELS
from utils import classify_salinity

REVIEW_COLUMNS = ["review_status", "status", "review", "needs_review"]
DATE_COLUMNS = ["assessment_date", "sample_date", "measurement_date", "date"]
# Changes smaller than this are described as unchanged.
UNCHANGED_TOLERANCE = 0.1


def setup_session():
    st.session_state.setdefault("followups", {})
    st.session_state.setdefault("monitoring_flash", None)


def get_followups(field_id):
    return st.session_state["followups"].setdefault(field_id, [])


def first_existing(field, columns, default):
    for column in columns:
        if column in field.index and pd.notna(field[column]):
            return field[column]
    return default


def build_history(field):
    """Dataset baseline plus this session's follow-ups. Nothing is invented."""
    rows = [{"Assessment": "Baseline",
             "Date": str(first_existing(field, DATE_COLUMNS, "Not recorded"))[:10],
             "ECe": float(field["ece"]),
             "Notes": "Initial field measurement"}]
    for i, entry in enumerate(get_followups(field["field_id"]), start=1):
        rows.append({"Assessment": f"Follow-up {i}",
                     "Date": entry["date"].isoformat(),
                     "ECe": entry["ece"], "Notes": entry["notes"] or "—"})
    history = pd.DataFrame(rows)
    history["Change vs previous"] = history["ECe"].diff()
    history["Classification"] = history["ECe"].apply(classify_salinity)
    return history


def add_followup(field_id):
    value = st.session_state[f"fu_ece_{field_id}"]
    if value is None:
        st.session_state["monitoring_flash"] = (
            "warning", "Enter an ECe measurement. Nothing was recorded.")
        return
    followups = get_followups(field_id)
    followups.append({
        "date": st.session_state[f"fu_date_{field_id}"],
        "ece": round(float(value), 2),
        "notes": st.session_state[f"fu_notes_{field_id}"].strip()})
    followups.sort(key=lambda e: e["date"])
    st.session_state["monitoring_flash"] = (
        "success", "Follow-up assessment recorded for this session. "
        "It has not been saved to the SALTWISE database.")


def remove_latest_followup(field_id):
    followups = get_followups(field_id)
    if followups:
        followups.pop()
        st.session_state["monitoring_flash"] = (
            "success", "Latest follow-up removed.")


def show_field_overview(field, history):
    theme.section("Field overview",
                  f"{field['field_id']} — {field['location']}")
    latest, first = history["ECe"].iloc[-1], history["ECe"].iloc[0]
    if len(history) > 1:
        note = f"{latest - history['ECe'].iloc[-2]:+.2f} dS/m vs previous"
        since = f"{latest - first:+.2f} dS/m"
    else:
        note, since = "Baseline only", "—"
    review = first_existing(field, REVIEW_COLUMNS, "Not recorded")
    # also catches the NumPy booleans that pandas returns
    if pd.api.types.is_bool(review):
        review = "Needs review" if review else "No review needed"
    theme.cards([
        ("Current ECe", f"{latest:.2f} dS/m", note),
        ("Classification", classify_salinity(latest), "Latest reading"),
        ("Since baseline", since, f"Baseline {first:.2f} dS/m"),
        ("Review status", review, "From the field dataset"),
        ("Assessments", len(history), "Including baseline"),
    ])


def show_chart(history):
    theme.section("Trend", "Monitoring History")
    if len(history) == 1:
        st.info("Only the baseline measurement exists so far. Record a "
                "follow-up assessment below to start a trend.")
    fig = px.line(history, x="Assessment", y="ECe", markers=True, text="ECe",
                  hover_data={"Date": True, "Classification": True})
    fig.update_traces(
        line=dict(color=theme.FOREST, width=3),
        marker=dict(size=13, color=theme.FOREST,
                    line=dict(width=3, color="#FFFDF8")),
        textposition="top center", texttemplate="%{y:.2f}",
        cliponaxis=False)

    # Shaded salinity classes from the shared thresholds
    y_max = history["ECe"].max() * 1.25 + 1
    limits = sorted(v for v in SALINITY_LEVELS.values() if math.isfinite(v))
    lower = 0
    for i, upper in enumerate(limits + [y_max]):
        top = min(upper, y_max)
        if top <= lower:
            break
        fig.add_hrect(
            y0=lower, y1=top, line_width=0, layer="below", opacity=0.22,
            fillcolor=theme.SALINITY[min(i, len(theme.SALINITY) - 1)])
        # label only bands tall enough to hold the text
        if top - lower > y_max * 0.07:
            fig.add_annotation(
                xref="paper", x=1.01, xanchor="left", showarrow=False,
                y=(lower + top) / 2, text=classify_salinity((lower + top) / 2),
                font=dict(size=12))
        lower = upper

    fig.update_layout(
        height=430, margin=dict(l=60, r=170, t=20, b=50),
        yaxis_title="ECe (dS/m)", xaxis_title="", yaxis_range=[0, y_max],
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="#FFFDF8",
        font=dict(color=theme.INK, size=14))
    fig.update_xaxes(categoryorder="array", showgrid=False,
                     categoryarray=history["Assessment"].tolist())
    fig.update_yaxes(showgrid=False)
    st.plotly_chart(fig, use_container_width=True, theme=None,
                    config={"displayModeBar": False})
    st.caption("Shaded bands show salinity classes. Only real entries are "
               "plotted: the dataset baseline and follow-ups you record.")


def show_interpretation(history):
    st.markdown("**Progress interpretation**")
    if len(history) < 2:
        st.write("Record at least one follow-up to compare assessments.")
        return
    previous, latest = history["ECe"].iloc[-2], history["ECe"].iloc[-1]
    change = latest - previous
    if abs(change) < UNCHANGED_TOLERANCE:
        message = (f"**Unchanged.** ECe is {latest:.2f} dS/m, effectively the "
                   f"same as the previous assessment ({previous:.2f} dS/m).")
    else:
        word = "Increased" if change > 0 else "Decreased"
        message = (f"**{word}** by {abs(change):.2f} dS/m, from "
                   f"{previous:.2f} to {latest:.2f} dS/m.")
    before, after = history["Classification"].iloc[-2:]
    if before != after:
        message += f" The class changed from {before} to {after}."
    st.info(message)
    st.caption("A single change between two measurements is not proof of a "
               "trend. ECe can vary with sampling location, soil moisture and "
               "season, so measure the same way each time.")


def show_history_table(field_id, history):
    theme.section("Records", "Assessment History")
    st.dataframe(
        history, use_container_width=True, hide_index=True,
        column_config={
            "ECe": st.column_config.NumberColumn("ECe (dS/m)", format="%.2f"),
            "Change vs previous": st.column_config.NumberColumn(
                "Change vs previous (dS/m)", format="%+.2f")})
    st.download_button("Download history", history.to_csv(index=False),
                       f"saltwise_{field_id}_history.csv", "text/csv")


def show_followup_form(field_id):
    theme.section("New measurement", "Record a Follow-up Assessment")
    with st.form(f"followup_form_{field_id}", clear_on_submit=True):
        left, right = st.columns(2)
        left.date_input("Assessment date", value=date.today(),
                        max_value=date.today(), key=f"fu_date_{field_id}")
        right.number_input(
            "New ECe measurement (dS/m)", min_value=0.0, max_value=50.0,
            value=None, step=0.1, format="%.2f", placeholder="e.g. 7.50",
            key=f"fu_ece_{field_id}")
        st.text_area(
            "Observation or notes (optional)",
            placeholder="e.g. Sampled near the irrigation channel after rain",
            key=f"fu_notes_{field_id}")
        st.form_submit_button("Add assessment", type="primary",
                              on_click=add_followup, args=(field_id,))
    flash = st.session_state["monitoring_flash"]
    if flash:
        getattr(st, flash[0])(flash[1])
        st.session_state["monitoring_flash"] = None
    st.button("Remove latest follow-up", on_click=remove_latest_followup,
              args=(field_id,), disabled=not get_followups(field_id),
              key=f"remove_followup_{field_id}")


def show_progress_monitoring(df):
    setup_session()
    theme.apply()
    theme.hero("Progress Monitoring", "Every reading tells part of the story",
               "Track how soil salinity changes in a field by recording "
               "follow-up assessments over time.")
    st.info("The baseline is the field measurement in the SALTWISE prototype "
            "dataset. Follow-ups you enter are kept for this session only and "
            "are not saved to the database.")
    if df.empty:
        st.info("No field records available for monitoring.")
        return
    selected = st.selectbox("Select a field", df["field_id"].tolist())
    field = df[df["field_id"] == selected].iloc[0]
    history = build_history(field)

    show_field_overview(field, history)
    show_chart(history)
    show_interpretation(history)
    show_followup_form(selected)
    show_history_table(selected, history)
    st.caption("Prototype only: follow-up entries are not verified or "
               "permanently stored, and should not be treated as official "
               "field records.")