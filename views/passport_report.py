"""
SALTWISE Land Passport PDF.

A miniature two-page environmental passport at real passport-booklet size
(125 mm x 88 mm, portrait):

    Page 1  Cover: forest green with gold detailing
    Page 2  Field identity and assessment

Everything is drawn with ReportLab vector shapes and the built-in PDF fonts,
so it stays crisp when printed and needs no extra dependencies.
"""

import io
import math
from datetime import date

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen import canvas


# ------------------------------------------------------------------
# 1. SETTINGS
# ------------------------------------------------------------------

PAGE_W = 88 * mm    # passport booklet: 125 x 88 mm, portrait
PAGE_H = 125 * mm

GREEN_DEEP = colors.HexColor("#163D2A")
GREEN_MID = colors.HexColor("#1E4B35")
GREEN_HILL = colors.HexColor("#235A3F")
GREEN_FRONT = colors.HexColor("#1B4631")
GREEN_INK = colors.HexColor("#1B3A2A")
GOLD = colors.HexColor("#C9A227")
GOLD_LIGHT = colors.HexColor("#E6CC7E")
CREAM = colors.HexColor("#FBF6E6")
CREAM_DARK = colors.HexColor("#F1E6BF")
LABEL_GREY = colors.HexColor("#6F7F72")
BURNT = colors.HexColor("#A5471F")
SEAL_GREEN = colors.HexColor("#2D6A4F")

# (lower limit, upper limit, label, colour). Keep these in step with the
# thresholds in config.py so the passport matches the rest of the app.
SCALE = [
    (0, 2, "Non-saline", "#4C956C"),
    (2, 4, "Very slightly saline", "#A7C957"),
    (4, 8, "Slightly saline", "#F2CC8F"),
    (8, 16, "Moderately saline", "#F4A261"),
    (16, 40, "Strongly saline", "#E76F51"),
    (40, float("inf"), "Very strongly saline", "#9D4EDD"),
]

MARGIN = 8 * mm   # left and right text margin on the details page


# ------------------------------------------------------------------
# 2. TEXT HELPERS
# ------------------------------------------------------------------

def _clean(value):
    """
    Safe text for the PDF font. Missing values become 'Not recorded'.
    The built-in fonts support Latin characters only, so anything else
    is replaced with '?'.
    """

    if value is None or (not isinstance(value, str) and pd.isna(value)):
        return "Not recorded"

    text = str(value).strip()

    if not text:
        return "Not recorded"

    return text.encode("cp1252", "replace").decode("cp1252")


def _get(field, *names):
    """Return the first column that exists and has a value, else None."""

    for name in names:
        try:
            value = field[name]
        except (KeyError, IndexError):
            continue

        if value is not None and not (
            not isinstance(value, str) and pd.isna(value)
        ):
            if str(value).strip():
                return value

    return None


def _shorten(text, font, size, width):
    """Cut text with '...' until it fits the width."""

    if stringWidth(text, font, size) <= width:
        return text

    while text and stringWidth(text + "...", font, size) > width:
        text = text[:-1]

    return text.rstrip() + "..."


def _wrap(text, font, size, width, max_lines):
    """
    Wrap text to a width. Long words are broken, and anything that does not
    fit in max_lines is cut with '...', so text never leaves its box.
    """

    lines = []
    current = ""

    for word in text.split():

        # break words that are wider than the whole line
        while stringWidth(word, font, size) > width:
            cut = len(word)
            while cut > 1 and stringWidth(word[:cut], font, size) > width:
                cut -= 1
            if current:
                lines.append(current)
                current = ""
            lines.append(word[:cut])
            word = word[cut:]

        trial = f"{current} {word}".strip()

        if stringWidth(trial, font, size) <= width:
            current = trial
        else:
            lines.append(current)
            current = word

    if current:
        lines.append(current)

    if len(lines) > max_lines:
        lines = lines[:max_lines]
        lines[-1] = _shorten(lines[-1] + "...", font, size, width)

    return lines or [""]


def _fit_size(text, font, width, start, minimum):
    """Largest font size (start down to minimum) that fits the width."""

    size = start

    while size > minimum and stringWidth(text, font, size) > width:
        size -= 0.25

    return size


def _spaced(c, text, x, y, font, size, spacing, align="left"):
    """Draw letter-spaced text. align is 'left', 'center' or 'right'."""

    width = stringWidth(text, font, size) + spacing * (len(text) - 1)

    if align == "center":
        x = x - width / 2
    elif align == "right":
        x = x - width

    t = c.beginText()
    t.setFont(font, size)
    t.setCharSpace(spacing)
    t.setTextOrigin(x, y)
    t.textOut(text)
    t.setCharSpace(0)  # PDF keeps spacing on until reset, so reset it here
    c.drawText(t)

    return width


# ------------------------------------------------------------------
# 3. DECORATIVE SHAPES
# ------------------------------------------------------------------

def _emblem(c, cx, cy, r, line, leaf, rib, alpha=1):
    """SALTWISE emblem: a leaf over soil layers, inside a double ring."""

    c.saveState()

    # setFillColor/setStrokeColor reset opacity, so bake it into the colours
    if alpha != 1:
        line, leaf, rib = (
            colors.Color(col.red, col.green, col.blue, alpha=alpha)
            for col in (line, leaf, rib)
        )

    c.setStrokeColor(line)
    c.setLineWidth(r * 0.09)
    c.circle(cx, cy, r, stroke=1, fill=0)

    c.setLineWidth(r * 0.035)
    c.circle(cx, cy, r * 0.86, stroke=1, fill=0)

    # leaf
    p = c.beginPath()
    p.moveTo(cx, cy - 0.45 * r)
    p.curveTo(cx - 0.60 * r, cy - 0.05 * r, cx - 0.38 * r, cy + 0.62 * r, cx, cy + 0.68 * r)
    p.curveTo(cx + 0.38 * r, cy + 0.62 * r, cx + 0.60 * r, cy - 0.05 * r, cx, cy - 0.45 * r)
    c.setFillColor(leaf)
    c.drawPath(p, stroke=0, fill=1)

    # midrib
    c.setStrokeColor(rib)
    c.setLineWidth(r * 0.05)
    c.line(cx, cy - 0.45 * r, cx, cy + 0.48 * r)

    # soil layers
    c.setStrokeColor(line)
    c.setLineWidth(r * 0.06)
    for dy, half in [(-0.60, 0.56), (-0.71, 0.44), (-0.81, 0.24)]:
        c.line(cx - half * r, cy + dy * r, cx + half * r, cy + dy * r)

    c.restoreState()


def _sprout(c, x, y, size, color):
    """A tiny sprout: stem and two leaves."""

    c.saveState()
    c.setStrokeColor(color)
    c.setFillColor(color)
    c.setLineWidth(size * 0.08)

    c.line(x, y, x, y + size)

    for direction in (-1, 1):
        p = c.beginPath()
        p.moveTo(x, y + size * 0.62)
        p.curveTo(
            x + direction * size * 0.55, y + size * 0.62,
            x + direction * size * 0.70, y + size * 1.00,
            x + direction * size * 0.62, y + size * 1.18,
        )
        p.curveTo(
            x + direction * size * 0.20, y + size * 1.10,
            x, y + size * 0.90,
            x, y + size * 0.62,
        )
        c.drawPath(p, stroke=0, fill=1)

    c.restoreState()


def _star(c, cx, cy, outer, inner, fill=1, stroke=0):
    """A five-point star."""

    p = c.beginPath()

    for i in range(10):
        radius = outer if i % 2 == 0 else inner
        angle = math.pi / 2 + i * math.pi / 5
        x = cx + radius * math.cos(angle)
        y = cy + radius * math.sin(angle)
        if i == 0:
            p.moveTo(x, y)
        else:
            p.lineTo(x, y)

    p.close()
    c.drawPath(p, stroke=stroke, fill=fill)


def _rosette(c, cx, cy, rx, ry, count, color, alpha):
    """A guilloche-style rosette made of rotated ellipses."""

    c.saveState()
    c.setStrokeColor(color)
    c.setStrokeAlpha(alpha)
    c.setLineWidth(0.3)

    for i in range(count):
        c.saveState()
        c.translate(cx, cy)
        c.rotate(i * 180 / count)
        c.ellipse(-rx, -ry, rx, ry, stroke=1, fill=0)
        c.restoreState()

    c.restoreState()


def _wave_lines(c, x0, x1, y0, y1, lines, color, alpha, amp, waves):
    """Fine wavy lines, used as a security-pattern background."""

    c.saveState()
    c.setStrokeColor(color)
    c.setStrokeAlpha(alpha)
    c.setLineWidth(0.25)

    steps = 80

    for k in range(lines):
        y_base = y0 + (y1 - y0) * k / max(lines - 1, 1)
        p = c.beginPath()

        for s in range(steps + 1):
            t = s / steps
            x = x0 + (x1 - x0) * t
            y = y_base + amp * math.sin(2 * math.pi * waves * t + k * 0.6)
            if s == 0:
                p.moveTo(x, y)
            else:
                p.lineTo(x, y)

        c.drawPath(p, stroke=1, fill=0)

    c.restoreState()


# ------------------------------------------------------------------
# 4. PAGE 1: COVER
# ------------------------------------------------------------------

# Hill outlines in mm: (start_y, [(x1, y1, x2, y2, x3, y3), ...])
HILLS = [
    (30, [(14, 38, 30, 33, 46, 31), (60, 29, 74, 36, 88, 32)], GREEN_MID),
    (22, [(16, 27, 30, 19, 48, 23), (64, 27, 76, 21, 88, 25)], GREEN_HILL),
    (14, [(20, 19, 36, 11, 54, 15), (68, 18, 80, 13, 88, 16)], GREEN_FRONT),
]


def _hill_path(c, start_y, curves, closed):
    p = c.beginPath()
    p.moveTo(0, start_y * mm)

    for x1, y1, x2, y2, x3, y3 in curves:
        p.curveTo(x1 * mm, y1 * mm, x2 * mm, y2 * mm, x3 * mm, y3 * mm)

    if closed:
        p.lineTo(PAGE_W, 0)
        p.lineTo(0, 0)
        p.close()

    return p


def _draw_landscape(c):
    """Layered hills with fine gold contour lines."""

    for start_y, curves, fill in HILLS:

        c.setFillColor(fill)
        c.drawPath(_hill_path(c, start_y, curves, True), stroke=0, fill=1)

        # gold ridge line and soft contour lines below it
        c.setStrokeColor(GOLD)
        c.setLineWidth(0.5)
        c.setStrokeAlpha(0.65)
        c.drawPath(_hill_path(c, start_y, curves, False), stroke=1, fill=0)

        c.setLineWidth(0.3)

        for step in (1, 2, 3):
            c.saveState()
            c.translate(0, -step * 2.3 * mm)
            c.setStrokeAlpha(0.30 - step * 0.06)
            c.drawPath(_hill_path(c, start_y, curves, False), stroke=1, fill=0)
            c.restoreState()

        c.setStrokeAlpha(1)

    # sprouts on the ridges
    c.setFillAlpha(0.85)
    _sprout(c, 22 * mm, 33.2 * mm, 4.2 * mm, GOLD_LIGHT)
    _sprout(c, 66 * mm, 34.2 * mm, 3.4 * mm, GOLD_LIGHT)
    c.setFillAlpha(1)


def _draw_cover(c, field_id):

    # background
    c.setFillColor(GREEN_DEEP)
    c.rect(0, 0, PAGE_W, PAGE_H, stroke=0, fill=1)

    # everything decorative stays inside the border
    c.saveState()
    clip = c.beginPath()
    clip.rect(3 * mm, 3 * mm, PAGE_W - 6 * mm, PAGE_H - 6 * mm)
    c.clipPath(clip, stroke=0, fill=0)

    _rosette(c, PAGE_W / 2, 102 * mm, 34 * mm, 13 * mm, 18, GOLD, 0.16)
    _rosette(c, PAGE_W / 2, 102 * mm, 24 * mm, 20 * mm, 14, GOLD, 0.10)
    _draw_landscape(c)

    c.restoreState()

    # borders: outer gold, fine inner gold, corner dots
    c.setStrokeColor(GOLD)
    c.setLineWidth(1.3)
    c.rect(3 * mm, 3 * mm, PAGE_W - 6 * mm, PAGE_H - 6 * mm, stroke=1, fill=0)

    c.setLineWidth(0.4)
    c.rect(5 * mm, 5 * mm, PAGE_W - 10 * mm, PAGE_H - 10 * mm, stroke=1, fill=0)

    c.setFillColor(GOLD)
    for x in (5 * mm, PAGE_W - 5 * mm):
        for y in (5 * mm, PAGE_H - 5 * mm):
            c.circle(x, y, 1.1 * mm, stroke=0, fill=1)

    cx = PAGE_W / 2

    # emblem and name
    _emblem(c, cx, 102 * mm, 10.5 * mm, GOLD, GOLD, GREEN_DEEP)

    c.setFillColor(GOLD_LIGHT)
    _spaced(c, "SALTWISE", cx, 85.5 * mm, "Times-Bold", 13, 3.2, "center")

    # divider with a diamond
    c.setStrokeColor(GOLD)
    c.setLineWidth(0.5)
    c.line(cx - 22 * mm, 81.5 * mm, cx - 3 * mm, 81.5 * mm)
    c.line(cx + 3 * mm, 81.5 * mm, cx + 22 * mm, 81.5 * mm)
    c.setFillColor(GOLD)
    d = 1.4 * mm
    p = c.beginPath()
    p.moveTo(cx, 81.5 * mm + d)
    p.lineTo(cx + d, 81.5 * mm)
    p.lineTo(cx, 81.5 * mm - d)
    p.lineTo(cx - d, 81.5 * mm)
    p.close()
    c.drawPath(p, stroke=0, fill=1)

    # title
    c.setFillColor(GOLD_LIGHT)
    for word, baseline in (("LAND", 70.5), ("PASSPORT", 59.5)):
        size = _fit_size(word, "Times-Bold", 62 * mm, 29, 16)
        _spaced(c, word, cx, baseline * mm, "Times-Bold", size, 2.2, "center")

    c.setFillColor(CREAM)
    c.setFont("Times-Italic", 8.5)
    c.drawCentredString(cx, 52 * mm, "Digital Land Identity Record")

    # reference box
    box_w = 52 * mm
    c.setStrokeColor(GOLD)
    c.setLineWidth(0.6)
    c.setFillColor(GREEN_DEEP)
    c.roundRect(cx - box_w / 2, 40.5 * mm, box_w, 8.6 * mm, 1.6 * mm, stroke=1, fill=1)

    c.setFillColor(GOLD)
    _spaced(c, "PASSPORT REF.", cx, 46.2 * mm, "Helvetica", 4.4, 1.4, "center")

    ref = _clean(field_id)
    size = _fit_size(ref, "Times-Bold", box_w - 6 * mm, 11, 6)
    c.setFillColor(GOLD_LIGHT)
    c.setFont("Times-Bold", size)
    c.drawCentredString(cx, 42.2 * mm, ref)

    # demonstration label
    c.setFillColor(GOLD_LIGHT)
    _spaced(c, "DEMONSTRATION RECORD", cx, 9.4 * mm, "Helvetica-Bold", 4.6, 1.2, "center")
    c.setFillColor(CREAM)
    c.setFont("Helvetica", 4.1)
    c.drawCentredString(cx, 6.9 * mm, "Not an official government passport or certified soil report")


# ------------------------------------------------------------------
# 5. PAGE 2: FIELD IDENTITY AND ASSESSMENT
# ------------------------------------------------------------------

def _label(c, text, x, y):
    c.setFillColor(LABEL_GREY)
    _spaced(c, text, x, y, "Helvetica", 4.4, 0.7)


def _value(c, text, x, y, width, max_lines, size=8.5, leading=3.3 * mm):
    """Draw wrapped value text and return how many lines were used."""

    lines = _wrap(text, "Times-Bold", size, width, max_lines)

    c.setFillColor(GREEN_INK)
    c.setFont("Times-Bold", size)

    for i, line in enumerate(lines):
        c.drawString(x, y - i * leading, line)

    return len(lines)


def _stamp(c, cx, cy, flagged):
    """Review status as a rotated circular seal."""

    colour = BURNT if flagged else SEAL_GREEN
    lines = ("NEEDS", "REVIEW") if flagged else ("NO REVIEW", "NEEDED")

    c.saveState()
    c.translate(cx, cy)
    c.rotate(-10)

    # soft tint inside the seal
    c.setFillColor(colour)
    c.setFillAlpha(0.07)
    c.circle(0, 0, 10 * mm, stroke=0, fill=1)
    c.setFillAlpha(1)

    c.setStrokeColor(colour)
    c.setLineWidth(1.4)
    c.circle(0, 0, 10 * mm, stroke=1, fill=0)

    c.setLineWidth(0.5)
    c.circle(0, 0, 8.4 * mm, stroke=1, fill=0)

    # ring of dots between the circles
    c.setFillColor(colour)
    for i in range(28):
        angle = 2 * math.pi * i / 28
        c.circle(
            9.2 * mm * math.cos(angle), 9.2 * mm * math.sin(angle),
            0.38 * mm, stroke=0, fill=1,
        )

    c.setFillColor(colour)
    _spaced(c, "SCREENING", 0, 4.6 * mm, "Helvetica-Bold", 3.7, 0.9, "center")

    size = 7.6 if len(lines[0]) <= 6 else 6.3
    _spaced(c, lines[0], 0, 0.9 * mm, "Times-Bold", size, 0.5, "center")
    _spaced(c, lines[1], 0, -2.6 * mm, "Times-Bold", size, 0.5, "center")

    _star(c, 0, -5.9 * mm, 1.3 * mm, 0.55 * mm)

    c.restoreState()


def _draw_details(c, field, review_rules, flagged):

    # background and security pattern
    c.setFillColor(CREAM)
    c.rect(0, 0, PAGE_W, PAGE_H, stroke=0, fill=1)

    c.saveState()
    clip = c.beginPath()
    clip.rect(3 * mm, 3 * mm, PAGE_W - 6 * mm, PAGE_H - 6 * mm)
    c.clipPath(clip, stroke=0, fill=0)

    _wave_lines(
        c, 3 * mm, PAGE_W - 3 * mm, 5 * mm, 106 * mm,
        lines=34, color=GREEN_DEEP, alpha=0.045, amp=1.1 * mm, waves=3,
    )

    # faint watermark emblem
    _emblem(c, PAGE_W / 2, 60 * mm, 30 * mm, GREEN_DEEP, GREEN_DEEP, CREAM, alpha=0.05)

    c.restoreState()

    # borders
    c.setStrokeColor(GOLD)
    c.setLineWidth(1.0)
    c.rect(3 * mm, 3 * mm, PAGE_W - 6 * mm, PAGE_H - 6 * mm, stroke=1, fill=0)
    c.setStrokeColor(GREEN_DEEP)
    c.setLineWidth(0.3)
    c.rect(4.3 * mm, 4.3 * mm, PAGE_W - 8.6 * mm, PAGE_H - 8.6 * mm, stroke=1, fill=0)

    # ---- header band ----
    band_x, band_y = 4.3 * mm, 108 * mm
    band_w, band_h = PAGE_W - 8.6 * mm, 12.7 * mm

    c.setFillColor(GREEN_DEEP)
    c.rect(band_x, band_y, band_w, band_h, stroke=0, fill=1)

    c.saveState()
    clip = c.beginPath()
    clip.rect(band_x, band_y, band_w, band_h)
    c.clipPath(clip, stroke=0, fill=0)
    _wave_lines(
        c, band_x, band_x + band_w, band_y + 1 * mm, band_y + band_h - 1 * mm,
        lines=7, color=GOLD, alpha=0.22, amp=0.8 * mm, waves=5,
    )
    c.restoreState()

    c.setStrokeColor(GOLD)
    c.setLineWidth(0.7)
    c.line(band_x, band_y, band_x + band_w, band_y)

    _emblem(c, 13 * mm, 114.3 * mm, 4.6 * mm, GOLD, GOLD, GREEN_DEEP)

    c.setFillColor(GOLD_LIGHT)
    _spaced(c, "SALTWISE", 19.8 * mm, 114.8 * mm, "Times-Bold", 9.5, 1.6)
    c.setFillColor(CREAM)
    _spaced(c, "DIGITAL LAND PASSPORT", 19.8 * mm, 111.3 * mm, "Helvetica", 4.2, 0.9)

    # reference (field ID) on the right of the band
    ref = _clean(field["field_id"])
    c.setFillColor(GOLD)
    _spaced(c, "REF.", PAGE_W - 9 * mm, 117.2 * mm, "Helvetica", 4.0, 1.0, "right")
    size = _fit_size(ref, "Times-Bold", 26 * mm, 9, 5.5)
    c.setFillColor(GOLD_LIGHT)
    c.setFont("Times-Bold", size)
    c.drawRightString(PAGE_W - 9 * mm, 112.6 * mm, _shorten(ref, "Times-Bold", size, 26 * mm))

    # ---- identity grid ----
    col_w = 34 * mm
    left_x = MARGIN
    right_x = MARGIN + col_w + 4 * mm

    y = 104.6 * mm

    # row 1: field ID and location (location may wrap to two lines)
    _label(c, "FIELD ID", left_x, y)
    _label(c, "LOCATION", right_x, y)

    _value(c, _clean(field["field_id"]), left_x, y - 3.9 * mm, col_w, 1, size=10)
    used = _value(c, _clean(field["location"]), right_x, y - 3.9 * mm, col_w, 2)

    y -= (5.0 + 3.3 * used + 1.0) * mm

    # rows 2 and 3: crop, soil type, land use, drainage (one line each)
    items = [("CROP", _get(field, "crop"))]

    soil = _get(field, "soil_type", "soil")
    if soil is not None:
        items.append(("SOIL TYPE", soil))

    items.append(("LAND USE", _get(field, "land_use")))
    items.append(("DRAINAGE", _get(field, "drainage")))

    for i in range(0, len(items), 2):
        for j, (label, value) in enumerate(items[i:i + 2]):
            x = left_x if j == 0 else right_x
            _label(c, label, x, y)
            _value(c, _clean(value), x, y - 3.7 * mm, col_w, 1)
        y -= 8.2 * mm

    # thin gold rule
    c.setStrokeColor(GOLD)
    c.setLineWidth(0.4)
    c.line(MARGIN, y + 3.0 * mm, PAGE_W - MARGIN, y + 3.0 * mm)

    # ---- measurements ----
    box_top = y + 1.2 * mm
    box_h = 14 * mm
    box_w = (PAGE_W - 2 * MARGIN - 4 * mm) / 2

    ece = _get(field, "ece")
    ecw = _get(field, "ecw")

    for k, (label, raw) in enumerate((
        ("SOIL SALINITY (ECe)", ece),
        ("IRRIGATION WATER (ECw)", ecw),
    )):
        x = MARGIN + k * (box_w + 4 * mm)

        c.setFillColor(CREAM_DARK)
        c.setStrokeColor(GOLD)
        c.setLineWidth(0.6)
        c.roundRect(x, box_top - box_h, box_w, box_h, 1.6 * mm, stroke=1, fill=1)

        c.setFillColor(LABEL_GREY)
        _spaced(c, label, x + box_w / 2, box_top - 3.6 * mm, "Helvetica", 4.2, 0.6, "center")

        if raw is None or pd.isna(raw):
            c.setFillColor(GREEN_INK)
            c.setFont("Times-Bold", 8)
            c.drawCentredString(x + box_w / 2, box_top - 10 * mm, "Not recorded")
        else:
            number = f"{float(raw):g}"
            num_w = stringWidth(number, "Times-Bold", 15)
            unit_w = stringWidth(" dS/m", "Helvetica", 6)
            start = x + (box_w - num_w - unit_w) / 2

            c.setFillColor(GREEN_INK)
            c.setFont("Times-Bold", 15)
            c.drawString(start, box_top - 10.6 * mm, number)
            c.setFont("Helvetica", 6)
            c.drawString(start + num_w, box_top - 10.6 * mm, " dS/m")

    y = box_top - box_h - 3.6 * mm

    # ---- salinity classification ----
    _label(c, "SALINITY CLASSIFICATION", MARGIN, y)

    level = _clean(_get(field, "salinity_level"))
    c.setFillColor(GREEN_INK)
    c.setFont("Times-Bold", 9)
    c.drawString(MARGIN, y - 4.2 * mm, _shorten(level, "Times-Bold", 9, 72 * mm))

    # segmented scale bar with a marker at the field's category
    bar_x = MARGIN
    bar_w = PAGE_W - 2 * MARGIN
    seg_w = bar_w / len(SCALE)
    bar_y = y - 10.4 * mm
    bar_h = 2.6 * mm

    ece_value = None if ece is None or pd.isna(ece) else float(ece)

    for i, (lower, upper, _name, hex_colour) in enumerate(SCALE):
        c.setFillColor(colors.HexColor(hex_colour))
        c.rect(bar_x + i * seg_w, bar_y, seg_w, bar_h, stroke=0, fill=1)

        if ece_value is not None and lower <= ece_value < upper:
            mx = bar_x + (i + 0.5) * seg_w
            c.setFillColor(GREEN_INK)
            p = c.beginPath()
            p.moveTo(mx - 1.1 * mm, bar_y + bar_h + 2.0 * mm)
            p.lineTo(mx + 1.1 * mm, bar_y + bar_h + 2.0 * mm)
            p.lineTo(mx, bar_y + bar_h + 0.5 * mm)
            p.close()
            c.drawPath(p, stroke=0, fill=1)

    c.setStrokeColor(GREEN_INK)
    c.setLineWidth(0.3)
    c.rect(bar_x, bar_y, bar_w, bar_h, stroke=1, fill=0)

    # boundary values under the bar
    c.setFillColor(LABEL_GREY)
    c.setFont("Helvetica", 3.8)
    for i, boundary in enumerate(("2", "4", "8", "16", "40"), start=1):
        c.drawCentredString(bar_x + i * seg_w, bar_y - 2.5 * mm, boundary)
    c.drawString(bar_x, bar_y - 2.5 * mm, "dS/m")

    y = bar_y - 7.0 * mm

    # ---- review status: explanation on the left, seal on the right ----
    _label(c, "REVIEW STATUS", MARGIN, y)

    text_w = 47 * mm
    triggered = [
        f"{_clean(r['rule'])} ({_clean(r['value'])})"
        for r in review_rules if r["met"]
    ]

    if triggered:
        lines = []
        for reason in triggered:
            wrapped = _wrap(reason, "Times-Roman", 6.2, text_w - 2.5 * mm, 2)
            for n, line in enumerate(wrapped):
                lines.append(("- " if n == 0 else "  ") + line)
        lines = lines[:4]
    else:
        lines = _wrap(
            "No screening rule was triggered by the recorded values.",
            "Times-Roman", 6.2, text_w, 3,
        )

    c.setFillColor(GREEN_INK)
    c.setFont("Times-Roman", 6.2)
    for i, line in enumerate(lines):
        c.drawString(MARGIN, y - 3.6 * mm - i * 2.9 * mm, line)

    _stamp(c, PAGE_W - MARGIN - 10.5 * mm, y - 8.5 * mm, flagged)

    # ---- footer: disclaimers, branding and page number ----
    c.setStrokeColor(GOLD)
    c.setLineWidth(0.4)
    c.line(MARGIN, 17.4 * mm, PAGE_W - MARGIN, 17.4 * mm)

    notes = (
        "SALTWISE demonstration record with fictional field data. Not an "
        "official government passport or certified soil report. ECe is the "
        "salinity of a saturated soil paste extract; ECw is the salinity of "
        "irrigation water. Review flags are preliminary screening results and "
        "do not replace laboratory testing or expert agronomic assessment."
    )

    c.setFillColor(LABEL_GREY)
    c.setFont("Helvetica", 3.9)
    for i, line in enumerate(_wrap(notes, "Helvetica", 3.9, PAGE_W - 2 * MARGIN, 5)):
        c.drawString(MARGIN, 14.6 * mm - i * 1.9 * mm, line)

    c.setFillColor(GREEN_INK)
    _spaced(c, "SALTWISE", MARGIN, 6.4 * mm, "Times-Bold", 5.5, 1.2)
    c.setFillColor(LABEL_GREY)
    c.setFont("Helvetica", 4.4)
    c.drawCentredString(PAGE_W / 2, 6.4 * mm, f"Generated {date.today():%d %B %Y}")
    c.drawRightString(PAGE_W - MARGIN, 6.4 * mm, "Page 2 of 2")


# ------------------------------------------------------------------
# 6. MAIN FUNCTION
# ------------------------------------------------------------------

def build_field_pdf(field, review_rules, flagged):
    """
    Build the two-page Land Passport PDF and return it as bytes.

    field:         one row of the fields dataframe
    review_rules:  the review rules from evaluate_rules(), already filtered
    flagged:       True if is_flagged(field) says the field needs review

    Page size is 125 x 88 mm (portrait), so it opens and prints at real
    passport-booklet size. The built-in PDF fonts support Latin text only,
    so keep field names in English characters.
    """

    buffer = io.BytesIO()

    c = canvas.Canvas(buffer, pagesize=(PAGE_W, PAGE_H))

    field_id = _clean(field["field_id"])

    c.setTitle(f"SALTWISE Land Passport - {field_id}")
    c.setAuthor("SALTWISE")
    c.setSubject("Demonstration record, not an official government document")

    _draw_cover(c, field["field_id"])
    c.showPage()

    _draw_details(c, field, review_rules, flagged)
    c.showPage()

    c.save()

    return buffer.getvalue()