from html import escape

import pandas as pd
import streamlit as st

from views import theme as ui  # your theme file. Change "theme" if the file is named differently.
from utils import classify_salinity  # your shared classification function
from config import ECE_REVIEW_THRESHOLD
from .passport_report import build_field_pdf


# ------------------------------------------------------------------
# 1. THRESHOLDS AND SCALE
# ------------------------------------------------------------------

ECW_LOW_THRESHOLD = 0.7      # dS/m
ECW_HIGH_THRESHOLD = 3.0     # dS/m
POOR_DRAINAGE = "poor"

# Attributes that make up a complete field record
PASSPORT_ATTRIBUTES = [
    "location", "crop", "land_use", "ece", "ecw", "drainage",
]

# Upper limit of each of the first five classes, in dS/m. Keep these in
# step with config.py. The sixth class is everything at or above the last.
CLASS_LIMITS = [2, 4, 8, 16, 40]
CLASS_SHORT_NAMES = [
    "Non-saline", "Very slight", "Slight", "Moderate", "Strong", "Very strong",
]
CLASS_RANGES = [
    "Below 2", "2 to 4", "4 to 8", "8 to 16", "16 to 40", "40 and above",
]


# Page-specific styling that builds on the shared theme
PAGE_CSS = """<style>
.idcard {background:#2F4A36; color:#F7F3EA; border-radius:6px; padding:28px 32px; border-bottom:6px solid #A8583B; display:flex; flex-wrap:wrap; gap:18px; justify-content:space-between; align-items:center; margin:14px 0 8px;}
.idcard .ref {font-size:14px; letter-spacing:2px; text-transform:uppercase; color:#D9C07E;}
.idcard .fid {font-family:'Fraunces',Georgia,serif; font-size:40px; line-height:1.15; color:#F7F3EA;}
.idcard .loc {font-size:18px; color:#F7F3EA; opacity:.9;}
.pill {display:inline-block; padding:8px 18px; border-radius:999px; font-weight:600; font-size:15px; border:2px solid #F7F3EA;}
.pill.review {background:#A8583B; color:#F7F3EA;}
.pill.clear {background:#F7F3EA; color:#2F4A36;}
.scale {display:grid; grid-template-columns:repeat(6,1fr); gap:3px; margin:38px 0 8px;}
.seg {position:relative; height:18px;}
.seg.on {outline:2px solid #24302A; outline-offset:2px;}
.seg .mark {position:absolute; top:-27px; left:50%; transform:translateX(-50%); font-size:16px; color:#24302A;}
.scalelabels {display:grid; grid-template-columns:repeat(6,1fr); gap:3px; font-size:13px; line-height:1.4; color:#66705F; text-align:center;}
.status {background:#FFFDF8; border:1px solid #E2DAC8; border-left:6px solid #8A9A7B; border-radius:6px; padding:20px 24px; margin:12px 0;}
.status.review {border-left-color:#A8583B;}
.status .headline {font-family:'Fraunces',Georgia,serif; font-size:24px; margin:0 0 4px;}
.status .summary {font-size:16px; margin:0 0 8px; color:#24302A;}
.rule {display:grid; grid-template-columns:22px 1fr auto; gap:12px; align-items:center; padding:10px 0; border-top:1px solid #E2DAC8; font-size:15px;}
.rule .dot {width:14px; height:14px; border-radius:50%; background:#8A9A7B;}
.rule.hit .dot {background:#A8583B;}
.rule .state {font-size:13px; color:#66705F;}
.rule .val {font-weight:600;}
@media (max-width:640px) {.scalelabels {font-size:11px;} .idcard .fid {font-size:32px;}}
</style>"""


# ------------------------------------------------------------------
# 2. SMALL HELPERS
# ------------------------------------------------------------------

def _number(value):
    """Return a float, or None if the value is missing."""

    return float(value) if pd.notna(value) else None


def _show(value, unit):
    return f"{value:g} {unit}" if value is not None else "Not recorded"


def _text(value):
    """Display text, with 'Not recorded' for missing values."""

    if value is None or pd.isna(value) or str(value).strip() == "":
        return "Not recorded"

    return str(value)


def class_index(ece):
    """Position (0 to 5) of an ECe value on the six-class salinity scale."""

    if ece is None:
        return None

    for i, limit in enumerate(CLASS_LIMITS):
        if ece < limit:
            return i

    return len(CLASS_LIMITS)


# ------------------------------------------------------------------
# 3. RULES: one place that defines every check
# ------------------------------------------------------------------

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


def _rules_html(rules):
    """Rule rows in the SALTWISE style: dot, rule and state, field value."""

    rows = ""

    for rule in rules:
        hit = " hit" if rule["met"] else ""
        state = "Triggered" if rule["met"] else "Not triggered"

        rows += (
            f'<div class="rule{hit}"><div class="dot"></div>'
            f'<div>{escape(rule["rule"])}'
            f'<div class="state">{state}</div></div>'
            f'<div class="val">{escape(str(rule["value"]))}</div></div>'
        )

    return rows


# ------------------------------------------------------------------
# 4. PAGE SECTIONS
# ------------------------------------------------------------------

def show_identity_card(field, flagged):
    """Passport-style header with the field reference and status."""

    pill = (
        '<span class="pill review">Needs review</span>'
        if flagged
        else '<span class="pill clear">No review needed</span>'
    )

    ui.html(
        '<div class="idcard"><div>'
        '<div class="ref">Passport reference</div>'
        f'<div class="fid">{escape(_text(field["field_id"]))}</div>'
        f'<div class="loc">{escape(_text(field["location"]))}</div>'
        f'</div><div>{pill}</div></div>'
    )


def _scale_html(ece):
    """Six-segment salinity scale with a marker at the field's class."""

    index = class_index(ece)
    segments = ""
    labels = ""

    for i in range(len(CLASS_SHORT_NAMES)):
        on = " on" if i == index else ""
        mark = '<span class="mark">&#9660;</span>' if i == index else ""

        segments += (
            f'<div class="seg{on}" style="background:{ui.SALINITY[i]};">'
            f'{mark}</div>'
        )
        labels += (
            f'<div><strong>{CLASS_SHORT_NAMES[i]}</strong><br>'
            f'{CLASS_RANGES[i]}</div>'
        )

    return (
        f'<div class="scale">{segments}</div>'
        f'<div class="scalelabels">{labels}</div>'
    )


def show_measurements(field, df):
    ui.section("Measurements", "Soil and water salinity")

    ece = _number(field["ece"])
    ecw = _number(field["ecw"])

    # How does this field compare with the other demonstration fields?
    ece_note = "Saturated soil paste extract"

    if ece is not None:
        others = df[df["field_id"] != field["field_id"]]["ece"].dropna()

        if len(others) > 0:
            lower = int((others < ece).sum())
            ece_note = f"Higher than {lower} of {len(others)} other demo fields"

    ui.cards([
        ("Soil salinity (ECe)", _show(ece, "dS/m"), ece_note),
        ("Irrigation water (ECw)", _show(ecw, "dS/m"), "Irrigation water salinity"),
        ("Classification", _text(field["salinity_level"]), "Based on ECe"),
        ("Drainage", _text(field["drainage"]), "Recorded drainage condition"),
    ])

    if ece is not None:
        ui.html(_scale_html(ece))
        ui.html(
            '<p class="demo">ECe in dS/m. The marker shows where this '
            "field sits on the six-class salinity scale.</p>"
        )


def show_profile(field):
    ui.section("Profile", "Field information")

    items = [
        ("Crop", _text(field["crop"]), "Recorded crop"),
        ("Land use", _text(field["land_use"]), "Recorded land use"),
    ]

    soil = field.get("soil_type")

    if soil is not None and pd.notna(soil):
        items.append(("Soil type", _text(soil), "Recorded soil type"))

    items.append(("Data type", "Demonstration", "Fictional field record"))

    ui.cards(items)

    filled = sum(
        pd.notna(field[a]) and str(field[a]).strip() != ""
        for a in PASSPORT_ATTRIBUTES
    )
    total = len(PASSPORT_ATTRIBUTES)

    ui.bars([
        (
            "Attributes recorded", filled, f"{filled} of {total}",
            ui.FOREST, "Attributes with a recorded value",
        ),
        (
            "Complete record", total, f"{total}",
            ui.SAGE, "Attributes in a complete field record",
        ),
    ])


def show_flag_explanation(field):
    """Explain the review status of one field, rule by rule."""

    review_rules = [
        r for r in evaluate_rules(field) if "review" in r["used_for"]
    ]
    triggered = [r for r in review_rules if r["met"]]

    ui.section("Assessment", "Why this review status?")

    if triggered:
        css = "status review"
        headline = "Needs review"
        summary = (
            f"{len(triggered)} of {len(review_rules)} screening rules "
            "were triggered by this field's recorded values."
        )
    else:
        css = "status"
        headline = "No review needed"
        summary = "No screening rule was triggered by the recorded values."

    ui.html(
        f'<div class="{css}"><div class="headline">{headline}</div>'
        f'<p class="summary">{summary}</p>'
        f'{_rules_html(review_rules)}</div>'
    )

    # How close is ECe to the review threshold?
    ece = _number(field["ece"])

    if ece is not None:

        colour = ui.SALINITY[class_index(ece)]

        ui.bars([
            (
                "Field ECe", ece, f"{ece:g} dS/m", colour,
                f"This field's ECe: {ece:g} dS/m",
            ),
            (
                "Review threshold", ECE_REVIEW_THRESHOLD,
                f"{ECE_REVIEW_THRESHOLD:g} dS/m", ui.CLAY,
                "ECe at or above this value triggers a review flag",
            ),
        ])

        gap = ECE_REVIEW_THRESHOLD - ece
        direction = "below" if gap > 0 else "above"

        ui.html(
            f'<p class="demo">ECe is {abs(gap):.1f} dS/m {direction} the '
            f"{ECE_REVIEW_THRESHOLD:g} dS/m review threshold "
            f"(classified as {escape(str(classify_salinity(ece)))}).</p>"
        )

    ui.html(
        '<p class="demo">This is a preliminary screening rule, not a '
        "scientific diagnosis or a statement that the field is unsuitable "
        "for agriculture.</p>"
    )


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

        ui.html(f'<div class="status">{_rules_html(prompt_rules)}</div>')


def show_comparison(field, df):
    """Bars comparing this field's ECe with other demonstration fields."""

    data = (
        df[["field_id", "ece"]]
        .dropna()
        .sort_values("ece", ascending=False)
        .reset_index(drop=True)
    )

    if len(data) < 2:
        return

    ui.section("Context", "How this field compares")

    # Show at most eight fields, centred on the selected one
    position = data.index[data["field_id"] == field["field_id"]]
    centre = int(position[0]) if len(position) else 0
    start = max(0, min(centre - 4, len(data) - 8))
    window = data.iloc[start:start + 8]

    rows = []

    for _, row in window.iterrows():
        is_this = row["field_id"] == field["field_id"]
        name = str(row["field_id"]) + ("  (this field)" if is_this else "")
        ece = float(row["ece"])

        rows.append((
            name, ece, f"{ece:g} dS/m", ui.SALINITY[class_index(ece)],
            f"{row['field_id']}: {ece:g} dS/m",
        ))

    ui.bars(rows)

    ui.html(
        '<p class="demo">Compared with other demonstration fields in '
        "SALTWISE, ordered from highest to lowest ECe. These are fictional "
        "records, not real measurements.</p>"
    )


def show_did_you_know():
    ui.html(
        '<div class="card" style="margin-top:36px;">'
        '<div class="label">Did you know?</div>'
        '<div style="font-size:17px; line-height:1.6; margin:6px 0;">'
        "Soil salinity is commonly assessed using electrical conductivity "
        "(ECe). Higher ECe values indicate more dissolved salts in the soil."
        "</div>"
        '<div class="note">Why it matters: high soil salinity can make it '
        "harder for plants to absorb water.</div></div>"
    )


# ------------------------------------------------------------------
# 5. DOWNLOADS
# ------------------------------------------------------------------

def show_downloads(field):
    """Offer the Land Passport as a PDF booklet and the field data as a CSV."""

    ui.section("Passport", "Download the Land Passport")

    review_rules = [
        r for r in evaluate_rules(field) if "review" in r["used_for"]
    ]
    flagged = is_flagged(field)

    triggered_rules = [r["rule"] for r in review_rules if r["met"]]

    try:
        pdf_bytes = build_field_pdf(field, review_rules, flagged)
    except Exception:
        pdf_bytes = None

    report = {
        "Field ID": field["field_id"],
        "Location": field["location"],
        "Crop": field["crop"],
        "Land Use": field["land_use"],
        "Soil Salinity (ECe)": field["ece"],
        "Water Salinity (ECw)": field["ecw"],
        "Drainage": field["drainage"],
        "Salinity Classification": field["salinity_level"],
        "Review Status": (
            "Needs review" if flagged else "No review needed"
        ),
        "Review Reasons": (
            "; ".join(triggered_rules)
            if triggered_rules else "No screening rules triggered"
        ),
        "Data Type": "Fictional demonstration data",
    }

    csv_bytes = pd.DataFrame([report]).to_csv(index=False).encode("utf-8-sig")

    col1, col2 = st.columns(2)

    if pdf_bytes is not None:
        col1.download_button(
            label="Land Passport booklet (PDF)",
            data=pdf_bytes,
            file_name=f"SALTWISE_{field['field_id']}_land_passport.pdf",
            mime="application/pdf",
            type="primary",
        )
    else:
        col1.warning("The PDF could not be generated for this field.")

    col2.download_button(
        label="Field data (CSV)",
        data=csv_bytes,
        file_name=f"SALTWISE_{field['field_id']}_report.csv",
        mime="text/csv",
    )

    ui.html(
        '<p class="demo">The PDF is a two-page, passport-sized booklet '
        "(125 x 88 mm). Both downloads contain fictional demonstration "
        "data and preliminary screening results, not a certified soil "
        "assessment.</p>"
    )


# ------------------------------------------------------------------
# 6. MAIN PAGE
# ------------------------------------------------------------------

def show_land_passport(df):

    ui.apply()
    ui.html(PAGE_CSS)

    st.title("Digital Land Passport")

    st.write(
        "A structured digital record for each field, bringing its soil, "
        "water, drainage and review status together in one place."
    )

    ui.html(
        '<p class="demo">Demonstration data: field records are fictional '
        "and illustrate how the Land Passport would work with real data.</p>"
    )

    selected_field = st.selectbox(
        "Select a field",
        df["field_id"].tolist(),
        key="land_passport_field",
    )

    field = df[df["field_id"] == selected_field].iloc[0]
    flagged = is_flagged(field)

    show_identity_card(field, flagged)
    show_measurements(field, df)
    show_profile(field)
    show_flag_explanation(field)
    show_comparison(field, df)
    show_did_you_know()
    show_downloads(field)

    ui.html(
        '<p class="demo">These are fictional demonstration records. '
        "Screening classifications do not replace laboratory testing or "
        "expert agronomic assessment.</p>"
    )