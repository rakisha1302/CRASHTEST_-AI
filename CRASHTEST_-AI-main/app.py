import streamlit as st
import numpy as np
import pandas as pd
import altair as alt
from sqlalchemy import create_engine, text
from sqlalchemy.exc import IntegrityError
import json
import re
import urllib.request
import urllib.error
import hashlib
import hmac
import secrets
from datetime import datetime
from html import escape

# =========================================================
# CRASHTEST AI | Streamlit Business Intelligence Platform
# v7 - Hackathon Edition
#
#  New in v7   : Competitor activity, capacity limits
#
#  Core        : Monte Carlo engine, Crash Safety Rating, Stress Lab,
#                Risk Tornado, Rescue Plan optimizer, Danger Curve
#  New in v6   : Quick Setup (1 page), Instant Demo mode, Go / No-Go
#                verdict, Sensitivity Heatmap, Funding Planner,
#                Pricing Optimizer, Scenario Compare, Action Plan,
#                Investor Pitch mode, richer investor one-pager
# =========================================================

st.set_page_config(
    page_title="CRASHTEST AI",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

BUSINESS_CATEGORIES = [
    "Cafe", "Restaurant", "Retail", "Technology", "Service", "Other"
]

NAV_ITEMS = [
    "Setup",
    "Overview",
    "Chatbot",
    "Pitch",
    "Analysis",
    "Simulation",
    "Risk",
    "Stress Lab",
    "Heatmap",
    "Pricing",
    "Funding",
    "Rescue Plan",
    "Action Plan",
    "What-if",
    "Compare",
    "Break-even",
    "Reports",
]

NAV_ICONS = {
    "Setup": "🧭", "Overview": "🏠", "Pitch": "🎤", "Analysis": "📈",
    "Simulation": "🎲", "Risk": "🛡️", "Stress Lab": "💥", "Heatmap": "🔥",
    "Pricing": "🏷️", "Funding": "💰", "Rescue Plan": "🛟", "Action Plan": "✅",
    "What-if": "🔀", "Compare": "⚔️", "Break-even": "⚖️", "Reports": "📄", "Chatbot": "🤖",
}

# Colour tokens (used by charts and HTML)
VIOLET = "#8069F2"
MINT = "#6FE3B0"
RED = "#FF6B81"
AMBER = "#FFC46B"
CYAN = "#5CD3FF"
GRID = "#2A3046"
MUTED = "#AAB2C8"

# -------------------------- THEME --------------------------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Sora:wght@600;700;800&display=swap');
:root { color-scheme: dark; }
html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
h1, h2, h3, h4, .display { font-family: 'Sora', 'DM Sans', sans-serif; }
.stApp {
    background:
        radial-gradient(900px 500px at 85% -10%, rgba(128,105,242,0.16), transparent 60%),
        radial-gradient(700px 400px at -10% 10%, rgba(92,211,255,0.07), transparent 60%),
        #0F1220;
    color: #F4F5FA;
}
[data-testid="stHeader"] { background: rgba(15,18,32,0.85); backdrop-filter: blur(8px); }
[data-testid="stSidebar"] {
    background: linear-gradient(180deg,#1A1E2F 0%,#151827 100%);
    border-right: 1px solid #2E3550;
}
[data-testid="stSidebar"] > div:first-child { padding-top: 1.2rem; }
[data-testid="stSidebar"] * { color: #F3F4FA; }
h1, h2, h3, h4 { color: #F7F7FC !important; letter-spacing: -0.4px; }
p, label, .stMarkdown { color: #D9DCE8; }

/* ---------- metrics ---------- */
div[data-testid="stMetric"] {
    background: linear-gradient(150deg,#232940,#1B2033);
    border: 1px solid #343C58;
    border-left: 3px solid #8069F2;
    padding: 16px 18px;
    border-radius: 14px;
}
div[data-testid="stMetricLabel"] { color: #AEB7D0 !important; }
div[data-testid="stMetricValue"] { color: #FFFFFF !important; font-weight: 700; font-family: 'Sora', sans-serif; }
div[data-testid="stMetricDelta"] { color: #A9E8C4 !important; }
div[data-testid="stTabs"] button { color: #DCE0F0; }

/* ---------- buttons ---------- */
.stButton > button, .stDownloadButton > button {
    border-radius: 10px;
    border: 1px solid #6554B8;
    background: linear-gradient(135deg,#6B55E0,#8069F2);
    color: white;
    font-weight: 700;
    min-height: 42px;
    transition: transform .12s ease, box-shadow .12s ease;
}
.stButton > button:hover, .stDownloadButton > button:hover {
    border-color: #B3A6FF;
    background: linear-gradient(135deg,#7863EA,#9A87FF);
    color: white;
    transform: translateY(-1px);
    box-shadow: 0 6px 18px rgba(128,105,242,0.35);
}
.stButton > button:focus-visible { outline: 2px solid #6FE3B0; outline-offset: 2px; }

/* ---------- inputs ---------- */
.stTextInput input, .stNumberInput input, .stSelectbox div, .stTextArea textarea {
    background: #1E2336 !important;
    color: #F7F7FC !important;
}
[data-baseweb="select"] > div {
    background: #1E2336 !important; color: #F7F7FC !important; border-color: #414960 !important;
}
div[data-testid="stForm"] {
    background: #1A1E31;
    border: 1px solid #343C58;
    border-radius: 18px;
    padding: 22px;
}
hr { border-color: #2E3550; }
[data-baseweb="input"], [data-baseweb="base-input"], [data-baseweb="input"] input {
    background-color: #1E2336 !important;
}
.stTextInput input::placeholder, .stNumberInput input::placeholder,
.stTextArea textarea::placeholder, [data-baseweb="select"] input::placeholder {
    color: #7C86A6 !important; opacity: 1 !important; font-style: italic; font-weight: 400;
}
.stTextInput input:not(:placeholder-shown), .stNumberInput input:not(:placeholder-shown) {
    color: #8CF2C0 !important; font-weight: 700 !important; font-style: normal;
}

/* ---------- radio choices ---------- */
div[role="radiogroup"] label p { color: #F4F5FA !important; font-size: 15px; }
div[role="radiogroup"] label[data-baseweb="radio"] {
    background: #1E2336; border: 1px solid #414960; border-radius: 10px;
    padding: 6px 14px; margin-right: 6px;
}
div[role="radiogroup"] label[data-baseweb="radio"]:has(input:checked) {
    border-color: #6FE3B0; background: #1B3A33;
}
div[role="radiogroup"] label[data-baseweb="radio"]:has(input:checked) p {
    color: #8CF2C0 !important; font-weight: 700;
}
/* sidebar menu: vertical list */
[data-testid="stSidebar"] div[role="radiogroup"] { gap: 4px; }
[data-testid="stSidebar"] div[role="radiogroup"] label[data-baseweb="radio"] {
    width: 100%; margin-right: 0; border: 1px solid transparent; background: transparent;
    padding: 9px 12px;
}
[data-testid="stSidebar"] div[role="radiogroup"] label[data-baseweb="radio"]:hover { background: #222844; }
[data-testid="stSidebar"] div[role="radiogroup"] label[data-baseweb="radio"]:has(input:checked) {
    background: linear-gradient(90deg,#3A2F7A,#262B48); border-color: #5B4DB8;
}
[data-testid="stSidebar"] div[role="radiogroup"] label[data-baseweb="radio"]:has(input:checked) p { color: #FFFFFF !important; }
[data-testid="stSidebar"] div[role="radiogroup"] label > div:first-child { display: none; }

/* ---------- layout ---------- */
.block-container { max-width: 1180px; width: 100%; padding: 2rem 2rem 3rem 2rem; }
.main .block-container div[data-testid="stForm"] { max-width: 780px; margin-left: auto; margin-right: auto; }
.main .block-container div[data-testid="stProgressBar"] { max-width: 780px; margin-left: auto; margin-right: auto; }
div[data-testid="stProgressBar"] > div > div { background-color: #8069F2; }

/* ---------- page header ---------- */
.page-top { display:flex; align-items:center; gap:10px; margin-bottom: 6px; }
.page-top .dot { width:9px; height:9px; border-radius:50%; background:#6FE3B0; box-shadow:0 0 12px #6FE3B0; }
.page-top .brand { font-family:'Sora',sans-serif; font-weight:700; font-size:13px; color:#A998FF; letter-spacing:.5px; }
.page-title { font-family:'Sora',sans-serif; font-size:34px; font-weight:800; line-height:1.15; margin:0;
    background: linear-gradient(90deg,#FFFFFF,#C9C0FF); -webkit-background-clip:text; background-clip:text; color:transparent; }
.page-sub { color:#AAB2C8; font-size:14px; margin:6px 0 0 0; }

.brand-title { font-family:'Sora',sans-serif; font-size:20px; font-weight:800; letter-spacing:.2px; }
.brand-sub { font-size:11px; color:#9DA9C8; }
.small-stat { color:#AEB7D0; font-size:12px; font-weight:700; margin: 6px 0 4px 0; }
.page-kicker { color:#B7B0F5; font-size:12px; font-weight:700; }
.muted { color:#AAB2C8; font-size:12.5px; }

/* ---------- hero ---------- */
.hero {
    position:relative; overflow:hidden;
    background: linear-gradient(120deg,#1D2240 0%,#2A2160 58%,#3B2B78 100%);
    border:1px solid #4B4775; border-radius:22px; padding:28px 32px; margin:14px 0 22px 0;
}
.hero::after {
    content:""; position:absolute; right:-90px; top:-90px; width:300px; height:300px;
    background: radial-gradient(circle, rgba(128,105,242,0.45), transparent 70%); pointer-events:none;
}
.hero h2 { margin:8px 0 8px 0; font-size:28px; }
.hero p { color:#C7CBE0; margin-bottom:0; max-width:560px; }
.hero-row { display:flex; justify-content:space-between; align-items:center; gap:24px; flex-wrap:wrap; position:relative; z-index:1; }

/* ---------- crash safety rating ---------- */
.rating-card {
    background: rgba(15,18,32,0.55); border:1px solid #5A5490; border-radius:16px;
    padding:14px 20px; text-align:center; min-width:230px;
}
.rating-label { font-size:11px; color:#B7B0F5; font-weight:700; letter-spacing:.8px; }
.stars { font-size:34px; letter-spacing:4px; line-height:1.2; }
.stars .on { color:#FFC46B; text-shadow:0 0 14px rgba(255,196,107,.55); }
.stars .off { color:#3C4160; }
.rating-sub { font-size:12.5px; color:#D9DCE8; margin-top:2px; }

/* ---------- panels ---------- */
.panel {
    background:#1A1F32; border:1px solid #343C58; border-radius:16px; padding:16px 20px; margin-bottom:12px;
}
.section-title { font-family:'Sora',sans-serif; color:#F4F5FA; font-weight:700; font-size:17px; margin:14px 0 2px 0; }

/* ---------- survival ring ---------- */
.ring-wrap { padding: 6px 0 10px 0; }
.ring {
    width:176px; height:176px; border-radius:50%; margin:0 auto; display:grid; place-items:center;
    background: conic-gradient(var(--c) calc(var(--p) * 1%), #2A3046 0);
}
.ring-in {
    width:140px; height:140px; border-radius:50%; background:#1A1F32;
    display:flex; flex-direction:column; align-items:center; justify-content:center;
}
.ring-in b { font-family:'Sora',sans-serif; font-size:34px; color:#fff; line-height:1; }
.ring-in span { font-size:11.5px; color:#AAB2C8; margin-top:6px; text-align:center; padding:0 12px; }

/* ---------- insights ---------- */
.insight-grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(300px,1fr)); gap:12px; margin: 8px 0 18px 0; }
.insight {
    background:#1A1F32; border:1px solid #343C58; border-left:4px solid #8069F2;
    border-radius:14px; padding:14px 16px;
}
.insight.good { border-left-color:#6FE3B0; }
.insight.warn { border-left-color:#FFC46B; }
.insight.risk { border-left-color:#FF6B81; }
.insight .t { font-weight:700; color:#F4F5FA; margin-bottom:3px; }
.insight .b { color:#C4C9D9; font-size:13.5px; line-height:1.5; }

/* ---------- callout ---------- */
.callout {
    background:linear-gradient(120deg,#2A2250,#1E2340); border:1px solid #5B4DB8; border-radius:16px;
    padding:16px 20px; margin: 10px 0 16px 0;
}
.callout .t { font-family:'Sora',sans-serif; font-weight:700; font-size:16px; color:#fff; }
.callout .b { color:#D2D6EA; font-size:14px; margin-top:4px; }

/* ---------- tags ---------- */
.status-pill { display:inline-block; padding:6px 12px; border-radius:20px; background:#174C3C; color:#A8F0D0; font-size:11px; font-weight:700; }
.status-warn { background:#5B4320; color:#FFE0A0; }
.status-risk { background:#5B2933; color:#FFC0C9; }
.input-legend { text-align:center; font-size:12px; color:#AAB2C8; margin:2px 0 10px 0; }

/* ---------- v6: action cards, pitch slides, verdict ---------- */
.action-card {
    background:#1A1F32; border:1px solid #343C58; border-radius:14px; padding:14px 18px; margin-bottom:10px;
    display:flex; gap:14px; align-items:flex-start;
}
.action-card .prio { font-family:'Sora',sans-serif; font-weight:800; font-size:11px; padding:5px 10px;
    border-radius:20px; letter-spacing:.6px; white-space:nowrap; }
.prio.high { background:#5B2933; color:#FFC0C9; }
.prio.med { background:#5B4320; color:#FFE0A0; }
.prio.low { background:#174C3C; color:#A8F0D0; }
.action-card .t { font-weight:700; color:#F4F5FA; }
.action-card .b { color:#C4C9D9; font-size:13.5px; line-height:1.5; margin-top:2px; }

.slide {
    background:linear-gradient(135deg,#1A1F3A,#241C52); border:1px solid #4B4775; border-radius:22px;
    padding:30px 36px; margin:14px 0; position:relative; overflow:hidden;
}
.slide::after {
    content:""; position:absolute; right:-80px; bottom:-80px; width:260px; height:260px;
    background: radial-gradient(circle, rgba(111,227,176,0.18), transparent 70%); pointer-events:none;
}
.slide .num { font-family:'Sora',sans-serif; font-size:12px; color:#B7B0F5; font-weight:700; letter-spacing:1px; }
.slide h2 { margin:6px 0 10px 0; font-size:26px; }
.slide p { color:#D2D6EA; max-width:720px; font-size:15px; line-height:1.6; }
.kpi-row { display:flex; gap:14px; flex-wrap:wrap; margin-top:12px; position:relative; z-index:1; }
.kpi { background:rgba(15,18,32,.6); border:1px solid #4B4775; border-radius:14px; padding:12px 18px; min-width:150px; }
.kpi span { display:block; font-size:11.5px; color:#AAB2C8; }
.kpi b { font-family:'Sora',sans-serif; font-size:24px; color:#fff; }
.demo-badge { display:inline-block; background:#5B4320; color:#FFE0A0; border-radius:20px; padding:4px 10px; font-size:11px; font-weight:700; }


/* ---------- number input stepper (+ / -) fix ---------- */
.stNumberInput [data-baseweb="input"] { overflow: visible !important; }
.stNumberInput button,
[data-testid="stNumberInputStepUp"],
[data-testid="stNumberInputStepDown"] {
    background: #2A3046 !important;
    color: #F4F5FA !important;
    border: none !important;
    min-height: 0 !important;
    opacity: 1 !important;
    pointer-events: auto !important;
    cursor: pointer !important;
    transform: none !important;
    box-shadow: none !important;
}
.stNumberInput button:hover,
[data-testid="stNumberInputStepUp"]:hover,
[data-testid="stNumberInputStepDown"]:hover { background: #3A2F7A !important; }
.stNumberInput button svg,
[data-testid="stNumberInputStepUp"] svg,
[data-testid="stNumberInputStepDown"] svg { fill: #F4F5FA !important; color: #F4F5FA !important; }
.stNumberInput button:disabled,
[data-testid="stNumberInputStepUp"]:disabled,
[data-testid="stNumberInputStepDown"]:disabled { opacity: .35 !important; cursor: not-allowed !important; }


/* =====================================================
   v7 PREMIUM THEME: motion, glass, glow
   ===================================================== */
@keyframes fadeUp { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: none; } }
@keyframes drift { 0% { transform: translate(0,0) scale(1); } 50% { transform: translate(40px,-30px) scale(1.12); } 100% { transform: translate(0,0) scale(1); } }
@keyframes heroShift { 0% { background-position: 0% 50%; } 50% { background-position: 100% 50%; } 100% { background-position: 0% 50%; } }
@keyframes pulseGlow { 0%,100% { box-shadow: 0 0 0 0 rgba(111,227,176,.0); } 50% { box-shadow: 0 0 34px 2px rgba(111,227,176,.25); } }
@keyframes shine { 0% { left: -60%; } 100% { left: 130%; } }

/* floating colour orbs behind everything */
.stApp::before, .stApp::after {
    content: ""; position: fixed; z-index: 0; pointer-events: none; border-radius: 50%; filter: blur(70px); opacity: .55;
}
.stApp::before { width: 420px; height: 420px; left: -120px; top: 12%;
    background: radial-gradient(circle, rgba(92,211,255,.30), transparent 70%); animation: drift 18s ease-in-out infinite; }
.stApp::after { width: 480px; height: 480px; right: -140px; bottom: -80px;
    background: radial-gradient(circle, rgba(128,105,242,.38), transparent 70%); animation: drift 22s ease-in-out infinite reverse; }
[data-testid="stAppViewContainer"], [data-testid="stSidebar"] { position: relative; z-index: 1; }

/* gentle entrance for every block */
[data-testid="stVerticalBlock"] > [data-testid="stElementContainer"] { animation: fadeUp .4s ease both; }

/* page title accent underline */
.page-title::after {
    content: ""; display: block; width: 64px; height: 4px; margin-top: 10px; border-radius: 4px;
    background: linear-gradient(90deg, #6FE3B0, #8069F2, #5CD3FF);
}

/* metric cards: glass + lift + glow */
div[data-testid="stMetric"] {
    background: linear-gradient(145deg, rgba(35,41,64,.85), rgba(27,32,51,.85));
    backdrop-filter: blur(10px);
    border: 1px solid rgba(128,105,242,.28);
    border-left: 4px solid #8069F2;
    border-radius: 18px;
    box-shadow: 0 8px 26px rgba(8,10,24,.45), inset 0 1px 0 rgba(255,255,255,.05);
    transition: transform .18s ease, box-shadow .18s ease, border-color .18s ease;
}
div[data-testid="stMetric"]:hover {
    transform: translateY(-4px);
    border-color: rgba(111,227,176,.55);
    box-shadow: 0 14px 34px rgba(8,10,24,.55), 0 0 22px rgba(128,105,242,.28);
}
div[data-testid="stMetricValue"] { font-size: 1.9rem !important; letter-spacing: -.5px; }

/* buttons: gradient + shine sweep */
.stButton > button, .stDownloadButton > button, .stFormSubmitButton > button {
    position: relative; overflow: hidden; border-radius: 12px; letter-spacing: .2px;
    box-shadow: 0 6px 18px rgba(107,85,224,.30);
}
.stButton > button::after, .stDownloadButton > button::after, .stFormSubmitButton > button::after {
    content: ""; position: absolute; top: 0; left: -60%; width: 40%; height: 100%;
    background: linear-gradient(100deg, transparent, rgba(255,255,255,.28), transparent); transform: skewX(-20deg);
}
.stButton > button:hover::after, .stDownloadButton > button:hover::after, .stFormSubmitButton > button:hover::after {
    animation: shine .7s ease;
}
.stButton > button:active, .stFormSubmitButton > button:active { transform: translateY(1px) scale(.99); }

/* inputs: rounded + glow focus */
.stTextInput input, .stNumberInput input, .stTextArea textarea { border-radius: 12px !important; }
[data-baseweb="input"], [data-baseweb="base-input"] { border-radius: 12px !important; }
[data-baseweb="input"]:focus-within {
    border-color: #6FE3B0 !important; box-shadow: 0 0 0 3px rgba(111,227,176,.20) !important;
}
[data-baseweb="select"] > div { border-radius: 12px !important; }

/* the + / - steppers: violet pills */
.stNumberInput button,
[data-testid="stNumberInputStepUp"],
[data-testid="stNumberInputStepDown"] {
    background: linear-gradient(135deg, #6B55E0, #8069F2) !important;
    border-radius: 9px !important; margin: 3px 2px !important; width: 30px !important;
    transition: transform .12s ease, filter .12s ease !important;
}
.stNumberInput button:hover,
[data-testid="stNumberInputStepUp"]:hover,
[data-testid="stNumberInputStepDown"]:hover { transform: scale(1.12) !important; filter: brightness(1.15); background: linear-gradient(135deg, #7863EA, #9A87FF) !important; }
.stNumberInput button:active { transform: scale(.94) !important; }

/* sliders */
div[data-baseweb="slider"] div[role="slider"] { background: #6FE3B0 !important; box-shadow: 0 0 0 5px rgba(111,227,176,.22); }

/* tabs as pills */
div[data-testid="stTabs"] [data-baseweb="tab-list"] { gap: 8px; border-bottom: none; }
div[data-testid="stTabs"] button[role="tab"] {
    background: #1E2336; border: 1px solid #343C58; border-radius: 999px; padding: 6px 18px; transition: all .15s ease;
}
div[data-testid="stTabs"] button[role="tab"]:hover { border-color: #8069F2; }
div[data-testid="stTabs"] button[role="tab"][aria-selected="true"] {
    background: linear-gradient(135deg,#3A2F7A,#5B4DB8); border-color: #8069F2; color: #fff; font-weight: 700;
}
div[data-testid="stTabs"] [data-baseweb="tab-highlight"], div[data-testid="stTabs"] [data-baseweb="tab-border"] { display: none; }

/* sidebar polish */
[data-testid="stSidebar"] { box-shadow: 6px 0 30px rgba(5,7,18,.5); }
[data-testid="stSidebar"] div[role="radiogroup"] label[data-baseweb="radio"] { border-radius: 12px; transition: all .15s ease; }
[data-testid="stSidebar"] div[role="radiogroup"] label[data-baseweb="radio"]:hover { transform: translateX(4px); }
[data-testid="stSidebar"] div[role="radiogroup"] label[data-baseweb="radio"]:has(input:checked) {
    box-shadow: 0 0 20px rgba(128,105,242,.35), inset 3px 0 0 #6FE3B0;
}

/* hero: living gradient */
.hero {
    background: linear-gradient(120deg,#1D2240,#2A2160,#3B2B78,#1F3B6B,#2A2160);
    background-size: 240% 240%; animation: heroShift 14s ease infinite;
    box-shadow: 0 18px 50px rgba(20,16,60,.55);
}
.rating-card { backdrop-filter: blur(10px); animation: pulseGlow 3.4s ease-in-out infinite; }
.stars .on { animation: pulseGlow 3s ease-in-out infinite; }

/* panels, insights, callouts, slides, actions */
.panel, .insight, .action-card {
    transition: transform .16s ease, box-shadow .16s ease, border-color .16s ease;
}
.panel:hover, .insight:hover, .action-card:hover {
    transform: translateY(-3px); box-shadow: 0 12px 28px rgba(8,10,24,.5); border-color: #5B4DB8;
}
.callout {
    border-radius: 18px; box-shadow: 0 10px 30px rgba(8,10,24,.45);
    background: linear-gradient(120deg,#2A2250,#1E2340,#22305A); position: relative; overflow: hidden;
}
.callout::before { content: ""; position: absolute; left: 0; top: 0; bottom: 0; width: 5px; background: linear-gradient(#6FE3B0,#8069F2); }
.slide { box-shadow: 0 18px 46px rgba(10,8,40,.55); transition: transform .2s ease; }
.slide:hover { transform: translateY(-3px); }
.kpi { backdrop-filter: blur(8px); transition: transform .15s ease, border-color .15s ease; }
.kpi:hover { transform: translateY(-3px); border-color: #6FE3B0; }

/* survival ring glow */
.ring { box-shadow: 0 0 40px rgba(128,105,242,.35); }
.ring-in b { background: linear-gradient(90deg,#fff,#C9C0FF); -webkit-background-clip: text; background-clip: text; color: transparent; }

/* tables, alerts, expanders, progress, scrollbars */
div[data-testid="stDataFrame"] { border: 1px solid #343C58; border-radius: 14px; overflow: hidden; box-shadow: 0 8px 24px rgba(8,10,24,.35); }
div[data-testid="stAlert"] { border-radius: 14px; backdrop-filter: blur(6px); }
details[data-testid="stExpander"] { border: 1px solid #343C58 !important; border-radius: 14px !important; background: #1A1F32; }
div[data-testid="stProgressBar"] > div > div { background: linear-gradient(90deg,#6FE3B0,#8069F2) !important; border-radius: 8px; }
hr { border: none; height: 1px; background: linear-gradient(90deg, transparent, #4B4775, transparent); }
::-webkit-scrollbar { width: 10px; height: 10px; }
::-webkit-scrollbar-track { background: #12162A; }
::-webkit-scrollbar-thumb { background: linear-gradient(#5B4DB8,#3A2F7A); border-radius: 8px; }

/* login feature cards */
.feat-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; margin: 14px 0 6px 0; }
.feat { background: rgba(26,31,50,.75); border: 1px solid #343C58; border-radius: 14px; padding: 12px 8px;
    backdrop-filter: blur(8px); transition: transform .16s ease, border-color .16s ease; }
.feat:hover { transform: translateY(-4px); border-color: #6FE3B0; }
.feat .i { font-size: 22px; } .feat .t { font-size: 12px; color: #D9DCE8; font-weight: 700; margin-top: 4px; }
.auth-glow { text-shadow: 0 0 28px rgba(128,105,242,.65); }

@media (prefers-reduced-motion: reduce) {
    .stApp::before, .stApp::after, .hero, .rating-card, .stars .on,
    [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"] { animation: none !important; }
}

@media (max-width: 900px) {
    .block-container { padding: 1.2rem 1rem 2rem 1rem; }
    .page-title { font-size:26px; }
}
@media (prefers-reduced-motion: reduce) {
    .stButton > button, .stDownloadButton > button { transition: none; }
}
</style>
""", unsafe_allow_html=True)


# -------------------------- SMALL HELPERS --------------------------

def H(markup):
    """Render HTML without blank lines / indentation (Markdown-safe)."""
    flat = " ".join(line.strip() for line in markup.splitlines() if line.strip())
    st.markdown(flat, unsafe_allow_html=True)


def money(value):
    try:
        v = float(value)
    except (TypeError, ValueError):
        return "—"
    return f"₹{v:,.0f}" if abs(v) >= 1000 else f"₹{v:,.2f}"


def money_short(value):
    """Indian-style compact money: ₹1.2L, ₹3.5Cr."""
    try:
        v = float(value)
    except (TypeError, ValueError):
        return "—"
    sign = "-" if v < 0 else ""
    a = abs(v)
    if a >= 1e7:
        return f"{sign}₹{a / 1e7:.2f}Cr"
    if a >= 1e5:
        return f"{sign}₹{a / 1e5:.2f}L"
    if a >= 1e3:
        return f"{sign}₹{a / 1e3:.1f}K"
    return f"{sign}₹{a:,.0f}"


def style_chart(chart, height=320):
    return (
        chart.properties(height=height, background="rgba(0,0,0,0)")
        .configure_axis(labelColor=MUTED, titleColor=MUTED, gridColor=GRID, domainColor=GRID, tickColor=GRID)
        .configure_legend(labelColor="#D9DCE8", titleColor=MUTED, orient="top")
        .configure_view(strokeWidth=0)
    )


def show_chart(chart):
    try:
        st.altair_chart(chart, theme=None, width="stretch")
    except TypeError:
        st.altair_chart(chart, theme=None, use_container_width=True)


def ring_html(pct, label):
    pct = max(0.0, min(100.0, float(pct)))
    color = MINT if pct >= 75 else AMBER if pct >= 50 else RED
    return (
        f'<div class="ring-wrap"><div class="ring" style="--p:{pct:.1f};--c:{color}">'
        f'<div class="ring-in"><b>{pct:.0f}%</b><span>{escape(label)}</span></div></div></div>'
    )


def stars_html(n):
    return "".join(f'<span class="{"on" if i < n else "off"}">★</span>' for i in range(5))


def section(title, sub=None):
    H(f'<div class="section-title">{title}</div>' + (f'<div class="muted">{sub}</div>' if sub else ""))


# -------------------------- DATABASE --------------------------
# Uses Supabase (online Postgres) when DATABASE_URL is set in Streamlit
# Secrets. Otherwise falls back to a local SQLite file (for testing only).

@st.cache_resource
def get_engine():
    """Use Supabase (online) if DATABASE_URL is set, otherwise a local SQLite file."""
    try:
        url = st.secrets["DATABASE_URL"]
    except Exception:
        url = "sqlite:///crashtest_ai.db"
    if url.startswith("postgres://"):
        url = url.replace("postgres://", "postgresql://", 1)
    return create_engine(url, pool_pre_ping=True)


@st.cache_resource
def init_db():
    engine = get_engine()
    pk = "SERIAL PRIMARY KEY" if engine.dialect.name == "postgresql" else "INTEGER PRIMARY KEY AUTOINCREMENT"
    with engine.begin() as conn:
        conn.execute(text(f"""
            CREATE TABLE IF NOT EXISTS users (
                id {pk},
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """))
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS workspaces (
                user_id INTEGER PRIMARY KEY,
                details TEXT NOT NULL,
                results TEXT,
                updated_at TEXT NOT NULL
            )
        """))
    return True


def hash_password(password, salt=None):
    salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt.encode("utf-8"), 260000
    ).hex()
    return f"{salt}${digest}"


def verify_password(password, stored):
    try:
        salt, expected = stored.split("$", 1)
        actual = hash_password(password, salt).split("$", 1)[1]
        return hmac.compare_digest(actual, expected)
    except (ValueError, AttributeError):
        return False


def default_details():
    """No pre-filled business assumptions: users must enter their own data."""
    return {
        "name": "",
        "type": "",
        "location": "",
        "investment": None,
        "working_capital": None,
        "price": None,
        "customers": None,
        "cogs_pct": None,
        "rent": None,
        "salary": None,
        "expenses": None,
        "marketing": None,
        "months": None,
        "runs": 1000,
        "demand_volatility_pct": None,
        "monthly_growth_pct": None,
        "cost_inflation_pct": None,
        "downturn_probability_pct": None,
        "downturn_drop_min_pct": None,
        "downturn_drop_max_pct": None,
        "downturn_duration_min": None,
        "downturn_duration_max": None,
        "emergency_probability_pct": None,
        "emergency_min": None,
        "emergency_max": None,
        "rent_shock_probability_pct": None,
        "rent_increase_pct": None,
        # Competitor activity (0 = none)
        "competitor_probability_pct": 0,
        "competitor_demand_loss_pct": 0,
        "competitor_price_cut_pct": 0,
        # Capacity limits (0 = no limit)
        "max_customers": 0,
        "staff_count": 0,
        "customers_per_staff": 0,
        "stock_limit": 0,
    }


def load_workspace(user_id):
    with get_engine().connect() as conn:
        row = conn.execute(
            text("SELECT details, results FROM workspaces WHERE user_id=:uid"),
            {"uid": user_id},
        ).mappings().first()
    if not row:
        return default_details(), None
    try:
        stored_details = json.loads(row["details"]) or {}
        if not isinstance(stored_details, dict):
            return default_details(), None

        # Migrate older workspaces safely.
        details = default_details()
        details.update(stored_details)
        if not details.get("type"):
            details["type"] = stored_details.get("category", "")

        results = json.loads(row["results"]) if row["results"] else None
        return details, results
    except (TypeError, json.JSONDecodeError):
        return default_details(), None


def save_workspace():
    # Guests (demo mode) have no user_id, so nothing is written to the database.
    if not st.session_state.get("logged_in") or st.session_state.get("user_id") is None:
        return
    results = st.session_state.results
    with get_engine().begin() as conn:
        conn.execute(text("""
            INSERT INTO workspaces(user_id, details, results, updated_at)
            VALUES(:uid, :details, :results, :updated)
            ON CONFLICT(user_id) DO UPDATE SET
                details=excluded.details,
                results=excluded.results,
                updated_at=excluded.updated_at
        """), {
            "uid": st.session_state.user_id,
            "details": json.dumps(st.session_state.details, default=float),
            "results": json.dumps(results, default=float) if results else None,
            "updated": datetime.now().isoformat(timespec="seconds"),
        })


init_db()


# -------------------------- SESSION --------------------------

def init_session():
    initial = {
        "logged_in": False,
        "user_id": None,
        "email": "",
        "details": default_details(),
        "results": None,
        "onboarding_step": 0,
        "page_choice": "Overview",
        "page_to_set": None,
        "auth_mode": "Login",
        "saved_scenarios": [],
        "action_done": {},
    }
    for key, value in initial.items():
        if key not in st.session_state:
            st.session_state[key] = value


init_session()


def navigate(page):
    st.session_state.page_to_set = page
    st.rerun()


# -------------------------- AUTH --------------------------

def create_account(email, password, confirm):
    email = email.strip().lower()
    if not email or "@" not in email or "." not in email.rsplit("@", 1)[-1]:
        return False, "Enter a valid email address."
    if len(password) < 8:
        return False, "Password must be at least 8 characters."
    if password != confirm:
        return False, "Passwords do not match."
    try:
        with get_engine().begin() as conn:
            conn.execute(
                text("INSERT INTO users(email,password_hash,created_at) VALUES(:e,:p,:c)"),
                {"e": email, "p": hash_password(password),
                 "c": datetime.now().isoformat(timespec="seconds")},
            )
        return True, "Account created. Please log in."
    except IntegrityError:
        return False, "This email is already registered. Please log in."


def login(email, password):
    email = email.strip().lower()
    with get_engine().connect() as conn:
        row = conn.execute(
            text("SELECT id, email, password_hash FROM users WHERE email=:e"),
            {"e": email},
        ).mappings().first()
    if row and verify_password(password, row["password_hash"]):
        details, results = load_workspace(row["id"])
        st.session_state.logged_in = True
        st.session_state.user_id = row["id"]
        st.session_state.email = row["email"]
        st.session_state.details = details
        st.session_state.results = results
        st.session_state.onboarding_step = 0
        st.session_state.saved_scenarios = []
        st.session_state.page_to_set = "Overview" if results else "Setup"
        return True
    return False


def auth_page():
    st.markdown("<br>", unsafe_allow_html=True)
    left, center, right = st.columns([1, 1.25, 1])
    with center:
        H("""
        <div style="text-align:center;margin-bottom:22px">
          <div style="font-size:46px">📊</div>
          <div class="display auth-glow" style="font-size:38px;font-weight:800;color:#B7A9FF">CRASHTEST AI</div>
          <div style="color:#AAB2C8;font-size:13px;margin-top:2px">Business intelligence platform</div>
          <p style="color:#C4C9D9;margin-top:14px">Crash-test your business idea on paper before it costs you real money.</p>
          <div style="display:flex;gap:8px;justify-content:center;flex-wrap:wrap;margin-top:6px">
            <span class="status-pill">★ Crash Safety Rating</span>
            <span class="status-pill">💥 Stress Lab</span>
            <span class="status-pill">🛟 Rescue Plan</span>
            <span class="status-pill">💰 Funding Planner</span>
          </div>
          <div class="feat-grid">
            <div class="feat"><div class="i">🎲</div><div class="t">1,000+ simulated futures</div></div>
            <div class="feat"><div class="i">🌪️</div><div class="t">Perfect-storm stress tests</div></div>
            <div class="feat"><div class="i">🎤</div><div class="t">Investor pitch in 1 click</div></div>
          </div>
        </div>
        """)

        # One-click guest mode: ideal for judges and live demos.
        if st.button("🚀 Try instant demo (no signup)", type="primary", width="stretch"):
            start_demo()
            st.rerun()
        st.caption("Loads a sample cafe with realistic numbers. Nothing is saved.")
        st.divider()

        tab_login, tab_register = st.tabs(["Login", "Create account"])
        with tab_login:
            with st.form("login_form"):
                email = st.text_input("Email address", placeholder="you@example.com")
                password = st.text_input("Password", type="password")
                submitted = st.form_submit_button("Sign in", width="stretch")
            if submitted:
                if login(email, password):
                    st.rerun()
                st.error("Email or password is incorrect.")
        with tab_register:
            with st.form("register_form"):
                new_email = st.text_input("Email address", key="reg_email")
                new_password = st.text_input("Create password", type="password", key="reg_password")
                confirm = st.text_input("Confirm password", type="password")
                submitted = st.form_submit_button("Create account", width="stretch")
            if submitted:
                ok, message = create_account(new_email, new_password, confirm)
                (st.success if ok else st.error)(message)


# -------------------------- INPUT VALIDATION --------------------------

COMPETITOR_KEYS = ["competitor_probability_pct", "competitor_demand_loss_pct", "competitor_price_cut_pct"]
CAPACITY_KEYS = ["max_customers", "staff_count", "customers_per_staff", "stock_limit"]


def capacity_limits(d):
    """Active monthly capacity limits as {name: customers/sales per month}."""
    limits = {}
    if float(d.get("max_customers") or 0) > 0:
        limits["Maximum customers"] = float(d["max_customers"])
    staff = float(d.get("staff_count") or 0) * float(d.get("customers_per_staff") or 0)
    if staff > 0:
        limits["Staff"] = staff
    if float(d.get("stock_limit") or 0) > 0:
        limits["Stock"] = float(d["stock_limit"])
    return limits


def effective_capacity(d):
    """The tightest limit as (value, name); (inf, None) when nothing is limited."""
    limits = capacity_limits(d)
    if not limits:
        return float("inf"), None
    name = min(limits, key=limits.get)
    return limits[name], name


def validate_business_details(details):
    """Validate all user-entered assumptions before running Monte Carlo."""
    if not isinstance(details, dict):
        return False, "Business details are missing."

    required = [
        "investment", "working_capital", "price", "customers", "cogs_pct",
        "rent", "salary", "expenses", "marketing", "months", "runs",
        "demand_volatility_pct", "monthly_growth_pct", "cost_inflation_pct",
        "downturn_probability_pct", "downturn_drop_min_pct",
        "downturn_drop_max_pct", "downturn_duration_min",
        "downturn_duration_max", "emergency_probability_pct",
        "emergency_min", "emergency_max", "rent_shock_probability_pct",
        "rent_increase_pct"
    ]

    missing = [key for key in required if details.get(key) is None]
    if missing:
        return False, "Please complete every financial and risk input before running the assessment."

    try:
        values = {key: float(details[key]) for key in required}
    except (TypeError, ValueError):
        return False, "All financial and risk inputs must be valid numbers."

    if not all(np.isfinite(value) for value in values.values()):
        return False, "Inputs must contain finite numbers only."

    non_negative = [
        "investment", "working_capital", "price", "customers", "rent",
        "salary", "expenses", "marketing", "demand_volatility_pct",
        "cost_inflation_pct", "downturn_drop_min_pct",
        "downturn_drop_max_pct", "emergency_min", "emergency_max",
        "rent_increase_pct"
    ]
    if any(values[key] < 0 for key in non_negative):
        return False, "Financial amounts and non-negative percentages cannot be below zero."

    if values["price"] <= 0:
        return False, "Average selling price must be greater than zero."
    if values["working_capital"] <= 0:
        return False, "Working capital must be greater than zero."
    if not 0 <= values["cogs_pct"] < 100:
        return False, "Direct variable cost must be between 0% and 99.99%."
    if values["monthly_growth_pct"] <= -100:
        return False, "Monthly customer growth must be greater than -100%."
    if not 0 <= values["cost_inflation_pct"] <= 100:
        return False, "Monthly cost inflation must be between 0% and 100%."
    if values["demand_volatility_pct"] > 300:
        return False, "Demand volatility above 300% is not supported; check your estimate."

    probability_fields = [
        "downturn_probability_pct", "emergency_probability_pct",
        "rent_shock_probability_pct"
    ]
    if any(not 0 <= values[key] <= 100 for key in probability_fields):
        return False, "Risk probabilities must be between 0% and 100%."

    if values["downturn_drop_min_pct"] > 100 or values["downturn_drop_max_pct"] > 100:
        return False, "Downturn demand drops cannot exceed 100%."
    if values["downturn_drop_min_pct"] > values["downturn_drop_max_pct"]:
        return False, "Minimum downturn drop cannot exceed maximum downturn drop."
    if values["emergency_min"] > values["emergency_max"]:
        return False, "Minimum unexpected expense cannot exceed maximum expense."
    if values["downturn_duration_min"] < 1 or values["downturn_duration_max"] < 1:
        return False, "Downturn duration must be at least one month."
    if values["downturn_duration_min"] > values["downturn_duration_max"]:
        return False, "Minimum downturn duration cannot exceed maximum duration."

    for key in COMPETITOR_KEYS + CAPACITY_KEYS:
        try:
            v = float(details.get(key) or 0)
        except (TypeError, ValueError):
            return False, "Competitor and capacity inputs must be valid numbers."
        if not np.isfinite(v) or v < 0:
            return False, "Competitor and capacity inputs cannot be negative."
        if key in COMPETITOR_KEYS and v > 100:
            return False, "Competitor percentages must be between 0% and 100%."
    if bool(details.get("staff_count")) != bool(details.get("customers_per_staff")):
        return False, "For a staff limit, enter both staff count and customers per staff (or set both to 0)."

    if int(values["months"]) not in [3, 6, 12, 18, 24, 36, 60]:
        return False, "Choose a supported forecast period."
    if int(values["runs"]) not in [100, 500, 1000, 2000, 5000, 10000]:
        return False, "Choose a supported number of Monte Carlo runs."

    return True, "Inputs validated successfully."


# -------------------------- SIMULATION ENGINE --------------------------

MODEL_VERSION = 6
DEFAULT_SEED = 42


def simulate_business(details, seed=DEFAULT_SEED):
    """
    Monte Carlo simulation using startup-specific user inputs.

    Every random component (demand, downturns, rent shocks, emergencies) has its
    own random stream derived from the seed. This gives "common random numbers":
    when one assumption is changed (stress test, what-if, rescue plan) the
    other random draws stay identical, so differences between scenarios come
    from the change itself rather than from sampling noise.

    The probabilities describe simulated scenarios, not guaranteed outcomes.
    Raises ValueError if any required input is missing or invalid.
    """
    valid, message = validate_business_details(details)
    if not valid:
        raise ValueError(message)

    seed = None if seed is None else int(seed)
    streams = np.random.SeedSequence(seed).spawn(6)
    g_demand, g_down, g_rent, g_emerg, g_sample, g_comp = [np.random.default_rng(s) for s in streams]

    runs = int(details["runs"])
    months = int(details["months"])
    month_no = np.arange(1, months + 1)
    idx = np.arange(months)[None, :]

    starting_cash = float(details["working_capital"])
    price = float(details["price"])
    customers = float(details["customers"])
    cogs_rate = float(details["cogs_pct"]) / 100
    investment = float(details["investment"])

    rent = float(details["rent"])
    fixed_monthly_cost = rent + float(details["salary"]) + float(details["expenses"]) + float(details["marketing"])

    demand_volatility = float(details["demand_volatility_pct"]) / 100
    monthly_growth = float(details["monthly_growth_pct"]) / 100
    inflation = float(details["cost_inflation_pct"]) / 100

    downturn_probability = float(details["downturn_probability_pct"]) / 100
    downturn_min = float(details["downturn_drop_min_pct"]) / 100
    downturn_max = float(details["downturn_drop_max_pct"]) / 100
    dur_min = int(details["downturn_duration_min"])
    dur_max = int(details["downturn_duration_max"])

    emergency_probability = float(details["emergency_probability_pct"]) / 100
    emergency_min = float(details["emergency_min"])
    emergency_max = float(details["emergency_max"])

    rent_shock_probability = float(details["rent_shock_probability_pct"]) / 100
    rent_increase = float(details["rent_increase_pct"]) / 100

    # 1. Customer demand: growth trend + random monthly noise
    demand_noise = g_demand.normal(0, demand_volatility, size=(runs, months))
    growth_factor = np.power(1 + monthly_growth, month_no)
    customer_paths = np.maximum(customers * growth_factor[None, :] * (1 + demand_noise), 0)

    # 2. Market downturns (vectorised)
    downturn_flags = g_down.random(runs) < downturn_probability
    d_start = g_down.integers(0, months, runs)
    d_duration = g_down.integers(dur_min, dur_max + 1, runs)
    d_drop = g_down.uniform(downturn_min, downturn_max, runs)
    d_mask = (
        downturn_flags[:, None]
        & (idx >= d_start[:, None])
        & (idx < (d_start + d_duration)[:, None])
    )
    customer_paths = customer_paths * (1 - d_drop[:, None] * d_mask)

    # 3. Competitor activity: a new competitor / campaign arrives in a random month and stays
    comp_probability = float(details.get("competitor_probability_pct") or 0) / 100
    comp_loss = float(details.get("competitor_demand_loss_pct") or 0) / 100
    comp_cut = float(details.get("competitor_price_cut_pct") or 0) / 100
    comp_flags = g_comp.random(runs) < comp_probability
    c_start = g_comp.integers(0, months, runs)
    c_mask = comp_flags[:, None] & (idx >= c_start[:, None])
    customer_paths = customer_paths * (1 - comp_loss * c_mask)

    # 4. Capacity limits: you cannot serve more than the tightest limit
    capacity, _ = effective_capacity(details)
    served = np.minimum(customer_paths, capacity)
    lost = customer_paths - served

    # 5. Revenue and variable costs (price pressure lowers price, not unit cost)
    revenue = served * price * (1 - comp_cut * c_mask)
    variable_cost = served * price * cogs_rate

    # 4. Fixed costs with inflation and rent shocks
    inflation_multiplier = np.power(1 + inflation, month_no)[None, :]
    rent_flags = g_rent.random(runs) < rent_shock_probability
    r_start = g_rent.integers(0, months, runs)
    r_mask = rent_flags[:, None] & (idx >= r_start[:, None])
    fixed_cost = fixed_monthly_cost * inflation_multiplier + (rent * rent_increase) * r_mask * inflation_multiplier

    # 5. Unexpected expenses
    emergency_flags = g_emerg.random((runs, months)) < emergency_probability
    emergency_amounts = g_emerg.uniform(emergency_min, emergency_max, size=(runs, months))
    emergency_cost = emergency_flags * emergency_amounts

    # 6. Profit and cash
    total_cost = variable_cost + fixed_cost + emergency_cost
    profit = revenue - total_cost
    cumulative_profit = np.cumsum(profit, axis=1)
    cash_paths = np.column_stack([np.full(runs, starting_cash), starting_cash + cumulative_profit])

    # 7. Outcomes
    ruin = cash_paths < 0
    failed_mask = ruin.any(axis=1)
    survival_flags = ~failed_mask
    survived = int(survival_flags.sum())
    failed = runs - survived

    first_fail = np.argmax(ruin, axis=1)                 # month index of first cash-out
    fail_months = first_fail[failed_mask]
    fail_counts = np.bincount(fail_months, minlength=months + 1)[1:months + 1]
    cum_failure = (np.cumsum(fail_counts) / runs * 100).tolist()

    final_cash = cash_paths[:, -1]
    p = survived / runs
    z = 1.96
    denominator = 1 + (z ** 2 / runs)
    centre = (p + (z ** 2 / (2 * runs))) / denominator
    margin = z * np.sqrt((p * (1 - p) / runs) + (z ** 2 / (4 * runs ** 2))) / denominator

    counts, edges = np.histogram(final_cash, bins=20)

    sample_n = min(runs, 150)
    sample_idx = g_sample.choice(runs, size=sample_n, replace=False)

    worst = np.percentile(cash_paths, 10, axis=0)
    realistic = np.percentile(cash_paths, 50, axis=0)
    best = np.percentile(cash_paths, 90, axis=0)

    return {
        "model_version": MODEL_VERSION,
        "seed": seed,

        "probability": float(survival_flags.mean() * 100),
        "failure_probability": float(failed_mask.mean() * 100),
        "profitability_probability": float((cumulative_profit[:, -1] > 0).mean() * 100),
        "break_even_probability": float(np.any(cumulative_profit >= 0, axis=1).mean() * 100),
        "payback_probability": float((cumulative_profit[:, -1] >= investment).mean() * 100),

        "confidence_low": float(max(0, (centre - margin) * 100)),
        "confidence_high": float(min(100, (centre + margin) * 100)),

        "survived": survived,
        "failed": failed,

        "median_failure_month": float(np.median(fail_months)) if len(fail_months) else None,
        "cum_failure": cum_failure,

        "median_cash": float(np.median(final_cash)),
        "median_revenue": float(np.median(revenue.sum(axis=1))),
        "median_monthly_profit": float(np.median(profit.mean(axis=1))),
        "median_total_profit": float(np.median(cumulative_profit[:, -1])),

        "worst": worst.tolist(),
        "realistic": realistic.tolist(),
        "best": best.tolist(),

        "monthly_revenue": np.median(revenue, axis=0).tolist(),
        "monthly_profit": np.median(profit, axis=0).tolist(),
        "monthly_cost": np.median(total_cost, axis=0).tolist(),

        "sample_paths": np.round(cash_paths[sample_idx], 0).astype(int).tolist(),
        "sample_failed": failed_mask[sample_idx].tolist(),
        "hist_counts": counts.astype(int).tolist(),
        "hist_edges": edges.tolist(),

        "months": months,
        "runs": runs,
        "starting_cash": starting_cash,

        "downturn_scenarios": int(downturn_flags.sum()),
        "competitor_scenarios": int(comp_flags.sum()),
        "capacity_hit_pct": float((lost > 0).mean() * 100),
        "avg_lost_customers": float(lost.mean()),
        "median_total_cost": float(np.median(total_cost.sum(axis=1))),
        "median_ending_cash": float(np.median(final_cash)),
        "survival_definition": "Cash balance remains at or above zero at every month-end.",
    }


@st.cache_data(show_spinner=False, max_entries=256)
def _run_cached(details_json, seed):
    return simulate_business(json.loads(details_json), seed=seed)


def run_sim(details, seed=DEFAULT_SEED, **overrides):
    """Cached simulation of `details` with optional overridden fields."""
    d = dict(details)
    d.update(overrides)
    return _run_cached(json.dumps(d, sort_keys=True, default=float), seed)


def details_key(details):
    return json.dumps(details, sort_keys=True, default=float)


# -------------------------- BASE-CASE MATHS --------------------------

def base_metrics(d):
    """Deterministic month-1 economics (no randomness, no growth)."""
    capacity, _ = effective_capacity(d)
    served = min(float(d["customers"]), capacity)
    revenue = served * float(d["price"])
    variable = revenue * float(d["cogs_pct"]) / 100
    fixed = float(d["rent"]) + float(d["salary"]) + float(d["expenses"]) + float(d["marketing"])
    contribution = revenue - variable
    profit = contribution - fixed
    unit_contrib = float(d["price"]) * (1 - float(d["cogs_pct"]) / 100)
    be_customers = fixed / unit_contrib if unit_contrib > 0 else float("inf")
    customers = float(d["customers"])
    cushion = (customers - be_customers) / customers * 100 if customers > 0 else -100.0
    burn = max(0.0, -profit)
    runway = float(d["working_capital"]) / burn if burn > 0 else None
    return {
        "revenue": revenue, "variable": variable, "fixed": fixed,
        "contribution": contribution, "profit": profit,
        "margin": contribution / revenue * 100 if revenue else 0.0,
        "be_customers": be_customers, "cushion": cushion,
        "burn": burn, "runway": runway,
        "fixed_share": fixed / revenue * 100 if revenue else 0.0,
    }


# -------------------------- STRESS LAB ENGINE --------------------------

def stress_scenarios(d):
    """Pre-defined crash tests. Each one overrides some assumptions."""
    crash = {
        "downturn_probability_pct": 100,
        "downturn_drop_min_pct": max(float(d["downturn_drop_min_pct"]), 30),
        "downturn_drop_max_pct": max(float(d["downturn_drop_max_pct"]), 50),
        "downturn_duration_min": max(int(d["downturn_duration_min"]), 3),
        "downturn_duration_max": max(int(d["downturn_duration_max"]), 6),
    }
    costs = {
        "cost_inflation_pct": min(100.0, float(d["cost_inflation_pct"]) + 1.5),
        "cogs_pct": min(99.99, float(d["cogs_pct"]) + 8),
        "rent_shock_probability_pct": 100,
        "rent_increase_pct": min(100.0, max(float(d["rent_increase_pct"]), 25)),
    }
    cash = {
        "emergency_probability_pct": min(100.0, max(float(d["emergency_probability_pct"]) * 3, 15)),
        "emergency_min": float(d["emergency_min"]) * 2,
        "emergency_max": float(d["emergency_max"]) * 2,
    }
    slow = {"customers": float(d["customers"]) * 0.8}
    rival = {
        "competitor_probability_pct": 100,
        "competitor_demand_loss_pct": max(float(d.get("competitor_demand_loss_pct") or 0), 20),
        "competitor_price_cut_pct": max(float(d.get("competitor_price_cut_pct") or 0), 8),
    }
    storm = {**crash, **costs, **cash, **rival, "customers": float(d["customers"]) * 0.9}
    return [
        {"name": "Slow start", "icon": "🐢", "desc": "Customers 20% below your estimate for the whole forecast.", "ov": slow},
        {"name": "Demand crash", "icon": "📉", "desc": "A downturn is certain: demand falls at least 30–50% for 3–6 months.", "ov": crash},
        {"name": "Cost surge", "icon": "🔥", "desc": "Variable cost +8 points, inflation +1.5 points a month, rent rise of at least 25% is certain.", "ov": costs},
        {"name": "Cash emergencies", "icon": "🚑", "desc": "Unexpected expenses are 3× as likely (at least 15% a month) and twice as large.", "ov": cash},
        {"name": "Competitor attack", "icon": "🥊", "desc": "A competitor is certain to arrive: at least 20% fewer customers and 8% lower price from then on.", "ov": rival},
        {"name": "Perfect storm", "icon": "🌪️", "desc": "Demand crash + cost surge + cash emergencies + competitor attack + customers 10% lower, all together.", "ov": storm},
    ]


def risk_removals():
    """Counterfactuals: what if a given risk did not exist?"""
    return [
        ("Market downturns", {"downturn_probability_pct": 0}),
        ("Rent increases", {"rent_shock_probability_pct": 0}),
        ("Unexpected expenses", {"emergency_probability_pct": 0}),
        ("Demand volatility", {"demand_volatility_pct": 0}),
        ("Cost inflation", {"cost_inflation_pct": 0}),
        ("Competitor activity", {"competitor_probability_pct": 0}),
        ("Capacity limits", {k: 0 for k in CAPACITY_KEYS}),
    ]


def crash_rating(d, r):
    """
    Crash Safety Rating (1-5 stars), a transparent heuristic:
    score = 40% base survival + 40% survival in the 'Perfect storm' test
            + 20% probability of ending the forecast in profit.
    """
    storm = stress_scenarios(d)[-1]
    storm_run = run_sim(d, r.get("seed") or DEFAULT_SEED, **storm["ov"])
    score = 0.4 * r["probability"] + 0.4 * storm_run["probability"] + 0.2 * r["profitability_probability"]
    if score >= 85:
        stars, label = 5, "Excellent crash resistance"
    elif score >= 70:
        stars, label = 4, "Strong crash resistance"
    elif score >= 55:
        stars, label = 3, "Acceptable"
    elif score >= 40:
        stars, label = 2, "Fragile"
    else:
        stars, label = 1, "High crash risk"
    return {"stars": stars, "label": label, "score": score, "storm_survival": storm_run["probability"]}


def safe_rating(d, r):
    try:
        return crash_rating(d, r)
    except Exception:
        return None


# -------------------------- RESCUE PLAN ENGINE --------------------------

LEVER_DEFS = [
    ("price", "💰 Raise prices", 0.50),
    ("customers", "📣 Win more customers", 0.60),
    ("cogs", "🧾 Cut direct variable cost", 0.40),
    ("rent", "🏠 Cut rent", 0.60),
    ("overhead", "✂️ Trim salaries, marketing & other costs", 0.40),
    ("cash", "🏦 Add working capital", 2.00),
]


def apply_lever(d, key, x, elasticity):
    """Return field overrides for moving one lever by fraction x."""
    if key == "price":
        return {"price": float(d["price"]) * (1 + x),
                "customers": float(d["customers"]) * max(0.0, 1 - elasticity * x)}
    if key == "customers":
        return {"customers": float(d["customers"]) * (1 + x)}
    if key == "cogs":
        return {"cogs_pct": float(d["cogs_pct"]) * (1 - x)}
    if key == "rent":
        return {"rent": float(d["rent"]) * (1 - x)}
    if key == "overhead":
        return {"salary": float(d["salary"]) * (1 - x),
                "expenses": float(d["expenses"]) * (1 - x),
                "marketing": float(d["marketing"]) * (1 - x)}
    if key == "cash":
        return {"working_capital": float(d["working_capital"]) * (1 + x)}
    return {}


def apply_combo(d, k, elasticity):
    """Nudge price, customers, variable cost, rent and overheads together by k."""
    return {
        "price": float(d["price"]) * (1 + k),
        "customers": float(d["customers"]) * (1 + k) * max(0.0, 1 - elasticity * k),
        "cogs_pct": float(d["cogs_pct"]) * (1 - k),
        "rent": float(d["rent"]) * (1 - k),
        "salary": float(d["salary"]) * (1 - k),
        "expenses": float(d["expenses"]) * (1 - k),
        "marketing": float(d["marketing"]) * (1 - k),
    }


def describe_lever(d, key, x):
    if x <= 0:
        return "No change needed"
    if key == "price":
        return f"Raise average price by {x * 100:.1f}% (to {money(float(d['price']) * (1 + x))})"
    if key == "customers":
        return f"Grow monthly customers by {x * 100:.1f}% (to {float(d['customers']) * (1 + x):,.0f})"
    if key == "cogs":
        return f"Lower direct variable cost from {float(d['cogs_pct']):.1f}% to {float(d['cogs_pct']) * (1 - x):.1f}% of revenue"
    if key == "rent":
        return f"Cut monthly rent by {x * 100:.1f}% (to {money(float(d['rent']) * (1 - x))})"
    if key == "overhead":
        return f"Cut salaries, other expenses and marketing by {x * 100:.1f}%"
    if key == "cash":
        return f"Add {money(float(d['working_capital']) * x)} of working capital ({x * 100:.0f}% more)"
    return ""


@st.cache_data(show_spinner=False, max_entries=16)
def rescue_search(details_json, target, elasticity, seed, runs_cap):
    """Scan each lever on a grid and report the smallest change reaching the target."""
    d = json.loads(details_json)
    d["runs"] = min(int(d["runs"]), int(runs_cap))

    def survival(ov):
        merged = dict(d)
        merged.update(ov)
        return simulate_business(merged, seed=seed)["probability"]

    out = {"base": survival({}), "levers": [], "combo": None}
    for key, label, mx in LEVER_DEFS:
        needed, p_needed, p_max = None, None, 0.0
        for x in np.linspace(0, mx, 21):
            p = survival(apply_lever(d, key, float(x), elasticity))
            p_max = max(p_max, p)
            if needed is None and p >= target:
                needed, p_needed = float(x), p
                break
        out["levers"].append({"key": key, "label": label, "max": mx, "needed": needed,
                              "p_needed": p_needed, "p_max": p_max})

    combo_curve, combo_needed, combo_p = [], None, None
    for k in np.linspace(0, 0.30, 21):
        p = survival(apply_combo(d, float(k), elasticity))
        combo_curve.append((float(k) * 100, p))
        if combo_needed is None and p >= target:
            combo_needed, combo_p = float(k), p
    out["combo"] = {"curve": combo_curve, "needed": combo_needed, "p": combo_p}
    return out


# -------------------------- INSIGHTS --------------------------

def build_insights(d, r):
    bm = base_metrics(d)
    items = []

    if bm["profit"] < 0:
        runway = f" That is about {bm['runway']:.1f} months of runway on {money(d['working_capital'])}." if bm["runway"] else ""
        items.append(("🔥", "Losing money from month one", f"At your base inputs you lose about {money(-bm['profit'])} a month before any shocks.{runway}", "risk"))
    else:
        items.append(("✅", "Profitable on paper", f"At your base inputs the business earns about {money(bm['profit'])} a month before shocks, with a {bm['margin']:.0f}% contribution margin.", "good"))

    if bm["be_customers"] != float("inf"):
        if bm["cushion"] >= 0:
            tone = "good" if bm["cushion"] >= 25 else "warn"
            items.append(("🧱", "Demand cushion", f"You need {bm['be_customers']:,.0f} customers a month to break even. Your estimate is {bm['cushion']:.0f}% above that, so demand can fall that far before you lose money.", tone))
        else:
            items.append(("🧱", "Demand gap", f"You need {bm['be_customers']:,.0f} customers a month to break even, which is {abs(bm['cushion']):.0f}% more than you expect to get.", "risk"))
    else:
        items.append(("🧱", "No contribution margin", "Each sale does not cover its own variable cost, so more customers cannot reach break-even. Review price or direct cost.", "risk"))

    cap, cap_name = effective_capacity(d)
    if cap_name:
        over = float(d["customers"]) > cap
        tight = bm["be_customers"] > cap
        items.append(("📦", "Capacity limit",
                      f"{cap_name} limit caps you at {cap:,.0f} customers a month. "
                      + ("This is below break-even, so the limit must be raised. " if tight else "")
                      + (f"Expected demand is already {float(d['customers']) - cap:,.0f} above it." if over
                         else f"Capacity is hit in {r.get('capacity_hit_pct', 0):.0f}% of simulated months."),
                      "risk" if tight else "warn" if over or r.get("capacity_hit_pct", 0) >= 20 else "info"))
    if float(d.get("competitor_probability_pct") or 0) > 0:
        items.append(("🥊", "Competitor activity",
                      f"{float(d['competitor_probability_pct']):.0f}% chance of a competitor move that takes "
                      f"{float(d.get('competitor_demand_loss_pct') or 0):.0f}% of customers and forces a "
                      f"{float(d.get('competitor_price_cut_pct') or 0):.0f}% price cut.", "warn"))

    if bm["fixed_share"] > 0:
        tone = "warn" if bm["fixed_share"] >= 60 else "info"
        items.append(("🏗️", "Fixed-cost weight", f"Rent, salaries, marketing and other fixed costs take {bm['fixed_share']:.0f}% of expected revenue. The higher this is, the more a slow month hurts.", tone))

    if r.get("failed", 0) > 0 and r.get("median_failure_month"):
        items.append(("⏱️", "When failures happen", f"In scenarios that run out of cash, the typical cash-out is around month {r['median_failure_month']:.0f} of {r['months']}.", "warn"))
    elif r.get("failed", 0) == 0:
        items.append(("🛡️", "No cash-outs in this run", f"None of the {r['runs']:,} simulated futures ran out of cash. Try the Stress Lab to see where it breaks.", "good"))

    inv = float(d["investment"])
    if inv > 0:
        items.append(("💸", "Investment payback", f"{r['payback_probability']:.0f}% of simulated futures earn back your {money(inv)} investment within {r['months']} months.", "good" if r["payback_probability"] >= 50 else "warn"))

    if bm["profit"] < 0 and float(d["monthly_growth_pct"]) > 0:
        items.append(("📈", "Plan leans on growth", f"The base month loses money, so your {float(d['monthly_growth_pct']):.1f}% monthly growth assumption has to deliver for the business to turn profitable.", "warn"))
    return items


def insights_html(items):
    cards = "".join(
        f'<div class="insight {tone}"><div class="t">{icon} {escape(title)}</div><div class="b">{escape(body)}</div></div>'
        for icon, title, body, tone in items
    )
    return f'<div class="insight-grid">{cards}</div>'


# -------------------------- VERDICT --------------------------

def verdict_data(d, r, rating):
    """Go / No-Go decision with plain-language reasons."""
    bm = base_metrics(d)
    score = rating["score"] if rating else r["probability"]
    if score >= 70:
        head, color, tone = "GO ✅", MINT, "good"
        advice = "The plan is resilient. Keep a contingency buffer and track the weak spots in the Action Plan."
    elif score >= 45:
        head, color, tone = "GO WITH CAUTION ⚠️", AMBER, "warn"
        advice = "Viable but fragile under stress. Check the Funding Planner and Rescue Plan before committing money."
    else:
        head, color, tone = "NOT YET 🛑", RED, "risk"
        advice = "As entered, the plan is likely to run out of cash. Use the Rescue Plan to find the smallest fixes."

    reasons = [f'{r["probability"]:.0f}% of simulated futures never run out of cash']
    if rating:
        reasons.append(f'{rating["storm_survival"]:.0f}% still survive the "Perfect storm"')
    if bm["runway"]:
        reasons.append(f'base runway is {bm["runway"]:.1f} months')
    elif bm["profit"] >= 0:
        reasons.append("profitable at base inputs")
    if bm["be_customers"] != float("inf"):
        if bm["cushion"] >= 0:
            reasons.append(f'demand can fall {bm["cushion"]:.0f}% before you lose money')
        else:
            reasons.append(f'you need {abs(bm["cushion"]):.0f}% more customers than expected to break even')
    return {"head": head, "color": color, "tone": tone, "advice": advice,
            "reasons": reasons, "score": score}


def verdict_card(d, r, rating):
    v = verdict_data(d, r, rating)
    H(f'<div class="callout" style="border-color:{v["color"]}"><div class="t">Verdict: {v["head"]}</div>'
      f'<div class="b">{escape(" · ".join(v["reasons"]))}.<br>{escape(v["advice"])}</div></div>')


# -------------------------- CHART BUILDERS --------------------------

def fan_chart(r, height=340):
    n = len(r["realistic"])
    df = pd.DataFrame({"Month": range(n), "Low": r["worst"], "Median": r["realistic"], "High": r["best"]})
    band = alt.Chart(df).mark_area(opacity=0.28, color=VIOLET).encode(
        x=alt.X("Month:Q", title="Month"),
        y=alt.Y("Low:Q", title="Cash (₹)", axis=alt.Axis(format="~s")),
        y2="High:Q",
    )
    line = alt.Chart(df).mark_line(color=MINT, strokeWidth=3).encode(x="Month:Q", y="Median:Q")
    zero = alt.Chart(pd.DataFrame({"y": [0]})).mark_rule(color=RED, strokeDash=[6, 4]).encode(y="y:Q")
    show_chart(style_chart(band + line + zero, height))
    st.caption("Violet band: 10th–90th percentile of simulated cash. Green line: median. Red dashed line: zero cash.")


def spaghetti_chart(r, height=340):
    paths = np.array(r["sample_paths"])
    failed = np.array(r["sample_failed"])
    n_paths, n_pts = paths.shape
    df = pd.DataFrame({
        "Month": np.tile(np.arange(n_pts), n_paths),
        "Path": np.repeat(np.arange(n_paths), n_pts),
        "Cash": paths.ravel(),
        "Outcome": np.repeat(np.where(failed, "Ran out of cash", "Survived"), n_pts),
    })
    lines = alt.Chart(df).mark_line(opacity=0.4, strokeWidth=1.2).encode(
        x=alt.X("Month:Q"),
        y=alt.Y("Cash:Q", title="Cash (₹)", axis=alt.Axis(format="~s")),
        detail="Path:N",
        color=alt.Color("Outcome:N", scale=alt.Scale(domain=["Survived", "Ran out of cash"], range=[MINT, RED])),
    )
    zero = alt.Chart(pd.DataFrame({"y": [0]})).mark_rule(color="#FFFFFF", strokeDash=[4, 4], opacity=0.6).encode(y="y:Q")
    show_chart(style_chart(lines + zero, height))
    st.caption(f"{n_paths} randomly sampled futures out of {r['runs']:,}. Each line is one possible future.")


def histogram_chart(r, height=280):
    edges = r["hist_edges"]
    df = pd.DataFrame({"Start": edges[:-1], "End": edges[1:], "Paths": r["hist_counts"]})
    chart = alt.Chart(df).mark_bar().encode(
        x=alt.X("Start:Q", bin="binned", title="Ending cash (₹)", axis=alt.Axis(format="~s")),
        x2="End:Q",
        y=alt.Y("Paths:Q", title="Simulated futures"),
        color=alt.condition("datum.End <= 0", alt.value(RED), alt.value(VIOLET)),
    )
    show_chart(style_chart(chart, height))


def danger_curve(r, height=260):
    df = pd.DataFrame({"Month": range(1, len(r["cum_failure"]) + 1), "Failure": r["cum_failure"]})
    chart = alt.Chart(df).mark_area(color=RED, opacity=0.35, line={"color": RED}).encode(
        x=alt.X("Month:Q"),
        y=alt.Y("Failure:Q", title="Futures out of cash (%)", scale=alt.Scale(domain=[0, 100])),
    )
    show_chart(style_chart(chart, height))


def hbar(df, y, x, color_cond, domain=None, height=260, title=None):
    scale = alt.Scale(domain=domain) if domain else alt.Undefined
    chart = alt.Chart(df).mark_bar(cornerRadiusEnd=4).encode(
        y=alt.Y(f"{y}:N", sort=None, title=None),
        x=alt.X(f"{x}:Q", scale=scale, title=title),
        color=color_cond,
        tooltip=[y, x],
    )
    show_chart(style_chart(chart, height))


# -------------------------- SHARED HEADER --------------------------

def page_header(title, subtitle=None):
    H(f'<div class="page-top"><span class="dot"></span><span class="brand">CRASHTEST AI</span></div>'
      f'<h1 class="page-title">{escape(title)}</h1>'
      f'<p class="page-sub">{escape(subtitle or "")}</p>')
    st.divider()


def need_results(r):
    if r:
        return True
    st.warning("Run the business simulation first to unlock this page.")
    if st.button("Go to Business Setup"):
        navigate("Setup")
    return False


# -------------------------- QUICK SETUP PRESETS --------------------------

MONTH_OPTIONS = [3, 6, 12, 18, 24, 36, 60]
RUN_OPTIONS = [100, 500, 1000, 2000, 5000, 10000]

# Risk assumptions used by Quick Setup. Category benchmarks only tweak the base.
RISK_BASE = dict(
    demand_volatility_pct=12, monthly_growth_pct=1.5, cost_inflation_pct=0.5,
    downturn_probability_pct=25, downturn_drop_min_pct=15, downturn_drop_max_pct=35,
    downturn_duration_min=2, downturn_duration_max=4,
    competitor_probability_pct=30, competitor_demand_loss_pct=12, competitor_price_cut_pct=5,
    emergency_probability_pct=8, rent_shock_probability_pct=15, rent_increase_pct=10,
)

RISK_TWEAKS = {
    "Cafe": dict(demand_volatility_pct=12, monthly_growth_pct=1.5),
    "Restaurant": dict(demand_volatility_pct=14, downturn_probability_pct=28),
    "Retail": dict(demand_volatility_pct=15, monthly_growth_pct=1.0, rent_shock_probability_pct=20),
    "Technology": dict(demand_volatility_pct=18, monthly_growth_pct=3.0, rent_shock_probability_pct=5),
    "Service": dict(demand_volatility_pct=10, monthly_growth_pct=1.2),
    "Other": dict(),
}

# How a single "total fixed cost" number is split in Quick Setup.
FIXED_SPLIT = {"rent": 0.35, "salary": 0.40, "expenses": 0.15, "marketing": 0.10}

DEMO_DETAILS = {
    "name": "Brew & Co (demo)", "type": "Cafe", "location": "Chennai, Tamil Nadu",
    "investment": 800000, "working_capital": 300000, "months": 12, "runs": 1000,
    "price": 220, "customers": 1300, "cogs_pct": 38,
    "rent": 45000, "salary": 80000, "expenses": 18000, "marketing": 12000,
    "emergency_min": 7500, "emergency_max": 60000,
    "max_customers": 2000, "staff_count": 5, "customers_per_staff": 360, "stock_limit": 1900,
}


def demo_details():
    d = default_details()
    d.update(RISK_BASE)
    d.update(RISK_TWEAKS["Cafe"])
    d.update(DEMO_DETAILS)
    return d


def start_demo():
    """Log in as a guest with a ready sample business: no signup, no typing."""
    d = demo_details()
    st.session_state.logged_in = True
    st.session_state.user_id = None            # guest: nothing is saved
    st.session_state.email = "guest (demo mode)"
    st.session_state.details = d
    st.session_state.results = simulate_business(d)
    st.session_state.onboarding_step = 0
    st.session_state.saved_scenarios = []
    st.session_state.page_to_set = "Overview"


def build_quick_details(name, category, location, investment, working_capital,
                        price, customers, cogs_pct, fixed_total, months):
    """Turn 9 simple answers into the full assumption set the engine needs."""
    d = default_details()
    d.update(RISK_BASE)
    d.update(RISK_TWEAKS.get(category, {}))
    d.update({
        "name": name, "type": category, "location": location or "India",
        "investment": float(investment), "working_capital": float(working_capital),
        "price": float(price), "customers": float(customers), "cogs_pct": float(cogs_pct),
        "months": int(months), "runs": 1000,
        "rent": round(fixed_total * FIXED_SPLIT["rent"]),
        "salary": round(fixed_total * FIXED_SPLIT["salary"]),
        "expenses": round(fixed_total * FIXED_SPLIT["expenses"]),
        "marketing": round(fixed_total * FIXED_SPLIT["marketing"]),
        "emergency_min": round(fixed_total * 0.05),
        "emergency_max": round(fixed_total * 0.40),
        # Starting capacity limits: room above expected demand
        "max_customers": round(float(customers) * 1.5),
        "staff_count": max(1, round(fixed_total * FIXED_SPLIT["salary"] / 18000)),
        "stock_limit": round(float(customers) * 1.4),
    })
    d["customers_per_staff"] = int(np.ceil(float(customers) * 1.35 / d["staff_count"]))
    return d


def _qv(d, key):
    v = d.get(key)
    return None if v is None else float(v)


def quick_setup_page():
    d = st.session_state.details
    page_header("Quick Assessment",
                "One page, 9 inputs. Risk, competitor and capacity assumptions are auto-filled with starting estimates "
                "(switch to Advanced mode to edit every one).")
    with st.form("quick_form", enter_to_submit=False):
        a, b = st.columns(2)
        with a:
            name = st.text_input("Business name", value=d.get("name") or "", placeholder="Your business name")
            idx = BUSINESS_CATEGORIES.index(d["type"]) if d.get("type") in BUSINESS_CATEGORIES else 0
            category = st.selectbox("Category", BUSINESS_CATEGORIES, index=idx)
            location = st.text_input("Location (optional)", value=d.get("location") or "", placeholder="City, state")
            investment = st.number_input("Total startup investment (₹)", min_value=0.0,
                                         value=_qv(d, "investment"), step=10000.0, placeholder="e.g. 500000")
            working_capital = st.number_input("Cash available for operations (₹)", min_value=0.0,
                                              value=_qv(d, "working_capital"), step=10000.0, placeholder="e.g. 200000")
        with b:
            price = st.number_input("Average selling price (₹)", min_value=0.0,
                                    value=_qv(d, "price"), step=10.0, placeholder="e.g. 250")
            customers = st.number_input("Customers / sales per month", min_value=0.0,
                                        value=_qv(d, "customers"), step=50.0, placeholder="e.g. 1200")
            cogs_pct = st.number_input("Direct variable cost (% of revenue)", min_value=0.0, max_value=99.99,
                                       value=_qv(d, "cogs_pct"), step=1.0, placeholder="e.g. 35")
            fixed_now = None
            if all(d.get(k) is not None for k in ("rent", "salary", "expenses", "marketing")):
                fixed_now = float(sum(float(d[k]) for k in ("rent", "salary", "expenses", "marketing")))
            fixed_total = st.number_input("Total fixed costs per month (₹)", min_value=0.0,
                                          value=fixed_now, step=1000.0,
                                          placeholder="rent + salaries + marketing + other",
                                          help="We split this into rent, salaries, other and marketing for you.")
            months = st.selectbox("Forecast period", MONTH_OPTIONS,
                                  index=MONTH_OPTIONS.index(d["months"]) if d.get("months") in MONTH_OPTIONS else 2,
                                  format_func=lambda m: f"{m} months")
        with st.expander("Competitor activity and capacity limits (optional)"):
            st.caption("Leave a box empty to use the automatic estimate. Enter 0 for none / no limit.")
            x, y = st.columns(2)
            extra = {}
            for i, q in enumerate([q for q in SETUP_QUESTIONS if q["key"] in COMPETITOR_KEYS + CAPACITY_KEYS]):
                extra[q["key"]] = (x if i % 2 == 0 else y).number_input(
                    q["label"], min_value=0.0, max_value=None if q["hi"] is None else float(q["hi"]),
                    value=None, placeholder="auto", key="quick_" + q["key"])
        run = st.form_submit_button("⚡ Run crash test", type="primary", width="stretch")

    if st.button("🚀 Or load the sample cafe (instant demo data)"):
        demo = demo_details()
        st.session_state.details = demo
        st.session_state.results = simulate_business(demo)
        save_workspace()
        navigate("Overview")

    if not run:
        return
    checks = [("business name", name.strip()), ("investment", investment),
              ("cash available", working_capital), ("price", price),
              ("customers", customers), ("variable cost %", cogs_pct),
              ("fixed costs", fixed_total)]
    missing = [label for label, v in checks if v is None or v == ""]
    if missing:
        st.error("Please fill: " + ", ".join(missing))
        return
    new = build_quick_details(name.strip(), category, location.strip(), investment, working_capital,
                              price, customers, cogs_pct, fixed_total, months)
    new.update({k: v for k, v in extra.items() if v is not None})
    ok, msg = validate_business_details(new)
    if not ok:
        st.error(msg)
        return
    with st.spinner("Running 1,000 simulated futures..."):
        results = simulate_business(new)
    st.session_state.details = new
    st.session_state.results = results
    st.session_state.pop("rescue_out", None)
    st.session_state.pop("what_if_result", None)
    save_workspace()
    navigate("Overview")


# -------------------------- ONBOARDING (ADVANCED) --------------------------

S_PROFILE = "Business profile"
S_REVENUE = "Revenue and operating costs"
S_DEMAND = "Demand and cost behaviour"
S_DOWN = "Market downturn risk"
S_EMERG = "Unexpected expense risk"
S_COMP = "Competitor activity"
S_CAP = "Capacity limits"


def _text_q(key, section, label, hint, help_text=None):
    return {"key": key, "section": section, "label": label, "kind": "text", "hint": hint, "help": help_text}


def _choice_q(key, section, label, options, fmt=str, help_text=None):
    return {"key": key, "section": section, "label": label, "kind": "choice",
            "options": options, "fmt": fmt, "help": help_text}


def _num_q(key, section, label, lo, hi, hint, whole=False, help_text=None):
    return {"key": key, "section": section, "label": label, "kind": "number",
            "lo": lo, "hi": hi, "hint": hint, "whole": whole, "help": help_text}


# Questions are grouped into one page per section, in this order.
SETUP_QUESTIONS = [
    _text_q("name", S_PROFILE, "What is your startup / business name?", "Your business name"),
    _choice_q("type", S_PROFILE, "Select your business category", BUSINESS_CATEGORIES),
    _text_q("location", S_PROFILE, "Where is the business located?", "City, state"),
    _num_q("investment", S_PROFILE, "Total startup investment (₹)", 0, None, "e.g. 500000"),
    _num_q("working_capital", S_PROFILE, "Cash available for operations (₹)", 0, None, "e.g. 200000",
           help_text="Money you can use to run the business. Must be greater than zero."),
    _choice_q("months", S_PROFILE, "Select the forecast period", MONTH_OPTIONS, fmt=lambda m: f"{m} months"),

    _num_q("price", S_REVENUE, "Average selling price per customer / sale (₹)", 0, None, "e.g. 250"),
    _num_q("customers", S_REVENUE, "Expected customers / sales per month", 0, None, "e.g. 1200"),
    _num_q("cogs_pct", S_REVENUE, "Direct variable cost (% of revenue)", 0, 99.99, "e.g. 35",
           help_text="Cost that rises with each sale (ingredients, materials, packaging). 0 to 99.99."),
    _num_q("rent", S_REVENUE, "Monthly rent (₹)", 0, None, "e.g. 30000"),
    _num_q("salary", S_REVENUE, "Monthly employee salaries (₹)", 0, None, "e.g. 60000"),
    _num_q("expenses", S_REVENUE, "Other monthly operating expenses (₹)", 0, None, "e.g. 15000"),
    _num_q("marketing", S_REVENUE, "Monthly marketing spend (₹)", 0, None, "e.g. 10000"),

    _num_q("demand_volatility_pct", S_DEMAND, "Monthly demand variation / volatility (%)", 0, 300, "e.g. based on your sales variation",
           help_text="How much monthly customer numbers typically swing up or down."),
    _num_q("monthly_growth_pct", S_DEMAND, "Expected monthly customer growth (%)", -99, None, "Can be negative"),
    _num_q("cost_inflation_pct", S_DEMAND, "Expected monthly operating-cost inflation (%)", 0, 100, "e.g. 0.5"),
    _choice_q("runs", S_DEMAND, "Number of simulation runs", RUN_OPTIONS, fmt=lambda r: f"{r:,}",
              help_text="Runs control calculation volume, not your business assumptions. 1,000 is a good start."),

    _num_q("downturn_probability_pct", S_DOWN, "Chance of a market downturn during the forecast (%)", 0, 100, "0 to 100"),
    _num_q("downturn_drop_min_pct", S_DOWN, "Minimum customer-demand drop during a downturn (%)", 0, 100, "0 to 100"),
    _num_q("downturn_drop_max_pct", S_DOWN, "Maximum customer-demand drop during a downturn (%)", 0, 100, "0 to 100"),
    _num_q("downturn_duration_min", S_DOWN, "Minimum downturn duration (months)", 1, None, "whole number", whole=True),
    _num_q("downturn_duration_max", S_DOWN, "Maximum downturn duration (months)", 1, None, "whole number", whole=True),
    _num_q("rent_shock_probability_pct", S_DOWN, "Chance of a rent increase during the forecast (%)", 0, 100, "0 to 100"),
    _num_q("rent_increase_pct", S_DOWN, "Rent increase if it happens (%)", 0, 100, "0 to 100"),

    _num_q("emergency_probability_pct", S_EMERG, "Chance of an unexpected expense in any month (%)", 0, 100, "0 to 100"),
    _num_q("emergency_min", S_EMERG, "Minimum unexpected expense (₹)", 0, None, "e.g. 2000"),
    _num_q("emergency_max", S_EMERG, "Maximum unexpected expense (₹)", 0, None, "e.g. 20000"),

    _num_q("competitor_probability_pct", S_COMP, "Chance a competitor move happens during the forecast (%)", 0, 100, "e.g. 30",
           help_text="A new rival nearby, a discount campaign and so on. 0 = none."),
    _num_q("competitor_demand_loss_pct", S_COMP, "Customers lost to the competitor (%)", 0, 100, "e.g. 12"),
    _num_q("competitor_price_cut_pct", S_COMP, "Price cut needed to compete (%)", 0, 100, "e.g. 5"),

    _num_q("max_customers", S_CAP, "Maximum customers / sales per month", 0, None, "0 = no limit",
           help_text="Seats, space or machine limit."),
    _num_q("staff_count", S_CAP, "Number of staff", 0, None, "0 = no limit", whole=True),
    _num_q("customers_per_staff", S_CAP, "Customers one staff member can serve per month", 0, None, "0 = no limit"),
    _num_q("stock_limit", S_CAP, "Stock limit: sales your stock / supply can support per month", 0, None, "0 = no limit"),
]


def _fmt_number(value):
    """Show a saved number as plain text (50000, not 50000.0)."""
    if value is None:
        return ""
    try:
        f = float(value)
    except (TypeError, ValueError):
        return ""
    return str(int(f)) if f == int(f) else str(f)


def _parse_number(raw):
    """Text -> float. Returns None for empty text; raises ValueError if invalid."""
    if raw is None:
        return None
    cleaned = str(raw).strip().replace(",", "").replace("₹", "").replace("%", "").replace(" ", "")
    if cleaned == "":
        return None
    number = float(cleaned)
    if not np.isfinite(number):
        raise ValueError("not finite")
    return number


def _check_answer(q, widget_value, details):
    """Validate one answer. Returns (value, error_message_or_None)."""
    kind, key = q["kind"], q["key"]

    if kind == "text":
        value = (widget_value or "").strip()
        if not value:
            return None, "Please type your answer."
        return value, None

    if kind == "choice":
        if widget_value is None:
            return None, "Please select one option."
        return widget_value, None

    try:
        number = _parse_number(widget_value)
    except ValueError:
        return None, f"'{widget_value}' is not a valid number."
    if number is None:
        return None, "Please type a number."
    if q["whole"] and number != int(number):
        return None, "Please enter a whole number."
    if q["lo"] is not None and number < q["lo"]:
        return None, f"The value must be at least {q['lo']:g}."
    if q["hi"] is not None and number > q["hi"]:
        return None, f"The value must be at most {q['hi']:g}."
    value = int(number) if q["whole"] else number

    if key == "working_capital" and value <= 0:
        return None, "Cash available for operations must be greater than zero."
    if key == "price" and value <= 0:
        return None, "Average selling price must be greater than zero."
    earlier = details.get("downturn_drop_min_pct")
    if key == "downturn_drop_max_pct" and earlier is not None and value < earlier:
        return None, f"Maximum drop cannot be below the minimum you entered ({_fmt_number(earlier)}%)."
    earlier = details.get("downturn_duration_min")
    if key == "downturn_duration_max" and earlier is not None and value < earlier:
        return None, f"Maximum duration cannot be below the minimum you entered ({_fmt_number(earlier)} months)."
    earlier = details.get("emergency_min")
    if key == "emergency_max" and earlier is not None and value < earlier:
        return None, f"Maximum expense cannot be below the minimum you entered (₹{_fmt_number(earlier)})."
    return value, None


STEP_SIZES = {
    "investment": 10000, "working_capital": 10000, "price": 10, "customers": 50,
    "rent": 1000, "salary": 1000, "expenses": 1000, "marketing": 1000,
    "emergency_min": 500, "emergency_max": 500, "max_customers": 50, "stock_limit": 50, "cost_inflation_pct": 0.1,
}


def _render_question(q, details):
    saved = details.get(q["key"])
    if q["kind"] == "choice":
        options = q["options"]
        index = options.index(saved) if saved in options else None
        return st.radio(q["label"], options, index=index, format_func=q["fmt"],
                        horizontal=True, help=q.get("help"))
    if q["kind"] == "text":
        return st.text_input(q["label"], value=saved or "", placeholder=q["hint"],
                             help=q.get("help"))

    cast = int if q["whole"] else float
    return st.number_input(
        q["label"],
        min_value=None if q["lo"] is None else cast(q["lo"]),
        max_value=None if q["hi"] is None else cast(q["hi"]),
        value=None if saved is None else cast(saved),
        step=cast(STEP_SIZES.get(q["key"], 1)),
        format="%d" if q["whole"] else "%.2f",
        placeholder=q["hint"],
        help=q.get("help"),
    )


def onboarding_page():
    details = st.session_state.details

    # Setup mode switch: Quick (9 inputs) is the default, Advanced has every assumption.
    mode = st.radio("Setup mode", ["⚡ Quick (1 page)", "🔧 Advanced (all assumptions)"],
                    horizontal=True, key="setup_mode")
    if mode.startswith("⚡"):
        quick_setup_page()
        return

    sections = list(dict.fromkeys(q["section"] for q in SETUP_QUESTIONS))
    total = len(sections)
    step = max(0, min(st.session_state.get("onboarding_step", 0), total - 1))
    section_name = sections[step]
    questions = [q for q in SETUP_QUESTIONS if q["section"] == section_name]
    last = step == total - 1

    page_header("Startup Assessment", "Fill in your own numbers, then press Next. Nothing is pre-filled.")
    st.progress((step + 1) / total)
    st.caption(f"Page {step + 1} of {total}")

    answers = {}
    with st.form(f"setup_page_{step}", enter_to_submit=False):
        st.subheader(section_name)
        for q in questions:
            answers[q["key"]] = _render_question(q, details)

        st.divider()
        back_col, next_col = st.columns(2)
        go_back = False
        if step > 0:
            go_back = back_col.form_submit_button("← Back", width="stretch")
        go_next = next_col.form_submit_button(
            "Save details and run assessment" if last else "Next →",
            type="primary", width="stretch")

    if not (go_back or go_next):
        return

    merged = dict(details)
    errors = []
    for q in questions:
        value, error = _check_answer(q, answers[q["key"]], merged)
        if error:
            errors.append(f"**{q['label']}**: {error}")
        else:
            merged[q["key"]] = value

    if go_back:
        st.session_state.details = merged
        save_workspace()
        st.session_state.onboarding_step = step - 1
        st.rerun()

    if errors:
        st.error("Please correct these fields:\n\n- " + "\n- ".join(errors))
        return

    st.session_state.details = merged
    save_workspace()

    if not last:
        st.session_state.onboarding_step = step + 1
        st.rerun()

    valid, message = validate_business_details(merged)
    if not valid:
        st.error(message)
        return

    try:
        with st.spinner("Running scenarios from your entered inputs..."):
            results = simulate_business(merged)
    except ValueError as exc:
        st.error(str(exc))
        return

    st.session_state.results = results
    st.session_state.onboarding_step = 0
    st.session_state.pop("rescue_out", None)
    st.session_state.pop("what_if_result", None)
    save_workspace()
    navigate("Overview")


# -------------------------- OVERVIEW --------------------------

def overview_page():
    d = st.session_state.details
    r = st.session_state.results
    page_header("Overview", f'{d["name"]} · {d["type"]} · {d["months"]}-month outlook')
    if not r:
        H("""
        <div class="hero"><div class="hero-row"><div>
          <div class="page-kicker">Business command center</div>
          <h2>Welcome to your business workspace 👋</h2>
          <p>Complete your business profile and run a simulation to see your forecast, cash flow, crash rating and risk signals.</p>
        </div></div></div>
        """)
        if st.button("Start business setup", type="primary"):
            navigate("Setup")
        return

    rating = safe_rating(d, r)
    rating_html = ""
    if rating:
        rating_html = (
            '<div class="rating-card"><div class="rating-label">CRASH SAFETY RATING</div>'
            f'<div class="stars">{stars_html(rating["stars"])}</div>'
            f'<div class="rating-sub">{escape(rating["label"])} · score {rating["score"]:.0f}/100</div></div>'
        )
    H(f"""
    <div class="hero"><div class="hero-row"><div>
      <div class="page-kicker">Business command center · {escape(str(d["type"]))}</div>
      <h2>Good to see you, {escape(d["name"])} 👋</h2>
      <p>Your outlook for the next {d["months"]} months across {r["runs"]:,} simulated futures. Explore cash flow, risk and the weak spots below.</p>
    </div>{rating_html}</div></div>
    """)
    if rating:
        with st.expander("How is the Crash Safety Rating calculated?"):
            st.write(
                "Score = 40% survival share in your base scenario + 40% survival share in the **Perfect storm** "
                "stress test (see Stress Lab) + 20% chance of ending the forecast in profit. "
                "Stars: 85+ = 5, 70+ = 4, 55+ = 3, 40+ = 2, below 40 = 1. "
                f"Your storm-test survival share is {rating['storm_survival']:.1f}%. "
                "This is a transparent rule of thumb built from your own inputs, not a prediction or a guarantee."
            )

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("🎯 Survival share", f'{r["probability"]:.1f}%',
              help="Percentage of simulated futures that stayed at or above zero cash. Not a real-world success probability.")
    c2.metric("💰 Forecast revenue", money_short(r["median_revenue"]), help=f'Median total revenue: {money(r["median_revenue"])}')
    c3.metric("📈 Avg monthly profit", money_short(r["median_monthly_profit"]), help=f'Median: {money(r["median_monthly_profit"])}')
    c4.metric("🏦 Projected end cash", money_short(r["median_cash"]), help=f'Median ending cash: {money(r["median_cash"])}')
    st.caption(
        f'95% sampling interval for the survival share: {r["confidence_low"]:.1f}%–{r["confidence_high"]:.1f}%. '
        'This measures simulation sampling uncertainty, not real-world forecast accuracy.'
    )

    if rating:
        verdict_card(d, r, rating)

    section("🤖 Advisor Chatbot")
    chat_panel(d, r, "dash")

    left, right = st.columns([1.8, 1])
    with left:
        section("Cash flow outlook", "Where your cash balance could go")
        fan_chart(r)
    with right:
        section("Survival ring", "Share of futures that never ran out of cash")
        H(ring_html(r["probability"], "survival share"))
        s1, s2 = st.columns(2)
        s1.metric("Survived", f'{r["survived"]:,}')
        s2.metric("Ran out", f'{r["failed"]:,}')

    section("What the model is telling you", "Plain-language findings from your numbers")
    H(insights_html(build_insights(d, r)))

    section("Monthly performance snapshot", "Median across all simulated futures")
    months = int(d["months"])
    monthly = pd.DataFrame({
        "Revenue": r["monthly_revenue"],
        "Profit": r["monthly_profit"],
        "Operating cost": r["monthly_cost"],
    }, index=range(1, months + 1))
    monthly.index.name = "Month"
    st.area_chart(monthly[["Revenue", "Operating cost"]], color=[MINT, RED], width="stretch")
    with st.expander("Show monthly table"):
        st.dataframe(monthly.style.format("₹{:,.0f}"), width="stretch")

    section("Explore deeper", "Jump straight to the tools judges and investors ask about")
    j1, j2, j3, j4 = st.columns(4)
    if j1.button("💥 Stress Lab", width="stretch"):
        navigate("Stress Lab")
    if j2.button("💰 Funding Planner", width="stretch"):
        navigate("Funding")
    if j3.button("🎤 Pitch mode", width="stretch"):
        navigate("Pitch")
    if j4.button("✅ Action Plan", width="stretch"):
        navigate("Action Plan")


# -------------------------- BUSINESS ANALYSIS --------------------------

def business_analysis_page():
    d, r = st.session_state.details, st.session_state.results
    page_header("Analysis", "Review revenue, costs and profit at your base inputs.")
    bm = base_metrics(d)
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Expected monthly revenue", money_short(bm["revenue"]), help=money(bm["revenue"]))
    c2.metric("Estimated monthly costs", money_short(bm["variable"] + bm["fixed"]), help=money(bm["variable"] + bm["fixed"]))
    c3.metric("Estimated monthly profit", money_short(bm["profit"]), help=money(bm["profit"]))
    c4.metric("Contribution margin", f'{bm["margin"]:.1f}%')

    section("Capacity limits", "The tightest limit decides how many customers you can serve")
    limits = capacity_limits(d)
    if limits:
        cap, cap_name = effective_capacity(d)
        st.dataframe(pd.DataFrame({
            "Limit": list(limits), "Customers per month": [round(v) for v in limits.values()],
            "Demand used": [f'{float(d["customers"]) / v * 100:.0f}%' for v in limits.values()],
        }), width="stretch", hide_index=True)
        st.write(f"Tightest limit: **{cap_name}** at **{cap:,.0f}** customers a month.")
    else:
        st.info("No capacity limits are set. Add them in Setup.")

    section("Business profile")
    a, b = st.columns(2)
    with a:
        H(f"""<div class="panel"><b>Business information</b><br>
        Business name: <b>{escape(d["name"])}</b><br>Category: <b>{escape(str(d["type"]))}</b><br>
        Location: <b>{escape(str(d["location"]))}</b><br>
        Initial investment: <b>{money(d["investment"])}</b><br>Forecast duration: <b>{d["months"]} months</b></div>""")
    with b:
        H(f"""<div class="panel"><b>Your cost inputs</b><br>
        Direct variable cost: <b>{float(d["cogs_pct"]):.1f}% of revenue</b><br>
        Fixed monthly costs: <b>{money(bm["fixed"])}</b><br>
        Variable monthly costs: <b>{money(bm["variable"])}</b><br>
        Cash available: <b>{money(d["working_capital"])}</b></div>""")

    section("Where each month's revenue goes")
    comp = pd.DataFrame({
        "Part": ["Variable costs", "Rent", "Salaries", "Other expenses", "Marketing", "Profit / (loss)"],
        "Amount": [bm["variable"], float(d["rent"]), float(d["salary"]), float(d["expenses"]), float(d["marketing"]), bm["profit"]],
    })
    chart = alt.Chart(comp).mark_bar(cornerRadiusEnd=4).encode(
        y=alt.Y("Part:N", sort=None, title=None),
        x=alt.X("Amount:Q", axis=alt.Axis(format="~s"), title="₹ per month"),
        color=alt.condition("datum.Amount < 0", alt.value(RED), alt.value(VIOLET)),
        tooltip=["Part", "Amount"],
    )
    show_chart(style_chart(chart, 280))

    if r:
        section("Simulated performance")
        st.write(f'Median total revenue across simulated paths: **{money(r["median_revenue"])}**')
        st.write(f'Median monthly profit across simulated paths: **{money(r["median_monthly_profit"])}**')
    else:
        st.info("Run a simulation to see forecast-based analysis.")


# -------------------------- SIMULATION --------------------------

def simulation_page():
    d, r = st.session_state.details, st.session_state.results
    page_header("Simulation", "Re-run the model and inspect individual futures.")
    section("Simulation configuration", "Change the number of runs or the random seed, then run again.")
    c1, c2 = st.columns(2)
    with c1:
        runs = st.select_slider("Number of simulation runs", RUN_OPTIONS, value=int(d["runs"]), key="sim_runs")
    with c2:
        seed = st.number_input("Random seed", min_value=1, max_value=999999, value=int((r or {}).get("seed") or DEFAULT_SEED), step=1,
                               help="Same seed + same inputs = same results. Change it to see how sensitive the answer is to luck.")
    if st.button("▶ Run simulation again", type="primary"):
        d = dict(d)
        d["runs"] = int(runs)
        try:
            with st.spinner("Simulating business paths..."):
                new_results = simulate_business(d, seed=int(seed))
        except ValueError as exc:
            st.error(str(exc))
        else:
            st.session_state.details = d
            st.session_state.results = new_results
            st.session_state.pop("rescue_out", None)
            save_workspace()
            st.success("Simulation completed.")
            st.rerun()
    if not r:
        st.info("No simulation results yet. Complete Business Setup first.")
        if st.button("Go to Business Setup"):
            navigate("Setup")
        return
    st.divider()
    c1, c2, c3 = st.columns(3)
    c1.metric("Worst-case ending cash", money_short(r["worst"][-1]), help="10th percentile")
    c2.metric("Realistic ending cash", money_short(r["realistic"][-1]), help="Median")
    c3.metric("Best-case ending cash", money_short(r["best"][-1]), help="90th percentile")

    t1, t2, t3 = st.tabs(["Cash fan", "Crash-test paths", "Outcome distribution"])
    with t1:
        fan_chart(r)
    with t2:
        spaghetti_chart(r)
    with t3:
        histogram_chart(r)
        st.caption(f'{r["runs"]:,} simulated paths · {r["survived"]:,} stayed above zero cash · {r["failed"]:,} fell below zero cash. Red bars are futures that ended with negative cash.')


# -------------------------- RISK ANALYSIS --------------------------

def risk_analysis_page():
    d, r = st.session_state.details, st.session_state.results
    page_header("Risk", "Review risks under the scenario inputs you supplied.")
    if not need_results(r):
        return
    prob = r["probability"]
    bm = base_metrics(d)

    left, right = st.columns([1, 2])
    with left:
        H(ring_html(prob, "survival share"))
    with right:
        c1, c2, c3 = st.columns(3)
        c1.metric("Failure scenarios", f'{r["failed"]:,}')
        c2.metric("Worst-decile end cash", money_short(r["worst"][-1]), help=money(r["worst"][-1]))
        c3.metric("Median cash-out month", f'{r["median_failure_month"]:.0f}' if r.get("median_failure_month") else "—",
                  help="Typical month of first cash-out, among futures that ran out of cash.")
        st.caption("Results depend on your inputs and are not a real-world prediction.")

    section("Danger curve", "Cumulative share of futures that have run out of cash by each month")
    danger_curve(r)

    section("Risk indicators")
    months = r["months"]
    third = max(1, months // 3)
    early = r["cum_failure"][third - 1]
    breach = r["failure_probability"]
    rows = [
        ("Cash depletion risk", f"{breach:.1f}% of paths", "High" if breach >= 50 else "Moderate" if breach >= 20 else "Lower"),
        ("Early failure risk", f"{early:.1f}% ran out within the first {third} month(s)", "High" if early >= 25 else "Moderate" if early >= 10 else "Lower"),
        ("Base-case runway", f"{bm['runway']:.1f} months at base burn" if bm["runway"] else "No monthly burn at base inputs", "Short" if bm["runway"] and bm["runway"] < 6 else "OK"),
        ("Operating cost exposure", f'{money(bm["fixed"])} monthly fixed costs ({bm["fixed_share"]:.0f}% of expected revenue)', "User input"),
        ("Direct variable cost", f'{float(d["cogs_pct"]):.1f}% of revenue', "User input"),
    ]
    st.dataframe(pd.DataFrame(rows, columns=["Risk area", "Indicator", "Signal"]), width="stretch", hide_index=True)

    section("Ending-cash distribution")
    histogram_chart(r)
    st.info("Risk indicators come from the values you entered. The simulation does not prove the real-world probability of startup success; validate inputs with reliable market and operating data. Use the Stress Lab to see which risk matters most.")


# -------------------------- STRESS LAB --------------------------

def stress_lab_page():
    d, r = st.session_state.details, st.session_state.results
    page_header("Stress Lab", "Crash-test your plan against harsher conditions and find your biggest threat.")
    if not need_results(r):
        return
    seed = r.get("seed") or DEFAULT_SEED

    try:
        with st.spinner("Running crash tests..."):
            base = run_sim(d, seed)
            scen = []
            for s in stress_scenarios(d):
                res = run_sim(d, seed, **s["ov"])
                scen.append((s, res))
            tornado = []
            for name, ov in risk_removals():
                res = run_sim(d, seed, **ov)
                tornado.append((name, res["probability"] - base["probability"]))
    except ValueError as exc:
        st.error(str(exc))
        return

    section("1. Crash tests", "Same business, harsher world. Same random draws, so differences come only from the change.")
    cards = pd.DataFrame({
        "Scenario": ["Your base case"] + [f'{s["icon"]} {s["name"]}' for s, _ in scen],
        "What changes": ["Your inputs as entered"] + [s["desc"] for s, _ in scen],
        "Survival": [base["probability"]] + [res["probability"] for _, res in scen],
        "Change (pp)": [0.0] + [res["probability"] - base["probability"] for _, res in scen],
        "Median ending cash": [money(base["median_cash"])] + [money(res["median_cash"]) for _, res in scen],
    })
    chart_df = cards.rename(columns={"Survival": "Survival share"}).copy()
    chart_df["Band"] = np.where(chart_df["Survival share"] >= 75, "Strong (75%+)",
                                np.where(chart_df["Survival share"] >= 50, "Moderate (50–75%)", "Weak (<50%)"))
    hbar(chart_df, "Scenario", "Survival share",
         alt.Color("Band:N", legend=None,
                   scale=alt.Scale(domain=["Strong (75%+)", "Moderate (50–75%)", "Weak (<50%)"],
                                   range=[MINT, AMBER, RED])),
         domain=[0, 100], height=300, title="Survival share (%)")
    st.dataframe(
        cards.style.format({"Survival": "{:.1f}%", "Change (pp)": "{:+.1f}"}),
        width="stretch", hide_index=True,
    )

    storm_res = scen[-1][1]
    if storm_res["probability"] >= 70:
        st.success(f'Your plan holds up in the Perfect storm: {storm_res["probability"]:.1f}% of futures still survive.')
    elif storm_res["probability"] >= 40:
        st.warning(f'In the Perfect storm only {storm_res["probability"]:.1f}% of futures survive. Check the Rescue Plan for ways to build a buffer.')
    else:
        st.error(f'In the Perfect storm just {storm_res["probability"]:.1f}% of futures survive. The plan has little protection against combined shocks.')

    section("2. Risk tornado", "How many percentage points of survival would you gain if each risk did not exist?")
    tor = pd.DataFrame(tornado, columns=["Risk", "Survival gain (pp)"]).sort_values("Survival gain (pp)", ascending=False)
    hbar(tor, "Risk", "Survival gain (pp)", alt.value(VIOLET), height=240, title="Survival gain if removed (pp)")
    top_name, top_gain = tor.iloc[0]["Risk"], float(tor.iloc[0]["Survival gain (pp)"])
    if top_gain > 0.05:
        H(f'<div class="callout"><div class="t">Your biggest threat: {escape(top_name)}</div>'
          f'<div class="b">Removing it would lift your survival share by about {top_gain:.1f} points. '
          f'Spend your planning effort here first: buffers, contracts, insurance or contingency cash.</div></div>')
    else:
        H('<div class="callout"><div class="t">No single risk dominates</div>'
          '<div class="b">Removing any one risk barely changes survival. Your outcome is driven by your base economics, not by shocks.</div></div>')
    st.caption("Counterfactual test: each risk is switched off on its own while all other random draws stay identical.")

    section("3. Build your own crash", "Combine custom shocks and see the effect instantly.")
    a, b = st.columns(2)
    with a:
        dem = st.slider("Customer demand change", -60, 40, -20, format="%d%%", key="cs_dem")
        cogs_add = st.slider("Extra variable cost (points of revenue)", 0, 30, 5, key="cs_cogs")
    with b:
        fix = st.slider("Fixed-cost change", -30, 60, 15, format="%d%%", key="cs_fix")
        cash_cut = st.slider("Working capital change", -80, 50, 0, format="%d%%", key="cs_cash")
    ov = {
        "customers": float(d["customers"]) * (1 + dem / 100),
        "cogs_pct": min(99.99, float(d["cogs_pct"]) + cogs_add),
        "rent": float(d["rent"]) * (1 + fix / 100),
        "salary": float(d["salary"]) * (1 + fix / 100),
        "expenses": float(d["expenses"]) * (1 + fix / 100),
        "marketing": float(d["marketing"]) * (1 + fix / 100),
        "working_capital": max(1.0, float(d["working_capital"]) * (1 + cash_cut / 100)),
    }
    try:
        custom = run_sim(d, seed, **ov)
    except ValueError as exc:
        st.error(str(exc))
        return
    x, y, z = st.columns(3)
    x.metric("Your survival share", f'{base["probability"]:.1f}%')
    y.metric("Custom crash survival", f'{custom["probability"]:.1f}%', f'{custom["probability"] - base["probability"]:+.1f} pp')
    z.metric("Median ending cash", money_short(custom["median_cash"]), help=money(custom["median_cash"]))


# -------------------------- RESCUE PLAN --------------------------

def rescue_plan_page():
    d, r = st.session_state.details, st.session_state.results
    page_header("Rescue Plan", "Find the smallest changes that lift your survival share to a target.")
    if not need_results(r):
        return
    seed = r.get("seed") or DEFAULT_SEED

    c1, c2 = st.columns(2)
    target = c1.slider("Target survival share (%)", 50, 99, 80)
    elasticity = c2.slider("Customers lost per 1% price rise (%)", 0.0, 2.0, 0.5, 0.1,
                           help="0 means customers ignore price rises. 1.0 means a 10% price rise loses 10% of customers.")
    st.caption("The optimizer tests one lever at a time, then a balanced plan that nudges every lever by the same amount. It uses up to 2,000 runs per test.")

    dkey = details_key(d)
    if st.button("🛟 Build rescue plan", type="primary"):
        try:
            with st.spinner("Testing hundreds of what-if scenarios..."):
                out = rescue_search(dkey, float(target), float(elasticity), int(seed), 2000)
        except ValueError as exc:
            st.error(str(exc))
            return
        st.session_state.rescue_out = {"key": dkey, "target": target, "elasticity": elasticity, "out": out}

    saved = st.session_state.get("rescue_out")
    if not saved or saved["key"] != dkey:
        st.info("Choose a target and press **Build rescue plan**.")
        return

    out, target = saved["out"], saved["target"]
    a, b = st.columns(2)
    a.metric("Starting survival share", f'{out["base"]:.1f}%')
    b.metric("Target", f"{target}%")

    if out["base"] >= target:
        st.success("Your plan already meets this target. Raise the target to see what a stronger buffer would take.")
        return

    levers = sorted(out["levers"], key=lambda L: (L["needed"] is None, (L["needed"] or 0) / L["max"]))
    best = next((L for L in levers if L["needed"] is not None), None)
    if best:
        H(f'<div class="callout"><div class="t">Quickest single fix: {escape(best["label"])}</div>'
          f'<div class="b">{escape(describe_lever(d, best["key"], best["needed"]))}. '
          f'Survival share would reach about {best["p_needed"]:.1f}%.</div></div>')
    else:
        st.warning("No single lever reaches the target within its tested range. See the balanced plan below.")

    section("Every lever on its own", "Smallest change that reaches your target, if any")
    rows = []
    for L in levers:
        if L["needed"] is not None:
            rows.append((L["label"], describe_lever(d, L["key"], L["needed"]), f'{L["p_needed"]:.1f}%'))
        else:
            rows.append((L["label"], f'Not enough within the tested range (up to {L["max"] * 100:.0f}%)', f'{L["p_max"]:.1f}% at best'))
    st.dataframe(pd.DataFrame(rows, columns=["Lever", "What to do", "Survival after"]), width="stretch", hide_index=True)

    section("Balanced plan", "Nudge price, customers, variable cost, rent and overheads by the same percentage")
    combo = out["combo"]
    if combo["needed"] is not None:
        k = combo["needed"] * 100
        st.success(f'A **{k:.1f}%** improvement on each lever (price up, customers up, variable cost, rent and overheads down) '
                   f'lifts survival share to about **{combo["p"]:.1f}%**.')
    else:
        st.warning("Even a 30% improvement on every lever does not reach the target. Consider more working capital or a different business model.")
    cdf = pd.DataFrame(combo["curve"], columns=["Nudge", "Survival"])
    line = alt.Chart(cdf).mark_line(color=MINT, strokeWidth=3, point=True).encode(
        x=alt.X("Nudge:Q", title="Improvement applied to every lever (%)"),
        y=alt.Y("Survival:Q", title="Survival share (%)", scale=alt.Scale(domain=[0, 100])),
    )
    rule = alt.Chart(pd.DataFrame({"y": [target]})).mark_rule(color=AMBER, strokeDash=[6, 4]).encode(y="y:Q")
    show_chart(style_chart(line + rule, 280))
    st.caption("Dashed line: your target. These levers are modelled changes; check that each one is realistic for your market before relying on it.")


# -------------------------- WHAT-IF --------------------------

def what_if_page():
    d, r = st.session_state.details, st.session_state.results
    page_header("What-if", "Test changes to your business assumptions.")
    if not need_results(r):
        return
    seed = r.get("seed") or DEFAULT_SEED
    with st.form("what_if_form"):
        st.subheader("Adjust business assumptions")
        a, b = st.columns(2)
        with a:
            price_delta = st.slider("Selling price change", -50, 100, 0, format="%d%%")
            customer_delta = st.slider("Customer demand change", -50, 100, 0, format="%d%%")
            cogs_delta = st.slider("Direct variable cost change", -50, 50, 0, format="%d%%")
        with b:
            rent_delta = st.slider("Rent change", -50, 100, 0, format="%d%%")
            marketing_delta = st.slider("Marketing cost change", -50, 100, 0, format="%d%%")
            cash_delta = st.slider("Working capital change", -50, 200, 0, format="%d%%")
        submitted = st.form_submit_button("Analyze alternative scenario", type="primary", width="stretch")
    if submitted:
        ov = {
            "price": max(0.01, float(d["price"]) * (1 + price_delta / 100)),
            "customers": max(0.0, float(d["customers"]) * (1 + customer_delta / 100)),
            "cogs_pct": min(99.99, max(0.0, float(d["cogs_pct"]) * (1 + cogs_delta / 100))),
            "rent": max(0.0, float(d["rent"]) * (1 + rent_delta / 100)),
            "marketing": max(0.0, float(d["marketing"]) * (1 + marketing_delta / 100)),
            "working_capital": max(1.0, float(d["working_capital"]) * (1 + cash_delta / 100)),
        }
        try:
            alt_result = run_sim(d, seed, **ov)
            original = run_sim(d, seed)
        except ValueError as exc:
            st.error(str(exc))
            return
        delta = alt_result["probability"] - original["probability"]
        section("Scenario comparison")
        x, y, z = st.columns(3)
        x.metric("Original survival", f'{original["probability"]:.1f}%')
        y.metric("Alternative survival", f'{alt_result["probability"]:.1f}%', f"{delta:+.1f} pp")
        z.metric("Alternative ending cash", money_short(alt_result["median_cash"]), help=money(alt_result["median_cash"]))

        n = len(original["realistic"])
        cmp_df = pd.DataFrame({
            "Month": list(range(n)) * 2,
            "Cash": original["realistic"] + alt_result["realistic"],
            "Scenario": ["Original"] * n + ["Alternative"] * n,
        })
        chart = alt.Chart(cmp_df).mark_line(strokeWidth=3).encode(
            x="Month:Q", y=alt.Y("Cash:Q", axis=alt.Axis(format="~s"), title="Median cash (₹)"),
            color=alt.Color("Scenario:N", scale=alt.Scale(domain=["Original", "Alternative"], range=[MUTED, MINT])),
        )
        zero = alt.Chart(pd.DataFrame({"y": [0]})).mark_rule(color=RED, strokeDash=[6, 4]).encode(y="y:Q")
        show_chart(style_chart(chart + zero, 300))

        st.session_state.what_if_result = {
            "Survival (alternative)": f'{alt_result["probability"]:.1f}%',
            "Median ending cash": money(alt_result["median_cash"]),
            "Price change": f"{price_delta}%", "Customer change": f"{customer_delta}%",
            "Variable cost change": f"{cogs_delta}%", "Rent change": f"{rent_delta}%",
            "Marketing change": f"{marketing_delta}%", "Working capital change": f"{cash_delta}%",
        }
        if delta > 0:
            st.success("The alternative assumptions improve the modelled survival share.")
        elif delta < 0:
            st.warning("The alternative assumptions reduce the modelled survival share.")
        else:
            st.info("The alternative assumptions do not change the modelled survival share.")
    previous = st.session_state.get("what_if_result")
    if previous and not submitted:
        st.caption("Last tested alternative scenario")
        st.dataframe(pd.DataFrame(list(previous.items()), columns=["Item", "Value"]), width="stretch", hide_index=True)


# -------------------------- BREAK EVEN --------------------------

def break_even_page():
    d = st.session_state.details
    page_header("Break-even", "Find the sales needed to cover costs.")
    bm = base_metrics(d)
    c1, c2 = st.columns(2)
    with c1:
        fixed = st.number_input("Monthly fixed costs (₹)", min_value=0.0, value=float(bm["fixed"]), step=1000.0)
        price = st.number_input("Selling price per customer (₹)", min_value=0.01, value=max(0.01, float(d["price"])), step=10.0)
    with c2:
        cogs_pct = st.slider("Variable cost percentage", 0.0, 95.0, float(min(95.0, max(0.0, float(d["cogs_pct"])))), step=0.5, format="%.1f%%")
        current_customers = st.number_input("Expected monthly customers", min_value=0.0, value=float(d["customers"]), step=50.0)
    contribution_per_unit = price * (1 - cogs_pct / 100)
    if contribution_per_unit <= 0:
        st.error("Variable cost percentage must be below 100%.")
        return
    break_even_customers = int(np.ceil(fixed / contribution_per_unit))
    break_even_revenue = break_even_customers * price
    expected_profit = current_customers * contribution_per_unit - fixed
    a, b, c, e = st.columns(4)
    a.metric("Break-even customers", f"{break_even_customers:,}")
    b.metric("Break-even revenue", money_short(break_even_revenue), help=money(break_even_revenue))
    c.metric("Estimated monthly profit", money_short(expected_profit), help=money(expected_profit))
    inv = float(d["investment"])
    e.metric("Months to recover investment", f"{inv / expected_profit:.1f}" if expected_profit > 0 and inv > 0 else "—",
             help="Investment divided by estimated monthly profit, with no growth or shocks.")

    cap, cap_name = effective_capacity(d)
    if break_even_customers > cap:
        st.error(f"Break-even needs {break_even_customers:,} customers, but your {cap_name.lower()} limit is {cap:,.0f}.")
    elif current_customers > cap:
        st.warning(f"Expected demand exceeds your {cap_name.lower()} limit of {cap:,.0f}. Profit above assumes no limit.")

    section("Break-even curve")
    top = max(break_even_customers, current_customers, 10)
    volume = np.arange(0, top * 2 + 1, max(1, int(top / 30)))
    chart = pd.DataFrame({
        "Revenue": volume * price,
        "Total cost": fixed + volume * price * cogs_pct / 100,
    }, index=volume)
    chart.index.name = "Customers per month"
    st.line_chart(chart, color=[MINT, RED], width="stretch")
    if current_customers >= break_even_customers:
        st.success(f"Your expected demand is {current_customers - break_even_customers:,.0f} customers above break-even.")
    else:
        st.warning(f"You need approximately {break_even_customers - current_customers:,.0f} additional customers per month to break even.")


# -------------------------- REPORTS --------------------------

def build_report_dict(d, r):
    report = {
        "Business name": d["name"],
        "Business category": d["type"],
        "Business location": d["location"],
        "Initial investment (INR)": d["investment"],
        "Working capital (INR)": d["working_capital"],
        "Selling price (INR)": d["price"],
        "Expected monthly customers": d["customers"],
        "Direct variable cost (%)": d["cogs_pct"],
        "Monthly rent (INR)": d["rent"],
        "Monthly salaries (INR)": d["salary"],
        "Other monthly expenses (INR)": d["expenses"],
        "Monthly marketing (INR)": d["marketing"],
        "Forecast months": d["months"],
        "Simulation runs": d["runs"],
        "Demand volatility (%)": d["demand_volatility_pct"],
        "Monthly customer growth (%)": d["monthly_growth_pct"],
        "Monthly cost inflation (%)": d["cost_inflation_pct"],
        "Downturn probability (%)": d["downturn_probability_pct"],
        "Downturn demand drop range (%)": f'{d["downturn_drop_min_pct"]}–{d["downturn_drop_max_pct"]}',
        "Downturn duration (months)": f'{d["downturn_duration_min"]}–{d["downturn_duration_max"]}',
        "Emergency expense probability per month (%)": d["emergency_probability_pct"],
        "Emergency expense range (INR)": f'{d["emergency_min"]}–{d["emergency_max"]}',
        "Rent shock probability (%)": d["rent_shock_probability_pct"],
        "Rent increase if shock (%)": d["rent_increase_pct"],
        "Competitor move probability (%)": d["competitor_probability_pct"],
        "Customers lost to competitor (%)": d["competitor_demand_loss_pct"],
        "Competitor price cut (%)": d["competitor_price_cut_pct"],
        "Maximum customers per month (0 = no limit)": d["max_customers"],
        "Staff count": d["staff_count"],
        "Customers per staff per month": d["customers_per_staff"],
        "Stock limit per month (0 = no limit)": d["stock_limit"],
    }
    if r:
        report.update({
            "Simulated survival share (%)": round(r["probability"], 2),
            "Probability of ending in profit (%)": round(r["profitability_probability"], 2),
            "Investment payback probability (%)": round(r["payback_probability"], 2),
            "Median total revenue (INR)": round(r["median_revenue"], 2),
            "Median monthly profit (INR)": round(r["median_monthly_profit"], 2),
            "Median ending cash (INR)": round(r["median_cash"], 2),
            "Successful scenarios": r["survived"],
            "Failed scenarios": r["failed"],
        })
    return report


def build_html_report(d, r, rating):
    rows = "".join(
        f"<tr><td>{escape(str(k))}</td><td>{escape(str(v))}</td></tr>"
        for k, v in build_report_dict(d, r).items()
    )
    stars = "★" * rating["stars"] + "☆" * (5 - rating["stars"]) if rating else "n/a"
    label = escape(rating["label"]) if rating else ""
    insights = "".join(
        f"<li><b>{escape(t)}.</b> {escape(b)}</li>" for _, t, b, _ in build_insights(d, r)
    ) if r else ""
    verdict = ""
    if r and rating:
        v = verdict_data(d, r, rating)
        verdict = (f'<div class="verdict"><b>Verdict: {escape(v["head"])}</b><br>'
                   f'{escape(" · ".join(v["reasons"]))}. {escape(v["advice"])}</div>')
    kpis = ""
    if r:
        kpis = (
            f'<div class="k"><span>Survival share</span><b>{r["probability"]:.1f}%</b></div>'
            f'<div class="k"><span>Median end cash</span><b>{escape(money_short(r["median_cash"]))}</b></div>'
            f'<div class="k"><span>Avg monthly profit</span><b>{escape(money_short(r["median_monthly_profit"]))}</b></div>'
            f'<div class="k"><span>Payback chance</span><b>{r["payback_probability"]:.0f}%</b></div>'
        )
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<title>{escape(d["name"])} – CRASHTEST AI one-pager</title>
<style>
body{{font-family:Arial,Helvetica,sans-serif;color:#1c2033;max-width:860px;margin:32px auto;padding:0 20px}}
h1{{margin:0 0 4px}} .sub{{color:#666;margin-bottom:18px}}
.rate{{font-size:28px;color:#e5a000;letter-spacing:3px}}
.kpis{{display:flex;gap:12px;flex-wrap:wrap;margin:18px 0}}
.k{{border:1px solid #d8dbe8;border-radius:10px;padding:10px 14px;min-width:150px}}
.k span{{display:block;color:#666;font-size:12px}} .k b{{font-size:20px}}
.verdict{{border-left:5px solid #8069F2;background:#f4f2ff;padding:10px 14px;border-radius:6px;margin:10px 0 16px 0}}
table{{border-collapse:collapse;width:100%;font-size:14px}}
td{{border-bottom:1px solid #e5e7f0;padding:6px 8px}} td:first-child{{color:#555;width:55%}}
.note{{background:#f4f2ff;border-radius:8px;padding:10px 14px;font-size:12.5px;color:#444;margin-top:22px}}
</style></head><body>
<h1>{escape(d["name"])}</h1>
<div class="sub">{escape(str(d["type"]))} · {escape(str(d["location"]))} · generated {datetime.now():%d %b %Y}</div>
<div class="rate">{stars}</div><div class="sub">Crash Safety Rating: {label}</div>
{verdict}
<div class="kpis">{kpis}</div>
<h3>Key findings</h3><ul>{insights}</ul>
<h3>Assumptions and results</h3><table>{rows}</table>
<div class="note">Generated by CRASHTEST AI. Results come from a Monte Carlo simulation of the assumptions entered by the user.
They describe simulated scenarios, not guaranteed real-world outcomes, and are not financial advice.</div>
</body></html>"""


def reports_page():
    d, r = st.session_state.details, st.session_state.results
    page_header("Reports", "View and download your results.")
    report = build_report_dict(d, r)
    report_df = pd.DataFrame(list(report.items()), columns=["Metric", "Value"])
    report_display_df = report_df.copy()
    report_display_df["Value"] = report_display_df["Value"].astype(str)
    st.dataframe(report_display_df, width="stretch", hide_index=True)

    if r:
        rating = safe_rating(d, r)
        st.download_button(
            "📄 Download investor one-pager (HTML)",
            build_html_report(d, r, rating).encode("utf-8"),
            file_name="crashtest_ai_one_pager.html",
            mime="text/html",
            width="stretch",
        )
        st.caption("Open the file in a browser and use Print → Save as PDF to share it.")
    st.download_button(
        "⬇ Download business summary (CSV)",
        report_df.to_csv(index=False).encode("utf-8"),
        file_name="crashtest_ai_business_summary.csv",
        mime="text/csv",
        width="stretch"
    )
    if r:
        monthly = pd.DataFrame({
            "Month": range(1, int(d["months"]) + 1),
            "Revenue (INR)": r["monthly_revenue"],
            "Profit (INR)": r["monthly_profit"],
            "Operating cost (INR)": r["monthly_cost"],
        })
        st.download_button(
            "⬇ Download monthly forecast (CSV)",
            monthly.to_csv(index=False).encode("utf-8"),
            file_name="crashtest_ai_monthly_forecast.csv",
            mime="text/csv",
            width="stretch"
        )
    else:
        st.info("Run a simulation to include forecast metrics in your report.")


# =========================================================
# v6 HACKATHON PAGES
# =========================================================

# -------------------------- SENSITIVITY HEATMAP --------------------------

def sensitivity_page():
    d, r = st.session_state.details, st.session_state.results
    page_header("Sensitivity Heatmap", "See which numbers your survival depends on most.")
    if not need_results(r):
        return
    seed = r.get("seed") or DEFAULT_SEED
    rr = min(int(d["runs"]), 500)
    price_steps = [-20, -10, 0, 10, 20]
    cust_steps = [-30, -15, 0, 15, 30]
    p_lab = [f"{p:+d}%" for p in price_steps]
    c_lab = [f"{c:+d}%" for c in cust_steps]

    try:
        with st.spinner("Testing 25 price × demand combinations..."):
            rows = []
            for ps in price_steps:
                for cs in cust_steps:
                    res = run_sim(d, seed, runs=rr,
                                  price=float(d["price"]) * (1 + ps / 100),
                                  customers=float(d["customers"]) * (1 + cs / 100))
                    rows.append({"Price change": f"{ps:+d}%", "Customer change": f"{cs:+d}%",
                                 "Survival": res["probability"]})
            base = run_sim(d, seed, runs=rr)["probability"]
            sens = []
            for label, key in [("Price", "price"), ("Customers", "customers"),
                               ("Variable cost %", "cogs_pct"), ("Rent", "rent"),
                               ("Salaries", "salary"), ("Marketing", "marketing")]:
                v = float(d[key])
                up = min(99.99, v * 1.1) if key == "cogs_pct" else v * 1.1
                lo = run_sim(d, seed, runs=rr, **{key: v * 0.9})["probability"]
                hi = run_sim(d, seed, runs=rr, **{key: up})["probability"]
                sens.append({"Input": label, "Swing (pp)": abs(hi - lo)})
    except ValueError as exc:
        st.error(str(exc))
        return

    section("1. Price × demand heatmap", "Survival share for every combination (green = safe, red = danger)")
    df = pd.DataFrame(rows)
    heat = alt.Chart(df).mark_rect(cornerRadius=4).encode(
        x=alt.X("Customer change:O", sort=c_lab, title="Customer demand change"),
        y=alt.Y("Price change:O", sort=p_lab, title="Price change"),
        color=alt.Color("Survival:Q", title="Survival %",
                        scale=alt.Scale(domain=[0, 50, 100], range=[RED, AMBER, MINT])),
        tooltip=["Price change", "Customer change", alt.Tooltip("Survival:Q", format=".1f")],
    )
    text_layer = alt.Chart(df).mark_text(fontWeight="bold", color="#0F1220").encode(
        x=alt.X("Customer change:O", sort=c_lab), y=alt.Y("Price change:O", sort=p_lab),
        text=alt.Text("Survival:Q", format=".0f"),
    )
    show_chart(style_chart(heat + text_layer, 320))
    st.caption("Centre cell (0% / 0%) is your base case. Prices and demand are changed independently here; "
               "use the Pricing page for a price-elasticity model.")

    best = df.sort_values("Survival", ascending=False).iloc[0]
    worst = df.sort_values("Survival", ascending=True).iloc[0]
    x, y = st.columns(2)
    x.metric("Best cell", f'{best["Survival"]:.0f}%', f'price {best["Price change"]}, demand {best["Customer change"]}')
    y.metric("Worst cell", f'{worst["Survival"]:.0f}%', f'price {worst["Price change"]}, demand {worst["Customer change"]}',
             delta_color="off")

    section("2. Which input matters most?", "Survival swing when each input moves ±10%")
    sdf = pd.DataFrame(sens).sort_values("Swing (pp)", ascending=False)
    hbar(sdf, "Input", "Swing (pp)", alt.value(CYAN), height=260, title="Survival swing for a ±10% change (pp)")
    top = sdf.iloc[0]
    H(f'<div class="callout"><div class="t">Most sensitive input: {escape(top["Input"])}</div>'
      f'<div class="b">A 10% move in {escape(top["Input"].lower())} swings survival by about {top["Swing (pp)"]:.1f} points '
      f'(base {base:.1f}%). Validate this number first with real market data.</div></div>')


# -------------------------- PRICING OPTIMIZER --------------------------

def pricing_page():
    d, r = st.session_state.details, st.session_state.results
    page_header("Pricing Optimizer", "Find the price that balances survival and profit.")
    if not need_results(r):
        return
    seed = r.get("seed") or DEFAULT_SEED
    rr = min(int(d["runs"]), 1000)

    elasticity = st.slider("Customers lost per 1% price rise (%)", 0.0, 2.0, 0.5, 0.1, key="price_elast",
                           help="0 = customers ignore price. 1.0 = a 10% price rise loses 10% of customers.")
    steps = [-30, -20, -10, 0, 10, 20, 30, 40, 50]
    try:
        with st.spinner("Testing nine price points..."):
            rows = []
            for s in steps:
                x = s / 100
                res = run_sim(d, seed, runs=rr,
                              price=float(d["price"]) * (1 + x),
                              customers=float(d["customers"]) * max(0.0, 1 - elasticity * x))
                rows.append({
                    "Price change": s,
                    "Price (₹)": float(d["price"]) * (1 + x),
                    "Survival (%)": res["probability"],
                    "Median total profit (₹)": res["median_total_profit"],
                    "Median ending cash (₹)": res["median_cash"],
                })
    except ValueError as exc:
        st.error(str(exc))
        return
    df = pd.DataFrame(rows)

    best_surv = df.loc[df["Survival (%)"].idxmax()]
    best_prof = df.loc[df["Median total profit (₹)"].idxmax()]
    current = df[df["Price change"] == 0].iloc[0]

    a, b, c = st.columns(3)
    a.metric("Current price", money(current["Price (₹)"]), f'survival {current["Survival (%)"]:.1f}%', delta_color="off")
    b.metric("Best for survival", money(best_surv["Price (₹)"]),
             f'{best_surv["Survival (%)"] - current["Survival (%)"]:+.1f} pp')
    c.metric("Best for profit", money(best_prof["Price (₹)"]),
             f'{money_short(best_prof["Median total profit (₹)"] - current["Median total profit (₹)"])} vs now')

    t1, t2 = st.tabs(["Survival vs price", "Profit vs price"])
    with t1:
        line = alt.Chart(df).mark_line(color=MINT, strokeWidth=3, point=True).encode(
            x=alt.X("Price (₹):Q", title="Price (₹)"),
            y=alt.Y("Survival (%):Q", scale=alt.Scale(domain=[0, 100])),
            tooltip=[alt.Tooltip("Price (₹):Q", format=",.0f"), alt.Tooltip("Survival (%):Q", format=".1f")],
        )
        show_chart(style_chart(line, 300))
    with t2:
        line = alt.Chart(df).mark_line(color=VIOLET, strokeWidth=3, point=True).encode(
            x=alt.X("Price (₹):Q", title="Price (₹)"),
            y=alt.Y("Median total profit (₹):Q", axis=alt.Axis(format="~s")),
            tooltip=[alt.Tooltip("Price (₹):Q", format=",.0f"),
                     alt.Tooltip("Median total profit (₹):Q", format=",.0f")],
        )
        zero = alt.Chart(pd.DataFrame({"y": [0]})).mark_rule(color=RED, strokeDash=[6, 4]).encode(y="y:Q")
        show_chart(style_chart(line + zero, 300))

    if best_surv["Price change"] == 0 and best_prof["Price change"] == 0:
        st.success("Your current price is already the best of the tested prices under this elasticity.")
    elif best_surv["Price change"] != best_prof["Price change"]:
        H(f'<div class="callout"><div class="t">Survival and profit pull in different directions</div>'
          f'<div class="b">{money(best_surv["Price (₹)"])} maximises survival while {money(best_prof["Price (₹)"])} '
          f'maximises profit. Pick based on whether you are protecting cash or chasing returns.</div></div>')
    else:
        H(f'<div class="callout"><div class="t">Sweet spot: {money(best_surv["Price (₹)"])}</div>'
          f'<div class="b">This price is best for both survival and profit under your elasticity assumption.</div></div>')

    show = df.copy()
    show["Price change"] = show["Price change"].map(lambda v: f"{v:+d}%")
    st.dataframe(
        show.style.format({"Price (₹)": "₹{:,.0f}", "Survival (%)": "{:.1f}%",
                           "Median total profit (₹)": "₹{:,.0f}", "Median ending cash (₹)": "₹{:,.0f}"}),
        width="stretch", hide_index=True)
    st.caption("Elasticity is your own assumption: test a market sample before trusting any price change.")


# -------------------------- FUNDING PLANNER --------------------------

def funding_needed(d, seed, target, runs):
    """Smallest working capital reaching the target survival share (bisection)."""
    base_wc = float(d["working_capital"])

    def surv(mult):
        return run_sim(d, seed, runs=runs, working_capital=base_wc * mult)["probability"]

    lo, hi = 0.1, 30.0
    if surv(lo) >= target:
        return base_wc * lo
    if surv(hi) < target:
        return None
    for _ in range(14):
        mid = (lo + hi) / 2
        if surv(mid) >= target:
            hi = mid
        else:
            lo = mid
    return base_wc * hi


def funding_page():
    d, r = st.session_state.details, st.session_state.results
    page_header("Funding Planner", "How much cash do you really need to survive?")
    if not need_results(r):
        return
    seed = r.get("seed") or DEFAULT_SEED
    rr = min(int(d["runs"]), 1000)
    target = st.slider("Target survival share (%)", 50, 99, 90)
    wc = float(d["working_capital"])

    try:
        with st.spinner("Searching for the funding level that hits your target..."):
            need = funding_needed(d, seed, float(target), rr)
            mults = [0.5, 0.75, 1, 1.5, 2, 3, 4, 6]
            curve = [(wc * m, run_sim(d, seed, runs=rr, working_capital=wc * m)["probability"]) for m in mults]
    except ValueError as exc:
        st.error(str(exc))
        return

    a, b, c = st.columns(3)
    a.metric("Current working capital", money_short(wc), help=money(wc))
    if need is None:
        b.metric("Needed for target", "Not reachable")
        st.error("Even 30× your current cash does not reach this target. The business model itself "
                 "(price, costs, demand) needs to change. Try the Rescue Plan.")
    else:
        gap = need - wc
        b.metric(f"Needed for {target}% survival", money_short(need), help=money(need))
        c.metric("Extra funding to raise" if gap > 0 else "Cash buffer to spare",
                 money_short(abs(gap)), help=money(abs(gap)))
        if gap > 0:
            H(f'<div class="callout"><div class="t">Recommended raise: {escape(money_short(gap))}</div>'
              f'<div class="b">Raising this on top of your {escape(money_short(wc))} lifts your survival share to about {target}% '
              f'in the simulation. Use this number as the basis of your investor ask.</div></div>')
        else:
            st.success("You already have more cash than the target requires.")

    section("Survival vs working capital", "Diminishing returns: where extra cash stops helping")
    cdf = pd.DataFrame(curve, columns=["Working capital", "Survival"])
    line = alt.Chart(cdf).mark_line(color=MINT, strokeWidth=3, point=True).encode(
        x=alt.X("Working capital:Q", title="Working capital (₹)", axis=alt.Axis(format="~s")),
        y=alt.Y("Survival:Q", title="Survival share (%)", scale=alt.Scale(domain=[0, 100])),
        tooltip=[alt.Tooltip("Working capital:Q", format=",.0f"), alt.Tooltip("Survival:Q", format=".1f")],
    )
    rule = alt.Chart(pd.DataFrame({"y": [target]})).mark_rule(color=AMBER, strokeDash=[6, 4]).encode(y="y:Q")
    show_chart(style_chart(line + rule, 300))
    st.caption("Dashed line: your target. Same random draws for every point, so the curve reflects cash alone.")

    section("Funding ladder", "What each level of extra cash buys you")
    ladder = []
    for pct in [0, 25, 50, 100, 200]:
        res = run_sim(d, seed, runs=rr, working_capital=wc * (1 + pct / 100))
        ladder.append({
            "Extra cash": f"+{pct}%",
            "Total working capital": money(wc * (1 + pct / 100)),
            "Survival": res["probability"],
            "Median ending cash": money(res["median_cash"]),
        })
    st.dataframe(pd.DataFrame(ladder).style.format({"Survival": "{:.1f}%"}), width="stretch", hide_index=True)


# -------------------------- ACTION PLAN --------------------------

PRIO_ORDER = {"high": 0, "med": 1, "low": 2}


def build_actions(d, r, rating):
    """Rule-based, prioritised to-do list generated from the numbers."""
    bm = base_metrics(d)
    seed = r.get("seed") or DEFAULT_SEED
    actions = []

    if bm["profit"] < 0:
        actions.append(("high", "Stop the monthly loss",
                        f"You lose about {money(-bm['profit'])} a month at base inputs. Raise price, cut variable cost "
                        f"or reduce fixed costs until the contribution covers {money(bm['fixed'])} of fixed spend."))
    if bm["be_customers"] != float("inf") and 0 <= bm["cushion"] < 15:
        actions.append(("high", "Widen your demand cushion",
                        f"Demand only has to fall {bm['cushion']:.0f}% before you lose money. Aim for a cushion of 25% or more "
                        f"by lowering fixed costs or lifting price."))
    if bm["runway"] is not None and bm["runway"] < 6:
        actions.append(("high", "Extend your runway",
                        f"At base burn your cash lasts {bm['runway']:.1f} months. Open the Funding Planner to size an extra raise."))
    if rating and rating["storm_survival"] < 50:
        actions.append(("high", "Build a buffer for combined shocks",
                        f"Only {rating['storm_survival']:.0f}% of futures survive the Perfect storm. Hold reserve cash "
                        f"equal to several months of fixed costs and negotiate flexible rent terms."))
    if bm["fixed_share"] >= 60:
        actions.append(("med", "Lower the fixed-cost weight",
                        f"Fixed costs take {bm['fixed_share']:.0f}% of expected revenue. Convert some fixed costs to variable "
                        f"(commission pay, shared space, pay-per-use tools)."))
    if float(d["cogs_pct"]) >= 45:
        actions.append(("med", "Attack direct variable cost",
                        f"Variable cost is {float(d['cogs_pct']):.0f}% of revenue. Renegotiate with suppliers, change pack sizes "
                        f"or redesign the menu / product mix."))
    if r["probability"] < 70:
        actions.append(("med", "Run the Rescue Plan",
                        "Survival is below 70%. Use the Rescue Plan to find the smallest single change that lifts it to your target."))
    if float(d["investment"]) > 0 and r["payback_probability"] < 50:
        actions.append(("med", "Rework the payback story",
                        f"Only {r['payback_probability']:.0f}% of futures recover your investment in {r['months']} months. "
                        f"Consider a longer horizon, a lower initial spend or a phased launch."))

    try:
        removal = []
        for name, ov in risk_removals():
            res = run_sim(d, seed, **ov)
            removal.append((name, res["probability"] - r["probability"]))
        removal.sort(key=lambda t: t[1], reverse=True)
        if removal and removal[0][1] > 0.5:
            actions.append(("med", f"Plan for your biggest threat: {removal[0][0].lower()}",
                            f"Removing it would add about {removal[0][1]:.1f} points of survival. Put a specific mitigation "
                            f"in writing (contract, insurance, reserve fund) before launch."))
    except ValueError:
        pass

    actions.append(("low", "Validate your assumptions with real data",
                    "Talk to 15–20 potential customers and 2–3 suppliers. Replace guessed inputs (price, volume, cost) with quotes."))
    actions.append(("low", "Set a monthly re-run habit",
                    "Re-run this model each month with actual sales and costs. Compare reality against the simulated cash fan."))
    actions.append(("low", "Prepare your investor one-pager",
                    "Download the one-pager from Reports and share it along with the Funding Planner's recommended raise."))
    return sorted(actions, key=lambda a: PRIO_ORDER[a[0]])


def action_plan_page():
    d, r = st.session_state.details, st.session_state.results
    page_header("Action Plan", "A prioritised to-do list generated from your own numbers.")
    if not need_results(r):
        return
    rating = safe_rating(d, r)
    actions = build_actions(d, r, rating)

    done_map = st.session_state.setdefault("action_done", {})
    done = 0
    labels = {"high": "HIGH", "med": "MEDIUM", "low": "ROUTINE"}
    for i, (prio, title, body) in enumerate(actions):
        key = f"act_{i}_{title}"
        c1, c2 = st.columns([0.06, 0.94])
        with c1:
            checked = st.checkbox("done", value=done_map.get(key, False), key=key, label_visibility="collapsed")
        done_map[key] = checked
        done += int(checked)
        with c2:
            H(f'<div class="action-card"><span class="prio {prio}">{labels[prio]}</span>'
              f'<div><div class="t">{escape(title)}</div><div class="b">{escape(body)}</div></div></div>')

    st.progress(done / len(actions) if actions else 0.0)
    st.caption(f"{done} of {len(actions)} actions completed")

    md = ["# Action plan: " + str(d["name"]), ""]
    for prio, title, body in actions:
        md.append(f"- [ ] **[{labels[prio]}] {title}**: {body}")
    st.download_button("⬇ Download action plan (Markdown)", "\n".join(md).encode("utf-8"),
                       file_name="crashtest_ai_action_plan.md", mime="text/markdown", width="stretch")


# -------------------------- SCENARIO COMPARE --------------------------

def compare_page():
    d, r = st.session_state.details, st.session_state.results
    page_header("Compare Scenarios", "Save up to five strategies and compare them side by side.")
    if not need_results(r):
        return
    seed = r.get("seed") or DEFAULT_SEED
    saved = st.session_state.setdefault("saved_scenarios", [])

    with st.form("compare_form"):
        st.subheader("Build a strategy")
        name = st.text_input("Strategy name", placeholder="e.g. Premium pricing")
        a, b = st.columns(2)
        with a:
            p = st.slider("Price change", -40, 60, 0, format="%d%%", key="cmp_price")
            cu = st.slider("Customer demand change", -50, 80, 0, format="%d%%", key="cmp_cust")
            cg = st.slider("Variable cost change", -40, 40, 0, format="%d%%", key="cmp_cogs")
        with b:
            rn = st.slider("Rent change", -50, 50, 0, format="%d%%", key="cmp_rent")
            ov = st.slider("Salaries & other costs change", -50, 50, 0, format="%d%%", key="cmp_over")
            wc = st.slider("Working capital change", -50, 200, 0, format="%d%%", key="cmp_wc")
        add = st.form_submit_button("➕ Add to comparison", type="primary", width="stretch")

    if add:
        if not name.strip():
            st.error("Give the strategy a name.")
        elif len(saved) >= 5:
            st.warning("You can compare up to five strategies. Clear the list to start again.")
        else:
            ovr = {
                "price": max(0.01, float(d["price"]) * (1 + p / 100)),
                "customers": max(0.0, float(d["customers"]) * (1 + cu / 100)),
                "cogs_pct": min(99.99, max(0.0, float(d["cogs_pct"]) * (1 + cg / 100))),
                "rent": max(0.0, float(d["rent"]) * (1 + rn / 100)),
                "salary": max(0.0, float(d["salary"]) * (1 + ov / 100)),
                "expenses": max(0.0, float(d["expenses"]) * (1 + ov / 100)),
                "working_capital": max(1.0, float(d["working_capital"]) * (1 + wc / 100)),
            }
            saved.append({"name": name.strip(), "ov": ovr,
                          "summary": f"price {p:+d}%, demand {cu:+d}%, var cost {cg:+d}%, rent {rn:+d}%, other {ov:+d}%, cash {wc:+d}%"})
            st.session_state.saved_scenarios = saved

    try:
        base = run_sim(d, seed)
        rows = [{"Strategy": "Current plan", "What changes": "Your inputs as entered",
                 "Survival (%)": base["probability"], "Median ending cash": base["median_cash"],
                 "Median monthly profit": base["median_monthly_profit"]}]
        for s in saved:
            res = run_sim(d, seed, **s["ov"])
            rows.append({"Strategy": s["name"], "What changes": s["summary"],
                         "Survival (%)": res["probability"], "Median ending cash": res["median_cash"],
                         "Median monthly profit": res["median_monthly_profit"]})
    except ValueError as exc:
        st.error(str(exc))
        return

    df = pd.DataFrame(rows)
    section("Scenario scoreboard")
    st.dataframe(df.style.format({"Survival (%)": "{:.1f}%", "Median ending cash": "₹{:,.0f}",
                                  "Median monthly profit": "₹{:,.0f}"}),
                 width="stretch", hide_index=True)

    if len(df) > 1:
        t1, t2 = st.tabs(["Survival", "Ending cash"])
        with t1:
            hbar(df, "Strategy", "Survival (%)", alt.value(MINT), domain=[0, 100], height=40 + 46 * len(df),
                 title="Survival share (%)")
        with t2:
            hbar(df, "Strategy", "Median ending cash", alt.condition("datum['Median ending cash'] < 0", alt.value(RED), alt.value(VIOLET)),
                 height=40 + 46 * len(df), title="Median ending cash (₹)")
        winner = df.sort_values("Survival (%)", ascending=False).iloc[0]
        H(f'<div class="callout"><div class="t">Safest strategy: {escape(str(winner["Strategy"]))}</div>'
          f'<div class="b">Survival share {winner["Survival (%)"]:.1f}% with median ending cash {escape(money_short(winner["Median ending cash"]))}.</div></div>')
    else:
        st.info("Add at least one strategy to see the comparison charts.")

    if saved and st.button("🗑 Clear all strategies"):
        st.session_state.saved_scenarios = []
        st.rerun()


# -------------------------- INVESTOR PITCH MODE --------------------------

def pitch_page():
    d, r = st.session_state.details, st.session_state.results
    page_header("Investor Pitch", "Five slides generated live from your simulation. Present straight from the app.")
    if not need_results(r):
        return
    seed = r.get("seed") or DEFAULT_SEED
    rr = min(int(d["runs"]), 1000)
    bm = base_metrics(d)
    rating = safe_rating(d, r)

    try:
        scen = [(s, run_sim(d, seed, **s["ov"])) for s in stress_scenarios(d)]
        removal = sorted(
            [(name, run_sim(d, seed, **ov)["probability"] - r["probability"]) for name, ov in risk_removals()],
            key=lambda t: t[1], reverse=True)
        need = funding_needed(d, seed, 85.0, rr)
    except ValueError as exc:
        st.error(str(exc))
        return

    # Slide 1: the venture
    H(f"""
    <div class="slide"><div class="num">01 · THE VENTURE</div>
    <h2>{escape(d["name"])}</h2>
    <p>A {escape(str(d["type"]).lower())} business in {escape(str(d["location"]))}. Selling at {escape(money(d["price"]))} per sale to an expected
    {float(d["customers"]):,.0f} customers a month, with {escape(money_short(bm["fixed"]))} of monthly fixed costs and an investment of {escape(money_short(d["investment"]))}.</p>
    <div class="kpi-row">
      <div class="kpi"><span>Monthly revenue (base)</span><b>{escape(money_short(bm["revenue"]))}</b></div>
      <div class="kpi"><span>Contribution margin</span><b>{bm["margin"]:.0f}%</b></div>
      <div class="kpi"><span>Break-even customers</span><b>{bm["be_customers"]:,.0f}</b></div>
    </div></div>
    """)

    # Slide 2: crash safety
    v = verdict_data(d, r, rating)
    stars = f'<div class="stars">{stars_html(rating["stars"])}</div>' if rating else ""
    H(f"""
    <div class="slide"><div class="num">02 · CRASH SAFETY</div>
    <h2>{escape(rating["label"]) if rating else "Resilience"} · Verdict {v["head"]}</h2>
    {stars}
    <p>We simulated {r["runs"]:,} possible futures of the next {r["months"]} months with demand swings, downturns,
    rent shocks and surprise expenses.</p>
    <div class="kpi-row">
      <div class="kpi"><span>Survival share</span><b>{r["probability"]:.0f}%</b></div>
      <div class="kpi"><span>Chance of ending in profit</span><b>{r["profitability_probability"]:.0f}%</b></div>
      <div class="kpi"><span>Investment payback chance</span><b>{r["payback_probability"]:.0f}%</b></div>
      <div class="kpi"><span>Median ending cash</span><b>{escape(money_short(r["median_cash"]))}</b></div>
    </div></div>
    """)
    fan_chart(r, 280)

    # Slide 3: stress tests
    kp = "".join(
        f'<div class="kpi"><span>{s["icon"]} {escape(s["name"])}</span><b>{res["probability"]:.0f}%</b></div>'
        for s, res in scen
    )
    H(f"""
    <div class="slide"><div class="num">03 · STRESS TESTED</div>
    <h2>What happens when the world turns hostile</h2>
    <p>The same business, run through five harsher worlds. These are survival shares under each crash test.</p>
    <div class="kpi-row">{kp}</div></div>
    """)

    # Slide 4: biggest risk
    top_name, top_gain = removal[0]
    msg = (f"Removing {top_name.lower()} would lift survival by about {top_gain:.1f} points, so that is where "
           f"contingency planning goes first.") if top_gain > 0.05 else \
          "No single risk dominates: the outcome is driven by the base economics rather than by shocks."
    H(f"""
    <div class="slide"><div class="num">04 · BIGGEST THREAT</div>
    <h2>{escape(top_name) if top_gain > 0.05 else "Balanced risk profile"}</h2>
    <p>{escape(msg)}</p></div>
    """)
    tor = pd.DataFrame(removal, columns=["Risk", "Survival gain (pp)"])
    hbar(tor, "Risk", "Survival gain (pp)", alt.value(VIOLET), height=220, title="Survival gain if removed (pp)")

    # Slide 5: the ask
    wc = float(d["working_capital"])
    if need is None:
        ask_text = "Even a very large cash injection does not reach 85% survival, so the model itself needs work before raising."
        ask_kpis = ""
    else:
        gap = need - wc
        if gap > 0:
            ask_text = (f"To reach an 85% survival share, the simulation suggests working capital of {money_short(need)}, "
                        f"which is {money_short(gap)} more than today.")
        else:
            ask_text = "Current cash already supports an 85% survival share. Extra funding would simply build a larger buffer."
        ask_kpis = (f'<div class="kpi"><span>Working capital today</span><b>{escape(money_short(wc))}</b></div>'
                    f'<div class="kpi"><span>Needed for 85% survival</span><b>{escape(money_short(need))}</b></div>'
                    f'<div class="kpi"><span>Recommended raise</span><b>{escape(money_short(max(0.0, gap)))}</b></div>')
    H(f"""
    <div class="slide"><div class="num">05 · THE ASK</div>
    <h2>Funding sized by simulation, not by guesswork</h2>
    <p>{escape(ask_text)}</p>
    <div class="kpi-row">{ask_kpis}</div></div>
    """)
    st.caption("Slides are generated from your simulated assumptions. They are not guarantees of real-world results.")


CHAT_SUGGESTIONS = [
    "What is my survival chance?", "How many customers to break even?",
    "What if I raise price by 10%?", "How do competitors affect me?",
    "What is my capacity limit?", "What should I do first?",
]


def chatbot_answer(d, r, question):
    q = question.lower().strip()
    seed = r.get("seed") or DEFAULT_SEED
    bm = base_metrics(d)

    def has(*words):
        return any(re.search(r"\b" + w, q) for w in words)

    amount = re.search(r"(\d+(?:\.\d+)?)\s*(?:%|percent)", q)
    if amount:
        fields = [(("price",), "price", "selling price"),
                  (("customer", "demand", "sales"), "customers", "customer demand"),
                  (("rent",), "rent", "rent"),
                  (("salar", "wage"), "salary", "salaries"),
                  (("marketing",), "marketing", "marketing"),
                  (("working capital", "cash"), "working_capital", "working capital")]
        found = [f for f in fields if has(*f[0])]
        down = has("cut", "lower", "reduc", "decreas", "drop", "fall", "less", "los")
        up = has("rais", "increas", "grow", "more", "add", "hike", "up", "ris")
        if len(found) == 1 and up != down:
            _, key, label = found[0]
            pct = float(amount.group(1))
            factor = 1 - pct / 100 if down else 1 + pct / 100
            new = max(0.01 if key in ("price", "working_capital") else 0.0, float(d[key]) * factor)
            base, res = run_sim(d, seed), run_sim(d, seed, **{key: new})
            note = " This assumes customers do not react to the price change; use Pricing to include that." if key == "price" else ""
            return (f"If {label} goes **{'down' if down else 'up'} {pct:g}%**, survival moves from "
                    f"**{base['probability']:.1f}%** to **{res['probability']:.1f}%** and median ending cash from "
                    f"{money(base['median_cash'])} to {money(res['median_cash'])}.{note}")
        return ("I can test one change at a time. Try: *raise price by 10%*, *customers drop 20%* or *cut rent 15%*.")

    if has("compet", "rival"):
        p = float(d.get("competitor_probability_pct") or 0)
        if p == 0:
            return "No competitor activity is set. Add it in **Setup**, or see the Competitor attack test in **Stress Lab**."
        without = run_sim(d, seed, competitor_probability_pct=0)
        return (f"You assume a **{p:g}%** chance of a competitor move, taking {float(d['competitor_demand_loss_pct']):g}% "
                f"of customers with a {float(d['competitor_price_cut_pct']):g}% price cut. Survival is "
                f"**{r['probability']:.1f}%** with it and **{without['probability']:.1f}%** without it.")
    if has("capacity", "limit", "staff", "stock", "max"):
        limits = capacity_limits(d)
        if not limits:
            return "No capacity limits are set. Add maximum customers, staff or stock limits in **Setup**."
        cap, name = effective_capacity(d)
        lines = "\n".join(f"- {k}: {v:,.0f} customers a month" for k, v in limits.items())
        return (f"{lines}\n\nThe tightest is **{name}** at **{cap:,.0f}**. Expected demand is {float(d['customers']):,.0f}, "
                f"and capacity is hit in {r.get('capacity_hit_pct', 0):.0f}% of simulated months.")
    if has("break"):
        if bm["be_customers"] == float("inf"):
            return "Each sale does not cover its variable cost, so you cannot break even at these inputs."
        need = int(np.ceil(bm["be_customers"]))
        cap, name = effective_capacity(d)
        warn = f" That is above your {name.lower()} limit of {cap:,.0f}." if need > cap else ""
        return f"You need about **{need:,} customers a month** to break even; you expect {float(d['customers']):,.0f}.{warn}"
    if has("surviv", "chance", "fail", "success"):
        return (f"**{r['probability']:.1f}%** of {r['runs']:,} simulated futures never run out of cash over "
                f"{r['months']} months. This is a model result, not a real-world guarantee.")
    if has("profit", "revenue", "earn", "margin"):
        return (f"At base inputs: revenue {money(bm['revenue'])}, profit **{money(bm['profit'])}** a month, "
                f"contribution margin {bm['margin']:.0f}%.")
    if has("runway", "cash", "fund", "money", "capital"):
        run = f"At base burn your cash lasts **{bm['runway']:.1f} months**." if bm["runway"] else "You have no monthly burn at base inputs."
        return f"Working capital is {money(d['working_capital'])}. {run} Open **Funding** to size an extra raise."
    if has("risk", "threat", "danger"):
        gains = sorted(((n, run_sim(d, seed, **ov)["probability"] - r["probability"]) for n, ov in risk_removals()),
                       key=lambda t: t[1], reverse=True)
        if gains[0][1] <= 0.05:
            return "No single risk dominates. Your outcome is driven mainly by your base economics."
        return "Survival gained if each risk disappeared:\n" + "\n".join(f"- {n}: {g:+.1f} points" for n, g in gains[:3])
    if has("do", "improve", "action", "advice", "suggest", "help me", "fix"):
        acts = build_actions(d, r, safe_rating(d, r))[:3]
        return "Your top actions:\n" + "\n".join(f"{i}. **{a[1]}**: {a[2]}" for i, a in enumerate(acts, 1))
    return ("I can answer about **survival, break-even, profit, cash runway, risks, competitors, capacity limits** "
            "and next actions, or test a change such as *raise price by 10%*.")


AI_MODEL = "claude-sonnet-5-5"
AI_SESSION_LIMIT = 30


def get_api_key():
    try:
        return st.secrets["ANTHROPIC_API_KEY"]
    except Exception:
        return None


def ai_answer(d, r, question, history, api_key):
    bm = base_metrics(d)
    seed = r.get("seed") or DEFAULT_SEED
    cap, cap_name = effective_capacity(d)
    facts = {
        "inputs": d,
        "simulation": {k: r.get(k) for k in (
            "probability", "profitability_probability", "payback_probability", "median_cash",
            "median_revenue", "median_monthly_profit", "median_failure_month", "capacity_hit_pct")},
        "base_month": {k: (v if v is None or np.isfinite(v) else None) for k, v in bm.items()},
        "tightest_capacity_limit": None if cap_name is None else {"name": cap_name, "customers": cap},
        "stress_test_survival_pct": {
            s["name"]: run_sim(d, seed, **s["ov"])["probability"] for s in stress_scenarios(d)},
    }
    system = (
        "You are the advisor chatbot inside CRASHTEST AI, a startup stress-testing app. "
        "Answer any question the user asks, in the user's language, clearly and briefly. "
        "For questions about their business, use the figures in the JSON below (money is in INR) "
        "and never invent results the data does not contain. For general questions, answer from "
        "general knowledge and say when something may be out of date. Simulation results are not "
        "guarantees.\n\n" + json.dumps(facts, default=float)
    )
    messages = [{"role": role, "content": msg} for role, msg in history[-10:]]
    messages.append({"role": "user", "content": question})
    request = urllib.request.Request(
        "https://api.anthropic.com/v1/messages",
        data=json.dumps({"model": AI_MODEL, "max_tokens": 2000,
                         "system": system, "messages": messages}).encode("utf-8"),
        headers={"x-api-key": api_key, "anthropic-version": "2023-06-01",
                 "content-type": "application/json"},
    )
    with urllib.request.urlopen(request, timeout=60) as response:
        body = json.load(response)
    reply = "".join(b.get("text", "") for b in body.get("content", []) if b.get("type") == "text")
    if not reply:
        raise ValueError("empty reply")
    return reply


def get_reply(d, r, question, history):
    api_key = get_api_key()
    note = ""
    if api_key:
        used = st.session_state.get("ai_calls", 0)
        if used < AI_SESSION_LIMIT:
            st.session_state.ai_calls = used + 1
            try:
                return ai_answer(d, r, question, history, api_key)
            except urllib.error.HTTPError as exc:
                note = f"_AI service error {exc.code}; using the built-in advisor._\n\n"
            except (OSError, ValueError):
                note = "_AI service unavailable; using the built-in advisor._\n\n"
        else:
            note = "_AI question limit reached for this session; using the built-in advisor._\n\n"
    try:
        return note + chatbot_answer(d, r, question)
    except ValueError as exc:
        return note + f"I could not test that: {exc}"


def chat_panel(d, r, where):
    key = details_key(d)
    if st.session_state.get("chat_key") != key:
        st.session_state.chat_key = key
        st.session_state.chat_history = []

    asked = None
    cols = st.columns(3)
    for i, label in enumerate(CHAT_SUGGESTIONS):
        if cols[i % 3].button(label, key=f"{where}_s{i}", width="stretch"):
            asked = label
    with st.form(f"{where}_chat_form", clear_on_submit=True):
        typed = st.text_input("Your question", placeholder="Ask anything...", key=f"{where}_q")
        if st.form_submit_button("Ask", type="primary") and typed.strip():
            asked = typed.strip()
    if asked:
        with st.spinner("Thinking..."):
            reply = get_reply(d, r, asked, st.session_state.chat_history)
        st.session_state.chat_history += [("user", asked), ("assistant", reply)]
    history = st.session_state.chat_history
    for start in range(len(history) - 2, -1, -2):
        for role, message in history[start:start + 2]:
            with st.chat_message(role):
                st.markdown(message.replace("$", "\\$"))


def chatbot_page():
    d, r = st.session_state.details, st.session_state.results
    page_header("Advisor Chatbot")
    if not need_results(r):
        return
    chat_panel(d, r, "page")


# -------------------------- SIDEBAR & ROUTING --------------------------

def main():
    # Normalize session data created by older app versions.
    current_details = st.session_state.get("details")
    if not isinstance(current_details, dict):
        current_details = {}
    migrated_details = default_details()
    migrated_details.update(current_details)
    if not migrated_details.get("type"):
        migrated_details["type"] = current_details.get("category", "")
    st.session_state.details = migrated_details

    if not st.session_state.logged_in:
        auth_page()
        return

    # Refresh results created by an older simulation model.
    current_results = st.session_state.results
    if current_results and current_results.get("model_version") != MODEL_VERSION:
        details_ok, _msg = validate_business_details(st.session_state.details)
        if details_ok:
            with st.spinner("Updating business simulation model..."):
                st.session_state.results = simulate_business(st.session_state.details, seed=DEFAULT_SEED)
        else:
            st.session_state.results = None
            st.session_state.page_to_set = "Setup"
            st.session_state.legacy_notice = True
        save_workspace()

    # Apply requested navigation BEFORE creating the radio widget.
    pending = st.session_state.get("page_to_set")
    if pending in NAV_ITEMS:
        st.session_state.page_choice = pending
        st.session_state.page_to_set = None

    is_guest = st.session_state.get("user_id") is None

    with st.sidebar:
        H("""
        <div style="display:flex;align-items:center;gap:12px;margin:4px 0 20px 0">
          <div style="background:linear-gradient(135deg,#6B55E0,#8069F2);border-radius:12px;padding:10px;font-size:22px">📊</div>
          <div><div class="brand-title">CRASHTEST AI</div><div class="brand-sub">Business intelligence</div></div>
        </div>
        """)

        selected = st.radio(
            "Main menu",
            NAV_ITEMS,
            key="page_choice",
            format_func=lambda item: f"{NAV_ICONS.get(item, '•')}  {item}",
            label_visibility="collapsed"
        )

        st.divider()
        st.markdown('<div class="small-stat">Business profile</div>', unsafe_allow_html=True)
        st.write(f'🏢 {st.session_state.details.get("name") or "Unnamed startup"}')
        st.write(f'📁 {st.session_state.details.get("type") or "Category not selected"}')
        if st.session_state.results:
            st.write(f'🎯 Survival share: **{st.session_state.results["probability"]:.0f}%**')
        if is_guest:
            st.markdown('<span class="demo-badge">DEMO MODE · nothing is saved</span>', unsafe_allow_html=True)

        st.divider()
        if st.button("＋ Start new analysis", width="stretch"):
            st.session_state.details = default_details()
            st.session_state.results = None
            st.session_state.onboarding_step = 0
            st.session_state.page_to_set = "Setup"
            st.session_state.saved_scenarios = []
            st.session_state.action_done = {}
            st.session_state.pop("rescue_out", None)
            st.session_state.pop("what_if_result", None)
            save_workspace()
            st.rerun()

        if st.button("↻ Edit business profile", width="stretch"):
            st.session_state.onboarding_step = 0
            st.session_state.page_to_set = "Setup"
            st.rerun()

        st.divider()
        st.caption(f'Signed in: {st.session_state.email}')
        if st.button("Exit demo" if is_guest else "Log out", width="stretch"):
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.rerun()

    # Do not let analytics pages run against an empty or incomplete profile.
    profile_ok, _ = validate_business_details(st.session_state.details)
    if not profile_ok and selected != "Setup":
        if st.session_state.pop("legacy_notice", False):
            st.warning(
                "Your saved workspace was created with an older version of the app "
                "and is missing some inputs. Please complete the form below and "
                "re-run the assessment."
            )
        else:
            st.info("Complete the startup assessment form before opening the analysis pages.")
        onboarding_page()
        return

    pages = {
        "Overview": overview_page,
        "Setup": onboarding_page,
        "Pitch": pitch_page,
        "Analysis": business_analysis_page,
        "Simulation": simulation_page,
        "Risk": risk_analysis_page,
        "Stress Lab": stress_lab_page,
        "Heatmap": sensitivity_page,
        "Pricing": pricing_page,
        "Funding": funding_page,
        "Rescue Plan": rescue_plan_page,
        "Action Plan": action_plan_page,
        "What-if": what_if_page,
        "Compare": compare_page,
        "Break-even": break_even_page,
        "Reports": reports_page,
        "Chatbot": chatbot_page,
    }
    pages[selected]()


if __name__ == "__main__":
    main()
