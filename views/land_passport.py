
import streamlit as st
import pandas as pd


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

    st.divider()

    show_flag_explanation(field)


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



from utils import classify_salinity  # your shared classification function


# ------------------------------------------------------------------
# 1. THRESHOLDS
# Move these into config.py if you want every page to share them.
# ------------------------------------------------------------------
from config import ECE_REVIEW_THRESHOLD
ECW_LOW_THRESHOLD = 0.7      # dS/m
ECW_HIGH_THRESHOLD = 3.0     # dS/m
POOR_DRAINAGE = "poor"


# ------------------------------------------------------------------
# 2. RULES: one place that defines every check
# ------------------------------------------------------------------

def _number(value):
    """Return a float, or None if the value is missing."""

    return float(value) if pd.notna(value) else None


def _show(value, unit):
    return f"{value:g} {unit}" if value is not None else "Not recorded"


def evaluate_rules(field):
    """
    Check one field (a row of your dataframe) against every rule.

    Each rule records what it tests, the field's value, whether it was
    met, and which features use it: the review flag, the management
    prompts, or both.
    """

    ece = _number(field["ece"])
    ecw = _number(field["ecw"])

    drainage = (
        str(field["drainage"]).strip()
        if pd.notna(field["drainage"])
        else None
    )

    return [
        {
            "rule": f"ECe is at least {ECE_REVIEW_THRESHOLD:g} dS/m",
            "value": _show(ece, "dS/m"),
            "met": ece is not None and ece >= ECE_REVIEW_THRESHOLD,
            "used_for": {"review", "prompts"},
        },
        {
            "rule": "Drainage is classified as Poor",
            "value": drainage or "Not recorded",
            "met": drainage is not None
            and drainage.lower() == POOR_DRAINAGE,
            "used_for": {"review", "prompts"},
        },
        {
            "rule": f"ECw is at least {ECW_LOW_THRESHOLD:g} dS/m",
            "value": _show(ecw, "dS/m"),
            "met": ecw is not None and ecw >= ECW_LOW_THRESHOLD,
            "used_for": {"prompts"},
        },
        {
            "rule": f"ECw is above {ECW_HIGH_THRESHOLD:g} dS/m",
            "value": _show(ecw, "dS/m"),
            "met": ecw is not None and ecw > ECW_HIGH_THRESHOLD,
            "used_for": {"prompts"},
        },
    ]


def is_flagged(field):
    """
    True if the field needs review. Use this everywhere (Registry,
    Overview, Land Passport) so the flag is always calculated the same way.

    For a whole dataframe:  df["needs_review"] = df.apply(is_flagged, axis=1)
    """

    return any(
        rule["met"]
        for rule in evaluate_rules(field)
        if "review" in rule["used_for"]
    )


# ------------------------------------------------------------------
# 3. DISPLAY: "Why is this field flagged?"
# ------------------------------------------------------------------

def _rule_line(rule):
    icon = "🔴" if rule["met"] else "🟢"
    result = "Triggered" if rule["met"] else "Not triggered"

    return f"{icon} **{result}:** {rule['rule']}  \nField value: **{rule['value']}**"


def show_flag_explanation(field):
    """Explain the review status of one field, rule by rule."""

    review_rules = [
        r for r in evaluate_rules(field) if "review" in r["used_for"]
    ]
    triggered = [r for r in review_rules if r["met"]]

    st.subheader("Why this review status?")

    with st.container(border=True):

        if triggered:
            reasons = "; ".join(
                f"{r['rule'].lower()} ({r['value']})" for r in triggered
            )
            st.warning(f"**Needs review.** Triggered because {reasons}.")
        else:
            st.success(
                "**No review needed.** Neither screening rule was triggered."
            )

        st.markdown("**Screening rules checked**")

        for rule in review_rules:
            st.markdown(_rule_line(rule))

        # How close is ECe to the review threshold?
        ece = _number(field["ece"])

        if ece is not None:

            st.progress(min(ece / ECE_REVIEW_THRESHOLD, 1.0))

            gap = ECE_REVIEW_THRESHOLD - ece

            if gap > 0:
                st.caption(
                    f"ECe is {gap:.1f} dS/m below the "
                    f"{ECE_REVIEW_THRESHOLD:g} dS/m review threshold "
                    f"(classified as {classify_salinity(ece)})."
                )
            else:
                st.caption(
                    f"ECe is {abs(gap):.1f} dS/m above the "
                    f"{ECE_REVIEW_THRESHOLD:g} dS/m review threshold "
                    f"(classified as {classify_salinity(ece)})."
                )

    st.caption(
        "This is a preliminary screening rule, not a scientific diagnosis "
        "or a statement that the field is unsuitable for agriculture."
    )


# ------------------------------------------------------------------
# 4. DISPLAY: "Why these management prompts?"
# ------------------------------------------------------------------

def show_prompt_triggers(field):
    """List the conditions the management prompts are based on."""

    prompt_rules = [
        r for r in evaluate_rules(field) if "prompts" in r["used_for"]
    ]

    with st.expander("Why am I seeing these prompts?"):

        st.write(
            "The prompts on this page respond to the conditions below. "
            "They are prompts for further investigation, not validated "
            "treatment recommendations."
        )

        for rule in prompt_rules:
            st.markdown(_rule_line(rule))
