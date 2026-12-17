from html import escape

import streamlit as st

FOREST, SAGE, CLAY, INK = "#2F4A36", "#8A9A7B", "#A8583B", "#24302A"
SALINITY = ["#5F7F5B", "#A3B18A", "#D9C07E", "#C8955A", "#AD6044", "#74362A"]

CSS = """<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:wght@500;600&family=Source+Sans+3:wght@400;600&display=swap');
.stApp {background:#F7F3EA; color:#24302A;}
.stApp p, .stApp li, .stApp label {font-family:'Source Sans 3',sans-serif;}
.stApp h1, .stApp h2, .stApp h3 {font-family:'Fraunces',Georgia,serif; color:#24302A;}
.block-container {max-width:1120px; padding-top:3rem; animation:rise .5s ease-out;}
@keyframes rise {from {opacity:0; transform:translateY(8px);} to {opacity:1; transform:none;}}
.hero {background:#2F4A36; padding:52px 44px; border-radius:6px; border-bottom:6px solid #A8583B;}
.hero h1, .hero p {color:#F7F3EA !important; margin:0;}
.hero h1 {font-size:52px; letter-spacing:3px;}
.hero p {font-size:20px; max-width:620px;}
.section {margin:56px 0 18px; border-top:1px solid #D8CFBB; padding-top:18px;}
.eyebrow {color:#A8583B; font-size:15px; font-weight:600;}
.section h2 {margin:0; padding:0; font-size:30px;}
.grid {display:grid; grid-template-columns:repeat(auto-fit,minmax(200px,1fr)); gap:16px; margin:14px 0;}
.card {background:#FFFDF8; border:1px solid #E2DAC8; border-top:3px solid #8A9A7B; border-radius:6px; padding:20px; transition:transform .2s, box-shadow .2s;}
.card:hover {transform:translateY(-3px); box-shadow:0 8px 20px rgba(47,74,54,.10);}
.label {font-size:15px; color:#66705F;}
.value {font-family:'Fraunces',Georgia,serif; font-size:30px; line-height:1.3;}
.note {font-size:14px; color:#66705F;}
.stDownloadButton button {border-radius:4px; border:1px solid #2F4A36; transition:.2s;}
.stDownloadButton button:hover {background:#2F4A36; color:#F7F3EA;}
@media (prefers-reduced-motion:reduce) {.block-container {animation:none;} .card {transition:none;}}
.hero .brand {font-family:'Fraunces',Georgia,serif; font-size:52px; font-weight:600; letter-spacing:3px; color:#F7F3EA; line-height:1.1;}
.hero .tagline {font-family:'Fraunces',Georgia,serif; font-size:24px; color:#D9C07E; margin:14px 0 24px; min-height:1.4em;}
.tagline .word {display:inline-block; white-space:nowrap; margin-right:.28em;}
.tagline .ch {opacity:0; animation:type .01s forwards;}
@keyframes type {to {opacity:1;}}
.hero .intro {border-top:1px solid rgba(247,243,234,.25); padding-top:22px; line-height:1.65; font-size:18px;}
.demo {font-size:14px; color:#66705F; margin:14px 0 0;}
.row {display:grid; grid-template-columns:minmax(120px,240px) 1fr minmax(90px,190px); gap:16px; align-items:center; padding:10px 0; border-bottom:1px solid #E2DAC8; font-size:15px;}
.track {background:#EDE6D6; height:18px;}
.fill {height:100%; transform-origin:left; animation:grow .8s ease-out;}
@keyframes grow {from {transform:scaleX(0);}}
@media (max-width:640px) {.row {grid-template-columns:1fr; gap:5px;} .hero {padding:34px 24px;}}
@media (prefers-reduced-motion:reduce) {.tagline .ch {opacity:1; animation:none;} .fill {animation:none;}}
</style>"""


def html(markup):
    st.markdown(markup, unsafe_allow_html=True)


def apply():
    html(CSS)


def section(eyebrow, title):
    html(f'<div class="section"><div class="eyebrow">{eyebrow}</div>'
         f'<h2>{title}</h2></div>')


def cards(items):
    """items: (label, value, note) tuples."""
    body = "".join(
        f'<div class="card"><div class="label">{escape(str(a))}</div>'
        f'<div class="value">{escape(str(b))}</div>'
        f'<div class="note">{escape(str(c))}</div></div>'
        for a, b, c in items
    )
    html(f'<div class="grid">{body}</div>')


def hero(brand, tagline, intro):
    n, words = 0, []
    for word in tagline.split():
        letters = ""
        for c in word:
            letters += (f'<span class="ch" style="animation-delay:'
                        f'{0.4 + n * 0.05:.2f}s">{escape(c)}</span>')
            n += 1
        words.append(f'<span class="word">{letters}</span>')
        n += 1
    html(f'<div class="hero"><div class="brand">{brand}</div>'
         f'<div class="tagline" role="text" aria-label="{escape(tagline)}">'
         f'{"".join(words)}</div><p class="intro">{intro}</p></div>')


def bars(rows):
    """rows: (label, value, text, colour, tooltip) tuples."""
    top = max((r[1] for r in rows), default=0) or 1
    body = ""
    for label, value, text, colour, tip in rows:
        # keep very small non-zero values visible
        width = max(value / top * 100, 0.6) if value else 0
        body += (f'<div class="row" title="{escape(tip)}">'
                 f'<div>{escape(label)}</div><div class="track">'
                 f'<div class="fill" style="width:{width:.2f}%;'
                 f'background:{colour};"></div></div>'
                 f'<div>{escape(text)}</div></div>')
    html(f'<div style="margin:8px 0 20px;">{body}</div>')