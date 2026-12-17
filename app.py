"""
Indian Stocks Research — Grand Neon Edition (Streamlit App)
===========================================================
An institutional-grade, neon-obsidian equity research dashboard for 850+
Indian (NSE-listed) companies, built on yfinance. Responsive across desktop
and Android mobile screens.

Run locally:
    streamlit run app.py
"""

import html
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from difflib import get_close_matches

import yfinance as yf
from companies import COMPANIES, TICKER_TO_NAME, company_count
from categories import CATEGORIES, SECTOR_OF, category_of

# --------------------------------------------------------------------------
# Page config ('auto' keeps sidebar open on laptop, collapsed on mobile)
# --------------------------------------------------------------------------

st.set_page_config(
    page_title="Indian Stocks Research · Neon Terminal",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="auto",
)

# --------------------------------------------------------------------------
# Grand Neon-Obsidian Website UI (Desktop + Android Responsive)
# --------------------------------------------------------------------------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@500;600;700&family=Space+Grotesk:wght@600;700;800&display=swap');

:root {
    --bg-void: #050814;
    --bg-surface: rgba(13, 20, 38, 0.78);
    --bg-card: rgba(16, 24, 46, 0.72);
    --bg-card-hover: rgba(22, 33, 62, 0.88);
    --border-subtle: rgba(148, 163, 184, 0.16);
    --border-neon: rgba(0, 240, 255, 0.36);
    --neon-cyan: #00F0FF;
    --neon-violet: #9D4EDD;
    --neon-indigo: #6366F1;
    --neon-emerald: #00F5A0;
    --neon-rose: #FF3B6B;
    --neon-gold: #F5C542;
    --text-primary: #F8FAFC;
    --text-secondary: #94A3B8;
}

/* Force majestic obsidian canvas across light/dark browser preferences */
html, body, .stApp {
    background-color: var(--bg-void) !important;
    background-image:
        radial-gradient(900px 520px at 12% -10%, rgba(99, 102, 241, 0.16), transparent 60%),
        radial-gradient(800px 480px at 92% 4%, rgba(0, 240, 255, 0.12), transparent 55%),
        radial-gradient(700px 500px at 50% 105%, rgba(157, 78, 221, 0.12), transparent 60%) !important;
    background-attachment: fixed !important;
    color: var(--text-primary) !important;
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
}

/* Transparent top chrome */
header[data-testid="stHeader"] {
    background: rgba(5, 8, 20, 0.72) !important;
    backdrop-filter: blur(14px);
    -webkit-backdrop-filter: blur(14px);
    border-bottom: 1px solid rgba(0, 240, 255, 0.10);
}

/* Main container */
.block-container {
    padding-top: 1.4rem !important;
    padding-bottom: 3.5rem !important;
    max-width: 1320px !important;
}

/* Sidebar Grand Styling */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #070B1A 0%, #0A1024 55%, #070B18 100%) !important;
    border-right: 1px solid rgba(0, 240, 255, 0.15) !important;
}
section[data-testid="stSidebar"] .stMarkdown,
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] span,
section[data-testid="stSidebar"] label {
    color: #E2E8F0 !important;
}
.sidebar-brand {
    padding: 14px 16px;
    border-radius: 16px;
    background: linear-gradient(135deg, rgba(0, 240, 255, 0.10), rgba(157, 78, 221, 0.14));
    border: 1px solid rgba(0, 240, 255, 0.25);
    box-shadow: 0 0 24px rgba(0, 240, 255, 0.08);
    margin-bottom: 14px;
}
.sidebar-brand-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.25rem;
    font-weight: 800;
    letter-spacing: -0.02em;
    background: linear-gradient(90deg, #FFFFFF, #7DD3FC, #C4B5FD);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin: 0;
}
.sidebar-brand-sub {
    font-size: 0.76rem;
    color: #94A3B8;
    margin-top: 3px;
}

/* Headings & Text */
h1, h2, h3, h4 {
    font-family: 'Space Grotesk', sans-serif !important;
    color: #F8FAFC !important;
    letter-spacing: -0.02em;
}
p, li, label, .stCaption, [data-testid="stCaptionContainer"] {
    color: #CBD5E1;
}

/* =====================================================================
   GRAND ARCHITECTURAL HERO MONUMENT
   ===================================================================== */
.grand-hero {
    position: relative;
    overflow: hidden;
    border-radius: 24px;
    padding: 0;
    margin-bottom: 20px;
    background:
        radial-gradient(820px 380px at 88% -25%, rgba(0, 240, 255, 0.28), transparent 60%),
        radial-gradient(760px 420px at -8% 120%, rgba(157, 78, 221, 0.36), transparent 58%),
        radial-gradient(500px 260px at 48% 0%, rgba(245, 197, 66, 0.10), transparent 65%),
        linear-gradient(135deg, #060B19 0%, #0D1633 48%, #13113A 100%);
    border: 1px solid rgba(0, 240, 255, 0.28);
    box-shadow:
        0 0 0 1px rgba(157, 78, 221, 0.18) inset,
        0 28px 65px -20px rgba(0, 0, 0, 0.85),
        0 0 42px -12px rgba(0, 240, 255, 0.22);
}
.grand-hero::before {
    content: "";
    position: absolute;
    inset: 0;
    background-image:
        linear-gradient(rgba(0, 240, 255, 0.05) 1px, transparent 1px),
        linear-gradient(90deg, rgba(0, 240, 255, 0.05) 1px, transparent 1px);
    background-size: 36px 36px;
    mask-image: radial-gradient(ellipse at 70% 35%, #000 15%, transparent 75%);
    -webkit-mask-image: radial-gradient(ellipse at 70% 35%, #000 15%, transparent 75%);
    pointer-events: none;
}
.grand-hero-top-glow {
    height: 3px;
    width: 100%;
    background: linear-gradient(90deg, transparent 0%, #00F0FF 28%, #9D4EDD 55%, #F5C542 78%, transparent 100%);
    opacity: 0.9;
}
.grand-hero-body {
    position: relative;
    z-index: 2;
    padding: 34px 40px 26px;
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
    flex-wrap: wrap;
    gap: 22px;
}
.grand-hero-left {
    max-width: 720px;
}
.live-pill {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 5px 14px;
    border-radius: 999px;
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.10em;
    text-transform: uppercase;
    color: #00F0FF;
    background: rgba(0, 240, 255, 0.10);
    border: 1px solid rgba(0, 240, 255, 0.35);
    box-shadow: 0 0 18px rgba(0, 240, 255, 0.18);
    margin-bottom: 14px;
}
.live-dot {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: #00F5A0;
    box-shadow: 0 0 10px #00F5A0;
    animation: pulse-neon 2.2s infinite;
}
@keyframes pulse-neon {
    0%, 100% { opacity: 1; transform: scale(1); }
    50% { opacity: 0.45; transform: scale(1.3); }
}
.grand-hero h1 {
    margin: 0 0 10px 0 !important;
    font-family: 'Space Grotesk', sans-serif !important;
    font-size: 2.65rem !important;
    font-weight: 800 !important;
    line-height: 1.08 !important;
    letter-spacing: -0.035em !important;
    background: linear-gradient(95deg, #FFFFFF 0%, #E0F2FE 40%, #7DD3FC 72%, #D8B4FE 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}
.grand-hero p {
    margin: 0;
    font-size: 1.02rem;
    line-height: 1.58;
    color: #CBD5E1;
    max-width: 60ch;
}
.hero-stats {
    display: flex;
    gap: 12px;
    flex-wrap: wrap;
}
.hero-stat-pill {
    padding: 12px 16px;
    border-radius: 14px;
    background: rgba(5, 8, 20, 0.55);
    border: 1px solid rgba(255, 255, 255, 0.12);
    backdrop-filter: blur(12px);
    min-width: 118px;
}
.hero-stat-num {
    font-family: 'JetBrains Mono', monospace;
    font-size: 1.25rem;
    font-weight: 700;
    color: #FFFFFF;
}
.hero-stat-num.cyan { color: #00F0FF; text-shadow: 0 0 14px rgba(0, 240, 255, 0.45); }
.hero-stat-num.gold { color: #F5C542; text-shadow: 0 0 14px rgba(245, 197, 66, 0.35); }
.hero-stat-num.emerald { color: #00F5A0; text-shadow: 0 0 14px rgba(0, 245, 160, 0.35); }
.hero-stat-lbl {
    font-size: 0.70rem;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: #94A3B8;
    margin-top: 2px;
    font-weight: 600;
}

/* Infinite Neon Ticker Tape */
.neon-tape {
    position: relative;
    border-top: 1px solid rgba(0, 240, 255, 0.16);
    background: rgba(4, 7, 18, 0.65);
    padding: 9px 0;
    overflow: hidden;
    -webkit-mask-image: linear-gradient(to right, transparent, #000 5%, #000 95%, transparent);
    mask-image: linear-gradient(to right, transparent, #000 5%, #000 95%, transparent);
}
.neon-tape-track {
    display: inline-flex;
    white-space: nowrap;
    animation: neon-scroll 65s linear infinite;
    will-change: transform;
}
.neon-tape span {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.74rem;
    font-weight: 600;
    letter-spacing: 0.06em;
    color: rgba(148, 163, 184, 0.85);
    padding: 0 1rem;
}
.neon-tape b {
    color: #00F0FF;
    font-weight: 700;
}
@keyframes neon-scroll {
    from { transform: translateX(0); }
    to { transform: translateX(-50%); }
}
@media (prefers-reduced-motion: reduce) {
    .neon-tape-track, .live-dot { animation: none; }
}

/* =====================================================================
   COMPANY SPOTLIGHT HEADER CARD
   ===================================================================== */
.co-spotlight {
    position: relative;
    overflow: hidden;
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 18px;
    padding: 24px 28px;
    border-radius: 20px;
    background:
        radial-gradient(500px 200px at 100% 0%, rgba(0, 240, 255, 0.14), transparent 65%),
        radial-gradient(450px 220px at 0% 100%, rgba(157, 78, 221, 0.16), transparent 65%),
        rgba(13, 20, 40, 0.82);
    border: 1px solid rgba(0, 240, 255, 0.25);
    box-shadow: 0 18px 42px -18px rgba(0, 0, 0, 0.75), 0 0 28px -12px rgba(0, 240, 255, 0.20);
    backdrop-filter: blur(16px);
    margin-bottom: 16px;
}
.co-spotlight::before {
    content: "";
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 2px;
    background: linear-gradient(90deg, #00F0FF, #9D4EDD, #F5C542);
}
.co-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.85rem;
    font-weight: 800;
    letter-spacing: -0.025em;
    color: #FFFFFF;
    margin: 0 0 10px 0;
    line-height: 1.15;
}
.co-chips {
    display: flex;
    flex-wrap: wrap;
    gap: 7px;
}
.chip {
    display: inline-flex;
    align-items: center;
    padding: 4px 12px;
    border-radius: 999px;
    font-size: 0.76rem;
    font-weight: 600;
    background: rgba(99, 102, 241, 0.15);
    color: #C7D2FE;
    border: 1px solid rgba(129, 140, 248, 0.30);
}
.chip.ticker {
    font-family: 'JetBrains Mono', monospace;
    background: rgba(0, 240, 255, 0.14);
    color: #00F0FF;
    border-color: rgba(0, 240, 255, 0.42);
    box-shadow: 0 0 14px rgba(0, 240, 255, 0.16);
}
.chip.gold {
    background: rgba(245, 197, 66, 0.12);
    color: #FDE047;
    border-color: rgba(245, 197, 66, 0.34);
}
.price-box {
    text-align: right;
}
.price-lbl {
    font-size: 0.70rem;
    text-transform: uppercase;
    letter-spacing: 0.10em;
    color: #94A3B8;
    font-weight: 700;
}
.price-val {
    font-family: 'JetBrains Mono', monospace;
    font-size: 2.15rem;
    font-weight: 700;
    color: #FFFFFF;
    line-height: 1.15;
    text-shadow: 0 0 22px rgba(255, 255, 255, 0.18);
}
.price-delta {
    display: inline-block;
    margin-top: 6px;
    padding: 4px 12px;
    border-radius: 999px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.82rem;
    font-weight: 700;
}
.delta-up {
    background: rgba(0, 245, 160, 0.14);
    color: #00F5A0;
    border: 1px solid rgba(0, 245, 160, 0.36);
    box-shadow: 0 0 16px rgba(0, 245, 160, 0.18);
}
.delta-down {
    background: rgba(255, 59, 107, 0.14);
    color: #FF3B6B;
    border: 1px solid rgba(255, 59, 107, 0.36);
    box-shadow: 0 0 16px rgba(255, 59, 107, 0.18);
}

/* =====================================================================
   LUMINOUS 5-CARD KPI STRIP (5-col Laptop -> 3-col Tablet -> 2-col Android)
   ===================================================================== */
.kpi-strip {
    display: grid;
    grid-template-columns: repeat(5, minmax(0, 1fr));
    gap: 14px;
    margin-bottom: 22px;
}
.kpi-card {
    position: relative;
    overflow: hidden;
    padding: 16px 18px;
    border-radius: 16px;
    background: var(--bg-card);
    border: 1px solid var(--border-subtle);
    backdrop-filter: blur(14px);
    box-shadow: 0 10px 26px -14px rgba(0, 0, 0, 0.7);
    transition: transform 0.2s ease, border-color 0.2s ease, box-shadow 0.2s ease;
}
.kpi-card::before {
    content: "";
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 2px;
    background: var(--accent, #00F0FF);
    opacity: 0.75;
}
.kpi-card:hover {
    transform: translateY(-3px);
    background: var(--bg-card-hover);
    border-color: rgba(0, 240, 255, 0.35);
    box-shadow: 0 16px 34px -14px rgba(0, 0, 0, 0.85), 0 0 22px -8px rgba(0, 240, 255, 0.22);
}
.kpi-lbl {
    font-size: 0.70rem;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: #94A3B8;
    font-weight: 700;
    margin-bottom: 6px;
}
.kpi-val {
    font-family: 'JetBrains Mono', monospace;
    font-size: 1.32rem;
    font-weight: 700;
    color: #FFFFFF;
    line-height: 1.2;
}
.kpi-sub {
    font-size: 0.75rem;
    color: #94A3B8;
    margin-top: 5px;
}
.range-bar {
    height: 5px;
    width: 100%;
    border-radius: 999px;
    background: rgba(148, 163, 184, 0.22);
    margin-top: 8px;
    position: relative;
    overflow: hidden;
}
.range-fill {
    height: 100%;
    border-radius: 999px;
    background: linear-gradient(90deg, #9D4EDD, #00F0FF, #00F5A0);
    box-shadow: 0 0 10px rgba(0, 240, 255, 0.6);
}

/* =====================================================================
   GLASSMORPHIC CONTAINERS, INPUTS, BUTTONS & TABS
   ===================================================================== */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background: var(--bg-card) !important;
    border: 1px solid rgba(148, 163, 184, 0.18) !important;
    border-radius: 18px !important;
    backdrop-filter: blur(12px);
    box-shadow: 0 12px 30px -16px rgba(0, 0, 0, 0.7);
}

/* Inputs & Selectboxes */
div[data-baseweb="input"] > div,
div[data-baseweb="select"] > div {
    background-color: rgba(11, 17, 34, 0.90) !important;
    border: 1px solid rgba(0, 240, 255, 0.22) !important;
    border-radius: 12px !important;
    color: #F8FAFC !important;
}
div[data-baseweb="input"] > div:focus-within,
div[data-baseweb="select"] > div:focus-within {
    border-color: #00F0FF !important;
    box-shadow: 0 0 0 2px rgba(0, 240, 255, 0.20) !important;
}
input, textarea {
    color: #F8FAFC !important;
}

/* Primary Neon Gradient Buttons */
button[kind="primary"] {
    background: linear-gradient(135deg, #00C6FF 0%, #6366F1 55%, #9D4EDD 100%) !important;
    color: #FFFFFF !important;
    border: 1px solid rgba(255, 255, 255, 0.18) !important;
    border-radius: 12px !important;
    font-weight: 700 !important;
    letter-spacing: 0.02em;
    box-shadow: 0 8px 24px -6px rgba(0, 198, 255, 0.45) !important;
    transition: transform 0.15s ease, box-shadow 0.15s ease !important;
}
button[kind="primary"]:hover {
    transform: translateY(-1px);
    box-shadow: 0 12px 30px -4px rgba(0, 240, 255, 0.62) !important;
}

/* Secondary Quick-Pick & Action Buttons */
button[kind="secondary"] {
    background: rgba(15, 23, 46, 0.78) !important;
    color: #E2E8F0 !important;
    border: 1px solid rgba(148, 163, 184, 0.22) !important;
    border-radius: 999px !important;
    font-weight: 600 !important;
    transition: all 0.18s ease !important;
}
button[kind="secondary"]:hover {
    border-color: #00F0FF !important;
    color: #00F0FF !important;
    background: rgba(0, 240, 255, 0.09) !important;
    box-shadow: 0 0 16px rgba(0, 240, 255, 0.22) !important;
}

/* Neon Pill Tabs */
.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
    background: rgba(10, 15, 32, 0.65);
    padding: 6px;
    border-radius: 16px;
    border: 1px solid rgba(148, 163, 184, 0.15);
    margin-bottom: 14px;
}
.stTabs [data-baseweb="tab"] {
    border-radius: 11px !important;
    padding: 8px 16px !important;
    font-weight: 600 !important;
    font-size: 0.88rem !important;
    color: #94A3B8 !important;
    background: transparent !important;
    border: 1px solid transparent !important;
    transition: all 0.18s ease;
}
.stTabs [data-baseweb="tab"]:hover {
    color: #F8FAFC !important;
    background: rgba(255, 255, 255, 0.05) !important;
}
.stTabs [aria-selected="true"] {
    color: #00F0FF !important;
    background: linear-gradient(135deg, rgba(0, 240, 255, 0.14), rgba(157, 78, 221, 0.16)) !important;
    border: 1px solid rgba(0, 240, 255, 0.40) !important;
    box-shadow: 0 0 18px rgba(0, 240, 255, 0.18) !important;
}
.stTabs [data-baseweb="tab-highlight"] {
    display: none !important;
}

/* Metrics */
div[data-testid="stMetric"] {
    background: rgba(13, 20, 40, 0.68);
    border: 1px solid rgba(148, 163, 184, 0.16);
    border-radius: 14px;
    padding: 12px 16px;
}
div[data-testid="stMetricLabel"] p {
    color: #94A3B8 !important;
    font-size: 0.78rem !important;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    font-weight: 600 !important;
}
div[data-testid="stMetricValue"] {
    font-family: 'JetBrains Mono', monospace !important;
    color: #FFFFFF !important;
}

/* DataFrames & Expanders */
div[data-testid="stExpander"] {
    background: rgba(13, 20, 40, 0.62) !important;
    border: 1px solid rgba(148, 163, 184, 0.18) !important;
    border-radius: 14px !important;
}
.stDataFrame {
    border-radius: 14px;
    overflow: hidden;
    border: 1px solid rgba(148, 163, 184, 0.18);
}

/* Empty Landing Feature Grid */
.feature-grid {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 14px;
    margin-top: 14px;
}
.feature-card {
    padding: 20px 22px;
    border-radius: 18px;
    background: var(--bg-card);
    border: 1px solid rgba(148, 163, 184, 0.16);
    backdrop-filter: blur(12px);
}
.feature-icon {
    font-size: 1.5rem;
    margin-bottom: 8px;
}
.feature-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.05rem;
    font-weight: 700;
    color: #FFFFFF;
    margin-bottom: 6px;
}
.feature-desc {
    font-size: 0.86rem;
    color: #94A3B8;
    line-height: 1.5;
}

/* Grand Footer */
.grand-footer {
    margin-top: 28px;
    padding: 18px 24px;
    border-radius: 16px;
    background: rgba(10, 15, 32, 0.70);
    border: 1px solid rgba(0, 240, 255, 0.14);
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 10px;
    font-size: 0.80rem;
    color: #94A3B8;
}
.grand-footer a {
    color: #00F0FF !important;
    text-decoration: none;
}

/* =====================================================================
   TABLET & ANDROID MOBILE RESPONSIVENESS
   ===================================================================== */
@media (max-width: 980px) {
    .kpi-strip { grid-template-columns: repeat(3, minmax(0, 1fr)); }
    .feature-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}

@media (max-width: 768px) {
    .block-container {
        padding-top: 0.8rem !important;
        padding-left: 0.8rem !important;
        padding-right: 0.8rem !important;
    }

    .grand-hero { border-radius: 18px; margin-bottom: 14px; }
    .grand-hero-body { padding: 20px 18px 16px; gap: 14px; }
    .grand-hero h1 { font-size: 1.55rem !important; }
    .grand-hero p { font-size: 0.86rem; }
    .hero-stats { width: 100%; display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 8px; }
    .hero-stat-pill { min-width: 0; padding: 9px 10px; text-align: center; }
    .hero-stat-num { font-size: 1.02rem; }
    .hero-stat-lbl { font-size: 0.62rem; }

    .co-spotlight { padding: 16px 16px; border-radius: 16px; }
    .co-title { font-size: 1.35rem; }
    .price-box { text-align: left; width: 100%; display: flex; align-items: baseline; gap: 10px; flex-wrap: wrap; }
    .price-val { font-size: 1.55rem; }

    /* 2-Column KPI Grid on Android */
    .kpi-strip { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 9px; }
    .kpi-card { padding: 12px 13px; border-radius: 13px; }
    .kpi-val { font-size: 1.12rem; }

    /* 1-Column Feature Cards on Android */
    .feature-grid { grid-template-columns: 1fr; gap: 10px; }

    /* 4x2 Grid for Quick-Pick Chips on Android */
    div[data-testid="stHorizontalBlock"]:has(button[kind="secondary"]) {
        display: grid !important;
        grid-template-columns: repeat(4, minmax(0, 1fr)) !important;
        gap: 6px !important;
    }
    div[data-testid="stHorizontalBlock"]:has(button[kind="secondary"]) > div[data-testid="column"] {
        width: 100% !important;
        min-width: 0 !important;
    }
    div[data-testid="stHorizontalBlock"]:has(button[kind="secondary"]) button {
        padding: 0.35rem 0.2rem !important;
        font-size: 0.72rem !important;
        min-height: 38px !important;
    }

    /* Prevent Android Chrome auto-zoom on input focus & enlarge tap targets */
    input[type="text"] { font-size: 16px !important; min-height: 44px; }
    button[kind="primary"] { min-height: 46px !important; font-size: 0.95rem !important; }

    /* Smooth horizontal swipe for both main tabs and sub-tabs */
    .stTabs [data-baseweb="tab-list"] {
        overflow-x: auto;
        flex-wrap: nowrap;
        scrollbar-width: none;
        -webkit-overflow-scrolling: touch;
        padding: 5px;
    }
    .stTabs [data-baseweb="tab-list"]::-webkit-scrollbar { display: none; }
    .stTabs [data-baseweb="tab"] { white-space: nowrap; font-size: 0.82rem !important; padding: 7px 12px !important; }
}
</style>
""", unsafe_allow_html=True)

# --------------------------------------------------------------------------
# Session state
# --------------------------------------------------------------------------

if "watchlist" not in st.session_state:
    st.session_state.watchlist = []

if "selected_ticker" not in st.session_state:
    st.session_state.selected_ticker = None
    st.session_state.selected_name = None


# --------------------------------------------------------------------------
# Data fetching (cached to be gentle on Yahoo Finance & keep app snappy)
# --------------------------------------------------------------------------

@st.cache_data(ttl=900, show_spinner=False)
def get_info(ticker: str):
    t = yf.Ticker(ticker)
    try:
        info = t.info
    except Exception:
        return None
    if not info or len(info) < 3:
        return None
    return info


@st.cache_data(ttl=900, show_spinner=False)
def get_history(ticker: str, period: str = "1y"):
    t = yf.Ticker(ticker)
    try:
        hist = t.history(period=period)
    except Exception:
        return pd.DataFrame()
    return hist


@st.cache_data(ttl=3600, show_spinner=False)
def get_financials(ticker: str):
    t = yf.Ticker(ticker)
    out = {}
    for attr, key in [
        ("financials", "income_annual"),
        ("quarterly_financials", "income_quarterly"),
        ("balance_sheet", "balance_annual"),
        ("quarterly_balance_sheet", "balance_quarterly"),
        ("cashflow", "cashflow_annual"),
        ("quarterly_cashflow", "cashflow_quarterly"),
    ]:
        try:
            out[key] = getattr(t, attr)
        except Exception:
            out[key] = pd.DataFrame()
    return out


@st.cache_data(ttl=3600, show_spinner=False)
def get_holders(ticker: str):
    t = yf.Ticker(ticker)
    out = {}
    try:
        out["major"] = t.major_holders
    except Exception:
        out["major"] = None
    try:
        out["institutional"] = t.institutional_holders
    except Exception:
        out["institutional"] = None
    try:
        out["mutualfund"] = t.mutualfund_holders
    except Exception:
        out["mutualfund"] = None
    return out


@st.cache_data(ttl=900, show_spinner=False)
def get_news(ticker: str):
    t = yf.Ticker(ticker)
    try:
        return t.news or []
    except Exception:
        return []


@st.cache_data(ttl=3600, show_spinner=False)
def get_analyst_data(ticker: str):
    """Analyst price targets, recommendations, and revisions."""
    t = yf.Ticker(ticker)
    out = {}
    for attr, key in [
        ("analyst_price_targets", "price_targets"),
        ("recommendations", "recommendations"),
        ("recommendations_summary", "rec_summary"),
        ("upgrades_downgrades", "upgrades_downgrades"),
        ("growth_estimates", "growth_estimates"),
        ("eps_trend", "eps_trend"),
        ("revenue_estimate", "revenue_estimate"),
    ]:
        try:
            out[key] = getattr(t, attr)
        except Exception:
            out[key] = None
    return out


@st.cache_data(ttl=3600, show_spinner=False)
def get_earnings_data(ticker: str):
    t = yf.Ticker(ticker)
    out = {}
    for attr, key in [
        ("earnings_dates", "earnings_dates"),
        ("earnings_history", "earnings_history"),
        ("calendar", "calendar"),
    ]:
        try:
            out[key] = getattr(t, attr)
        except Exception:
            out[key] = None
    return out


@st.cache_data(ttl=3600, show_spinner=False)
def get_corp_actions(ticker: str):
    t = yf.Ticker(ticker)
    out = {}
    try:
        out["dividends"] = t.dividends
    except Exception:
        out["dividends"] = pd.Series(dtype=float)
    try:
        out["splits"] = t.splits
    except Exception:
        out["splits"] = pd.Series(dtype=float)
    return out


@st.cache_data(ttl=3600, show_spinner=False)
def get_insider_data(ticker: str):
    t = yf.Ticker(ticker)
    out = {}
    for attr, key in [
        ("insider_transactions", "transactions"),
        ("insider_purchases", "purchases"),
        ("insider_roster_holders", "roster"),
    ]:
        try:
            out[key] = getattr(t, attr)
        except Exception:
            out[key] = None
    return out


@st.cache_data(ttl=3600, show_spinner=False)
def get_isin(ticker: str):
    t = yf.Ticker(ticker)
    try:
        return t.isin
    except Exception:
        return None


# --------------------------------------------------------------------------
# Robustness layer: backfill missing `.info` values from raw statements
# --------------------------------------------------------------------------

def _row(df: pd.DataFrame, *names):
    """Return the most recent value of the first matching row name in df."""
    if df is None or df.empty:
        return None
    for name in names:
        if name in df.index:
            series = df.loc[name].dropna()
            if not series.empty:
                return float(series.iloc[0])
    return None


def normalize_dividend_yield(raw_value):
    if raw_value is None:
        return None
    try:
        v = float(raw_value)
    except (TypeError, ValueError):
        return None
    return v / 100


def lightweight_backfill(info: dict) -> dict:
    if info is None:
        return None
    out = dict(info)
    out["dividendYield"] = normalize_dividend_yield(out.get("dividendYield"))
    return out


def derive_missing_metrics(info: dict, fin: dict) -> dict:
    out = dict(info) if info else {}

    income = fin.get("income_annual")
    balance = fin.get("balance_annual")
    cashflow = fin.get("cashflow_annual")

    out["dividendYield"] = normalize_dividend_yield(out.get("dividendYield"))

    if out.get("freeCashflow") is None:
        fcf = _row(cashflow, "Free Cash Flow")
        if fcf is None:
            ocf = _row(cashflow, "Operating Cash Flow", "Total Cash From Operating Activities")
            capex = _row(cashflow, "Capital Expenditure", "Capital Expenditures")
            if ocf is not None and capex is not None:
                fcf = ocf + capex if capex < 0 else ocf - capex
        if fcf is not None:
            out["freeCashflow"] = fcf

    if out.get("totalDebt") is None:
        td = _row(balance, "Total Debt")
        if td is None:
            std = _row(balance, "Current Debt", "Short Long Term Debt") or 0
            ltd = _row(balance, "Long Term Debt") or 0
            if std or ltd:
                td = std + ltd
        if td is not None:
            out["totalDebt"] = td

    if out.get("totalCash") is None:
        tc = _row(balance, "Cash And Cash Equivalents", "Cash Cash Equivalents And Short Term Investments")
        if tc is not None:
            out["totalCash"] = tc

    if out.get("returnOnEquity") is None:
        net_income = _row(income, "Net Income", "Net Income Common Stockholders")
        equity = _row(balance, "Stockholders Equity", "Common Stock Equity", "Total Equity Gross Minority Interest")
        if net_income is not None and equity:
            out["returnOnEquity"] = net_income / equity

    if out.get("returnOnAssets") is None:
        net_income = _row(income, "Net Income", "Net Income Common Stockholders")
        total_assets = _row(balance, "Total Assets")
        if net_income is not None and total_assets:
            out["returnOnAssets"] = net_income / total_assets

    if out.get("currentRatio") is None:
        ca = _row(balance, "Current Assets", "Total Current Assets")
        cl = _row(balance, "Current Liabilities", "Total Current Liabilities")
        if ca is not None and cl:
            out["currentRatio"] = ca / cl

    de = out.get("debtToEquity")
    if de is None:
        td = out.get("totalDebt")
        equity = _row(balance, "Stockholders Equity", "Common Stock Equity", "Total Equity Gross Minority Interest")
        if td is not None and equity:
            out["debtToEquity"] = (td / equity) * 100
    elif de is not None and de < 5 and out.get("totalDebt") and balance is not None:
        equity = _row(balance, "Stockholders Equity", "Common Stock Equity", "Total Equity Gross Minority Interest")
        if equity:
            implied_pct = (out["totalDebt"] / equity) * 100
            if abs(implied_pct - de) > abs(implied_pct - de * 100):
                out["debtToEquity"] = de * 100

    if out.get("profitMargins") is None:
        net_income = _row(income, "Net Income", "Net Income Common Stockholders")
        revenue = _row(income, "Total Revenue")
        if net_income is not None and revenue:
            out["profitMargins"] = net_income / revenue

    return out


# --------------------------------------------------------------------------
# Technical indicators & valuation logic
# --------------------------------------------------------------------------

def add_technical_indicators(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty or "Close" not in df.columns:
        return df
    out = df.copy()
    close = out["Close"]

    out["SMA20"] = close.rolling(20).mean()
    out["SMA50"] = close.rolling(50).mean()
    out["SMA200"] = close.rolling(200).mean()
    out["EMA20"] = close.ewm(span=20, adjust=False).mean()

    mid = close.rolling(20).mean()
    std = close.rolling(20).std()
    out["BB_upper"] = mid + 2 * std
    out["BB_lower"] = mid - 2 * std
    out["BB_mid"] = mid

    delta = close.diff()
    gain = delta.where(delta > 0, 0.0)
    loss = -delta.where(delta < 0, 0.0)
    avg_gain = gain.rolling(14).mean()
    avg_loss = loss.rolling(14).mean()
    rs = avg_gain / avg_loss.replace(0, np.nan)
    out["RSI14"] = 100 - (100 / (1 + rs))

    ema12 = close.ewm(span=12, adjust=False).mean()
    ema26 = close.ewm(span=26, adjust=False).mean()
    out["MACD"] = ema12 - ema26
    out["MACD_signal"] = out["MACD"].ewm(span=9, adjust=False).mean()
    out["MACD_hist"] = out["MACD"] - out["MACD_signal"]

    return out


def compute_health_score(info: dict) -> dict:
    scores = {}
    notes = {}

    npm = info.get("profitMargins")
    roe = info.get("returnOnEquity")
    prof_score = 0
    if npm is not None:
        prof_score += min(max(npm * 100, 0), 15) / 15 * 12.5
    if roe is not None:
        prof_score += min(max(roe * 100, 0), 25) / 25 * 12.5
    scores["Profitability"] = round(prof_score, 1)
    notes["Profitability"] = f"Net margin {fmt_pct(npm)}, ROE {fmt_pct(roe)}"

    de = info.get("debtToEquity")
    curr = info.get("currentRatio")
    bs_score = 0
    if de is not None:
        bs_score += max(0, (200 - min(de, 200)) / 200) * 12.5
    if curr is not None:
        bs_score += min(curr, 2) / 2 * 12.5
    scores["Balance Sheet"] = round(bs_score, 1)
    de_display = f"{de:.1f}" if de is not None else "N/A"
    curr_display = f"{curr:.2f}" if curr is not None else "N/A"
    notes["Balance Sheet"] = f"Debt/Equity {de_display}, Current Ratio {curr_display}"

    rev_g = info.get("revenueGrowth")
    earn_g = info.get("earningsGrowth")
    growth_score = 0
    if rev_g is not None:
        growth_score += min(max(rev_g * 100, -10), 25) / 25 * 12.5 if rev_g > 0 else 0
    if earn_g is not None:
        growth_score += min(max(earn_g * 100, -10), 25) / 25 * 12.5 if earn_g > 0 else 0
    scores["Growth"] = round(growth_score, 1)
    notes["Growth"] = f"Revenue growth {fmt_pct(rev_g)}, Earnings growth {fmt_pct(earn_g)}"

    pe = info.get("trailingPE")
    pb = info.get("priceToBook")
    val_score = 0
    if pe is not None and pe > 0:
        val_score += max(0, (40 - min(pe, 40)) / 40) * 12.5
    if pb is not None and pb > 0:
        val_score += max(0, (10 - min(pb, 10)) / 10) * 12.5
    scores["Valuation"] = round(val_score, 1)
    pe_display = f"{pe:.1f}" if pe is not None else "N/A"
    pb_display = f"{pb:.2f}" if pb is not None else "N/A"
    notes["Valuation"] = f"P/E {pe_display}, P/B {pb_display}"

    total = round(sum(scores.values()), 1)
    return {"total": total, "breakdown": scores, "notes": notes}


def simple_dcf(info: dict, years: int = 5, growth_rate: float = None,
               terminal_growth: float = 0.04, discount_rate: float = 0.11):
    fcf = info.get("freeCashflow")
    shares = info.get("sharesOutstanding")
    if not fcf or not shares or fcf <= 0:
        return None

    if growth_rate is None:
        rg = info.get("revenueGrowth")
        growth_rate = min(max(rg, 0.02), 0.20) if rg else 0.08

    if discount_rate <= terminal_growth:
        discount_rate = terminal_growth + 0.01

    projected = []
    cash_flow = fcf
    for year in range(1, years + 1):
        cash_flow = cash_flow * (1 + growth_rate)
        pv = cash_flow / ((1 + discount_rate) ** year)
        projected.append({"year": year, "fcf": cash_flow, "pv": pv})

    terminal_value = (projected[-1]["fcf"] * (1 + terminal_growth)) / (discount_rate - terminal_growth)
    pv_terminal = terminal_value / ((1 + discount_rate) ** years)

    enterprise_value = sum(p["pv"] for p in projected) + pv_terminal
    total_debt = info.get("totalDebt") or 0
    total_cash = info.get("totalCash") or 0
    equity_value = enterprise_value - total_debt + total_cash
    intrinsic_value_per_share = equity_value / shares

    return {
        "projected": projected,
        "terminal_value": terminal_value,
        "pv_terminal": pv_terminal,
        "enterprise_value": enterprise_value,
        "equity_value": equity_value,
        "intrinsic_value_per_share": intrinsic_value_per_share,
        "growth_rate": growth_rate,
        "discount_rate": discount_rate,
        "terminal_growth": terminal_growth,
        "current_price": info.get("currentPrice"),
    }


# --------------------------------------------------------------------------
# Formatting & Grand Neon UI Helpers
# --------------------------------------------------------------------------

NEON_SEQ = ["#00F0FF", "#9D4EDD", "#00F5A0", "#F5C542", "#FF3B6B", "#38BDF8", "#A78BFA"]


def fmt_crore(value, currency="₹"):
    if value is None:
        return "N/A"
    try:
        value = float(value)
    except (TypeError, ValueError):
        return "N/A"
    crore = value / 1e7
    if abs(crore) >= 1e5:
        return f"{currency}{crore/1e5:,.2f} Lakh Cr"
    return f"{currency}{crore:,.0f} Cr"


def fmt_pct(value):
    if value is None:
        return "N/A"
    try:
        return f"{float(value) * 100:.2f}%"
    except (TypeError, ValueError):
        return "N/A"


def fmt_num(value):
    if value is None:
        return "N/A"
    try:
        value = float(value)
    except (TypeError, ValueError):
        return "N/A"
    if abs(value) >= 1e7:
        return f"{value/1e7:,.2f} Cr"
    if abs(value) >= 1e5:
        return f"{value/1e5:,.2f} Lakh"
    return f"{value:,.2f}"


def safe(d, key, default="N/A"):
    if d is None:
        return default
    v = d.get(key, default)
    return default if v is None else v


def kpi_card(label: str, value: str, sub: str = "", accent: str = "#00F0FF", range_pct: float = None) -> str:
    sub_html = f'<div class="kpi-sub">{html.escape(sub)}</div>' if sub else ""
    bar_html = ""
    if range_pct is not None:
        clamped = max(0.0, min(100.0, range_pct))
        bar_html = f'<div class="range-bar"><div class="range-fill" style="width:{clamped:.1f}%"></div></div>'
    return (
        f'<div class="kpi-card" style="--accent:{accent}">'
        f'<div class="kpi-lbl">{html.escape(label)}</div>'
        f'<div class="kpi-val">{html.escape(str(value))}</div>'
        f'{sub_html}{bar_html}</div>'
    )


def style_plotly(fig, height: int = 380):
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(8, 13, 28, 0.52)",
        height=height,
        font=dict(family="Inter, sans-serif", size=12, color="#CBD5E1"),
        hovermode="x unified",
        hoverlabel=dict(
            bgcolor="#0B1124",
            bordercolor="#00F0FF",
            font=dict(family="JetBrains Mono, monospace", size=12, color="#F8FAFC"),
        ),
    )
    fig.update_xaxes(showgrid=False, linecolor="rgba(148,163,184,0.22)", tickfont=dict(color="#94A3B8"))
    fig.update_yaxes(gridcolor="rgba(0, 240, 255, 0.08)", zerolinecolor="rgba(148,163,184,0.22)", tickfont=dict(color="#94A3B8"))
    return fig


# --------------------------------------------------------------------------
# Ticker resolution
# --------------------------------------------------------------------------

def resolve_query(query: str):
    q = query.strip()
    if not q:
        return []
    q_upper = q.upper()

    for candidate in (q_upper, q_upper + ".NS", q_upper + ".BO"):
        if candidate in TICKER_TO_NAME:
            return [(TICKER_TO_NAME[candidate], candidate)]
    if q_upper.endswith(".NS") or q_upper.endswith(".BO"):
        return [(TICKER_TO_NAME.get(q_upper, q_upper), q_upper)]

    for name, ticker in COMPANIES.items():
        if name.lower() == q.lower():
            return [(name, ticker)]

    substr = [(name, t) for name, t in COMPANIES.items() if q.lower() in name.lower()]
    if substr:
        return sorted(substr)[:25]

    close = get_close_matches(q, COMPANIES.keys(), n=10, cutoff=0.5)
    return [(name, COMPANIES[name]) for name in close]


def select_stock(ticker: str):
    st.session_state.selected_ticker = ticker
    st.session_state.selected_name = TICKER_TO_NAME.get(ticker, ticker)


# --------------------------------------------------------------------------
# Sidebar — Command Navigator
# --------------------------------------------------------------------------

st.sidebar.markdown(f"""
<div class="sidebar-brand">
    <div class="sidebar-brand-title">⚡ NSE NEON TERMINAL</div>
    <div class="sidebar-brand-sub">{company_count()} listed equities · Live Yahoo feed</div>
</div>
""", unsafe_allow_html=True)

search_query = st.sidebar.text_input(
    "Search company or ticker",
    placeholder="e.g. Reliance, TCS.NS, HDFC Bank",
)

candidates = resolve_query(search_query) if search_query else []

if candidates:
    if len(candidates) == 1:
        name, ticker = candidates[0]
        st.session_state.selected_name = name
        st.session_state.selected_ticker = ticker
    else:
        labels = [f"{n}  ({t})" for n, t in candidates]
        pick = st.sidebar.selectbox("Multiple matches — pick one:", labels)
        idx = labels.index(pick)
        st.session_state.selected_name, st.session_state.selected_ticker = candidates[idx]
elif search_query:
    st.sidebar.warning("No match found. Try a different name or ticker.")

st.sidebar.divider()

with st.sidebar.expander("Browse by name (A–Z)"):
    all_names = sorted(COMPANIES.keys())
    browse_pick = st.selectbox("All companies", ["—"] + all_names, label_visibility="collapsed", key="browse_name")
    if browse_pick != "—":
        st.session_state.selected_name = browse_pick
        st.session_state.selected_ticker = COMPANIES[browse_pick]

with st.sidebar.expander("Browse by category"):
    cat_options = sorted(CATEGORIES.keys(), key=lambda c: (-len(CATEGORIES[c]), c))
    cat_pick = st.selectbox(
        "Category", ["—"] + [f"{c} ({len(CATEGORIES[c])})" for c in cat_options],
        label_visibility="collapsed", key="browse_cat_select",
    )
    if cat_pick != "—":
        chosen_cat = cat_options[[f"{c} ({len(CATEGORIES[c])})" for c in cat_options].index(cat_pick)]
        cat_companies = sorted(CATEGORIES[chosen_cat])
        cat_company_pick = st.selectbox(
            f"Company in {chosen_cat}", ["—"] + [f"{n}  ({t})" for n, t in cat_companies],
            key="browse_cat_company",
        )
        if cat_company_pick != "—":
            idx = [f"{n}  ({t})" for n, t in cat_companies].index(cat_company_pick)
            picked_name, picked_ticker = cat_companies[idx]
            st.session_state.selected_name = picked_name
            st.session_state.selected_ticker = picked_ticker

st.sidebar.divider()

st.sidebar.subheader("⭐ Watchlist")
if st.session_state.selected_ticker:
    if st.session_state.selected_ticker not in st.session_state.watchlist:
        if st.sidebar.button(f"➕ Add {st.session_state.selected_ticker}", use_container_width=True):
            st.session_state.watchlist.append(st.session_state.selected_ticker)
            st.rerun()
    else:
        if st.sidebar.button(f"➖ Remove {st.session_state.selected_ticker}", use_container_width=True):
            st.session_state.watchlist.remove(st.session_state.selected_ticker)
            st.rerun()

if st.session_state.watchlist:
    for wt in list(st.session_state.watchlist):
        wname = TICKER_TO_NAME.get(wt, wt)
        c1, c2 = st.sidebar.columns([4, 1])
        if c1.button(wname[:22], key=f"wl_{wt}", use_container_width=True):
            st.session_state.selected_ticker = wt
            st.session_state.selected_name = wname
            st.rerun()
        if c2.button("✕", key=f"del_{wt}"):
            st.session_state.watchlist.remove(wt)
            st.rerun()
else:
    st.sidebar.caption("No stocks pinned yet.")

st.sidebar.divider()
st.sidebar.caption(
    "⚠️ yfinance does not provide segment-wise revenue or market share data. "
    "Health Score, DCF, and Technicals are transparent rule-based calculations "
    "for research/educational use — not investment advice."
)

# --------------------------------------------------------------------------
# Grand Hero Monument + Live Marquee Tape + Command Search
# --------------------------------------------------------------------------

TAPE_ITEMS = [
    "<b>RELIANCE.NS</b> · Energy & Digital",
    "<b>TCS.NS</b> · IT Services",
    "<b>HDFCBANK.NS</b> · Private Banking",
    "<b>INFY.NS</b> · Enterprise Tech",
    "<b>ICICIBANK.NS</b> · Financial Services",
    "<b>BHARTIARTL.NS</b> · Telecom",
    "<b>ITC.NS</b> · Consumer Staples",
    "<b>LT.NS</b> · Infrastructure & Engineering",
    "<b>BAJFINANCE.NS</b> · NBFC",
    "<b>SUNPHARMA.NS</b> · Healthcare",
    "<b>TITAN.NS</b> · Consumer Luxury",
    "<b>MARUTI.NS</b> · Automobiles",
]
_tape_html = " &ensp;✦&ensp; ".join(TAPE_ITEMS) + " &ensp;✦&ensp; "

st.markdown(f"""
<div class="grand-hero">
    <div class="grand-hero-top-glow"></div>
    <div class="grand-hero-body">
        <div class="grand-hero-left">
            <div class="live-pill"><span class="live-dot"></span> LIVE NSE EQUITY INTELLIGENCE</div>
            <h1>Indian Stocks Research Terminal</h1>
            <p>Next-generation fundamental analytics, luminous technical charting, peer benchmarking, rule-based health scoring, and interactive DCF valuation across India's flagship NSE equities.</p>
        </div>
        <div class="hero-stats">
            <div class="hero-stat-pill">
                <div class="hero-stat-num cyan">{company_count()}+</div>
                <div class="hero-stat-lbl">NSE Equities</div>
            </div>
            <div class="hero-stat-pill">
                <div class="hero-stat-num gold">14</div>
                <div class="hero-stat-lbl">Deep Modules</div>
            </div>
            <div class="hero-stat-pill">
                <div class="hero-stat-num emerald">{len(CATEGORIES)}</div>
                <div class="hero-stat-lbl">Curated Sectors</div>
            </div>
        </div>
    </div>
    <div class="neon-tape">
        <div class="neon-tape-track">
            <span>{_tape_html}</span><span>{_tape_html}</span>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

# Main on-page search bar (ideal for both desktop & Android)
s_col1, s_col2 = st.columns([4, 1], vertical_alignment="bottom")
top_search = s_col1.text_input(
    "Quick Search",
    placeholder="Search any NSE company or ticker (e.g. Reliance, TCS, HDFCBANK, Infosys)...",
    label_visibility="collapsed",
    key="main_search_box",
)
if s_col2.button("⚡ Analyze", type="primary", use_container_width=True) or top_search:
    if top_search:
        top_matches = resolve_query(top_search)
        if len(top_matches) == 1:
            st.session_state.selected_name, st.session_state.selected_ticker = top_matches[0]
        elif len(top_matches) > 1:
            match_labels = [f"{n} ({t})" for n, t in top_matches]
            chosen = st.selectbox("Select matching company:", match_labels, key="main_multi_pick")
            st.session_state.selected_name, st.session_state.selected_ticker = top_matches[match_labels.index(chosen)]

QUICK_PICKS = ["RELIANCE.NS", "TCS.NS", "HDFCBANK.NS", "INFY.NS", "ICICIBANK.NS", "BHARTIARTL.NS", "ITC.NS", "LT.NS"]
qp_cols = st.columns(len(QUICK_PICKS))
for col, qt in zip(qp_cols, QUICK_PICKS):
    col.button(qt.replace(".NS", ""), key=f"qp_{qt}", on_click=select_stock, args=(qt,), use_container_width=True)

st.write("")

# --------------------------------------------------------------------------
# Main Navigation Tabs
# --------------------------------------------------------------------------

tab_research, tab_peers, tab_compare, tab_watchlist, tab_directory = st.tabs(
    ["🔍 Research", "🏭 Sector Peers", "⚖️ Compare", "⭐ Watchlist", "📋 Directory"]
)

# ============================== RESEARCH TAB ==============================
with tab_research:
    if not st.session_state.selected_ticker:
        st.markdown("""
        <div class="feature-grid">
            <div class="feature-card">
                <div class="feature-icon">📊</div>
                <div class="feature-title">Precision Technicals & Price Action</div>
                <div class="feature-desc">Interactive neon candlesticks with SMA 20/50/200 overlays, Bollinger Bands, 14-period RSI, and MACD divergence histograms.</div>
            </div>
            <div class="feature-card">
                <div class="feature-icon">🩺</div>
                <div class="feature-title">Transparent Health & DCF Engine</div>
                <div class="feature-desc">100-point four-pillar fundamental health diagnostic paired with an interactive single-stage Free Cash Flow valuation model.</div>
            </div>
            <div class="feature-card">
                <div class="feature-icon">🏭</div>
                <div class="feature-title">Peer Benchmarking & Multi-Compare</div>
                <div class="feature-desc">Benchmark any stock against curated NSE sector cohorts or pit up to 5 companies head-to-head with one-click CSV exports.</div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        st.write("")
        st.info("👆 Enter any NSE company name above or tap one of the quick-pick chips to launch its full equity command center.")
    else:
        ticker = st.session_state.selected_ticker
        name = st.session_state.selected_name

        with st.spinner(f"Loading institutional data for {name}..."):
            info = get_info(ticker)

        if info is None:
            st.error(
                f"Could not fetch data for **{name}** ({ticker}). "
                "The ticker may be invalid, delisted, or Yahoo Finance may be "
                "rate-limiting requests right now. Try again shortly."
            )
        else:
            fin_for_backfill = get_financials(ticker)
            info = derive_missing_metrics(info, fin_for_backfill)

            # ---- Grand Company Spotlight Header ----
            price = info.get("currentPrice")
            prev = info.get("previousClose")
            if price and prev:
                delta = price - prev
                delta_pct = (delta / prev) * 100 if prev else 0
                delta_cls = "delta-up" if delta >= 0 else "delta-down"
                arrow = "▲" if delta >= 0 else "▼"
                price_html = (
                    f'<div class="price-box">'
                    f'<div class="price-lbl">Last Traded Price</div>'
                    f'<div class="price-val">₹{price:,.2f}</div>'
                    f'<div class="price-delta {delta_cls}">{arrow} {delta:+.2f} ({delta_pct:+.2f}%)</div>'
                    f'</div>'
                )
            else:
                price_html = '<div class="price-box"><div class="price-lbl">Last Traded Price</div><div class="price-val">N/A</div></div>'

            long_name = html.escape(str(safe(info, "longName", name)))
            sector_txt = html.escape(str(safe(info, "sector")))
            ind_txt = html.escape(str(safe(info, "industry")))
            cat_txt = html.escape(str(category_of(ticker)))

            st.markdown(f"""
            <div class="co-spotlight">
                <div>
                    <div class="co-title">{long_name}</div>
                    <div class="co-chips">
                        <span class="chip ticker">{html.escape(ticker)}</span>
                        <span class="chip gold">{cat_txt}</span>
                        <span class="chip">{sector_txt}</span>
                        <span class="chip">{ind_txt}</span>
                    </div>
                </div>
                {price_html}
            </div>
            """, unsafe_allow_html=True)

            # ---- Luminous 5-Card KPI Strip ----
            pe_val = f"{info.get('trailingPE'):.2f}x" if isinstance(info.get("trailingPE"), (int, float)) else "N/A"
            pb_val = f"{info.get('priceToBook'):.2f}x" if isinstance(info.get("priceToBook"), (int, float)) else "N/A"
            low_52_num = info.get("fiftyTwoWeekLow")
            high_52_num = info.get("fiftyTwoWeekHigh")
            low_52 = f"₹{low_52_num:,.0f}" if isinstance(low_52_num, (int, float)) else "N/A"
            high_52 = f"₹{high_52_num:,.0f}" if isinstance(high_52_num, (int, float)) else "N/A"

            range_pct = None
            if isinstance(price, (int, float)) and isinstance(low_52_num, (int, float)) and isinstance(high_52_num, (int, float)) and high_52_num > low_52_num:
                range_pct = ((price - low_52_num) / (high_52_num - low_52_num)) * 100.0

            kpis_html = "".join([
                kpi_card("Market Cap", fmt_crore(info.get("marketCap")), "NSE Valuation", "#00F0FF"),
                kpi_card("P/E (TTM)", pe_val, "Trailing 12M", "#9D4EDD"),
                kpi_card("Price / Book", pb_val, "Book Multiple", "#6366F1"),
                kpi_card("Dividend Yield", fmt_pct(info.get("dividendYield")), "Annualized", "#00F5A0"),
                kpi_card("52-Week Range", f"{low_52} – {high_52}", "Current Position" if range_pct is not None else "Low to High", "#F5C542", range_pct=range_pct),
            ])
            st.markdown(f'<div class="kpi-strip">{kpis_html}</div>', unsafe_allow_html=True)

            # Inline Watchlist toggle (handy on Android so sidebar isn't required)
            wl_col1, wl_col2 = st.columns([5, 1])
            with wl_col2:
                if ticker not in st.session_state.watchlist:
                    if st.button("⭐ Pin to Watchlist", key="inline_add_wl", use_container_width=True):
                        st.session_state.watchlist.append(ticker)
                        st.rerun()
                else:
                    if st.button("✓ Watchlisted", key="inline_rem_wl", use_container_width=True):
                        st.session_state.watchlist.remove(ticker)
                        st.rerun()

            (sub_overview, sub_health, sub_price, sub_technicals, sub_financials, sub_ratios,
             sub_valuation, sub_analyst, sub_earnings, sub_dividends, sub_revenue,
             sub_holders, sub_insider, sub_news) = st.tabs([
                "Overview", "🩺 Health Score", "Price Chart", "📊 Technicals",
                "Financial Statements", "Ratios", "💰 DCF Valuation",
                "🎯 Analyst Views", "📅 Earnings", "💵 Dividends & Splits",
                "Business & Revenue", "Holders", "👤 Insider Activity", "News",
            ])

            # ---- Overview ----
            with sub_overview:
                with st.container(border=True):
                    st.subheader("Business Summary")
                    summary = safe(info, "longBusinessSummary", None)
                    st.write(summary if summary else "Not available for this ticker.")

                c1, c2 = st.columns(2)
                with c1:
                    with st.container(border=True):
                        st.markdown("**Company Profile**")
                        st.write(f"- **Website:** {safe(info, 'website')}")
                        st.write(f"- **Employees:** {fmt_num(info.get('fullTimeEmployees')) if info.get('fullTimeEmployees') else 'N/A'}")
                        st.write(f"- **HQ:** {safe(info,'city')}, {safe(info,'state','')} {safe(info,'country','')}")
                with c2:
                    with st.container(border=True):
                        st.markdown("**Market Classification**")
                        st.write(f"- **Sector:** {safe(info, 'sector')}")
                        st.write(f"- **Industry:** {safe(info, 'industry')}")
                        st.write(f"- **Exchange:** {safe(info, 'exchange')}")

            # ---- Health Score ----
            with sub_health:
                st.subheader("🩺 Fundamental Health Score")
                st.caption(
                    "A transparent, rule-based heuristic across four pillars — "
                    "**not a recommendation or prediction.** Every threshold used "
                    "is shown below so you can judge the scoring yourself."
                )
                hs = compute_health_score(info)
                total = hs["total"]

                gauge_col, breakdown_col = st.columns([1, 2])
                with gauge_col:
                    with st.container(border=True):
                        gauge_fig = go.Figure(go.Indicator(
                            mode="gauge+number",
                            value=total,
                            number={"font": {"family": "JetBrains Mono", "color": "#00F0FF", "size": 44}},
                            title={"text": "Overall Score / 100", "font": {"color": "#CBD5E1", "size": 14}},
                            gauge={
                                "axis": {"range": [0, 100], "tickcolor": "#64748B"},
                                "bar": {"color": "#00F0FF", "thickness": 0.32},
                                "bgcolor": "rgba(15, 23, 42, 0.7)",
                                "bordercolor": "rgba(0, 240, 255, 0.25)",
                                "steps": [
                                    {"range": [0, 40], "color": "rgba(255, 59, 107, 0.25)"},
                                    {"range": [40, 70], "color": "rgba(245, 197, 66, 0.22)"},
                                    {"range": [70, 100], "color": "rgba(0, 245, 160, 0.22)"},
                                ],
                            },
                        ))
                        gauge_fig.update_layout(height=280, margin=dict(l=18, r=18, t=48, b=12), paper_bgcolor="rgba(0,0,0,0)")
                        st.plotly_chart(gauge_fig, use_container_width=True)

                with breakdown_col:
                    with st.container(border=True):
                        for pillar, score in hs["breakdown"].items():
                            st.write(f"**{pillar}: {score}/25**")
                            st.progress(min(score / 25, 1.0))
                            st.caption(hs["notes"][pillar])

                with st.expander("How is this score calculated?"):
                    st.markdown("""
- **Profitability (25 pts):** Net profit margin (up to 15%) and Return on Equity (up to 25%), each scaled linearly to half the pillar's points.
- **Balance Sheet (25 pts):** Debt/Equity (0 = best, 200+ = worst) and Current Ratio (2.0 = best), each half the pillar.
- **Growth (25 pts):** YoY revenue growth and earnings growth, each capped at 25% for full marks on its half; negative growth scores zero on that half.
- **Valuation (25 pts):** P/E (lower is "cheaper", scaled against a 40x ceiling) and P/B (scaled against a 10x ceiling), each half the pillar.
                    """)

            # ---- Price Chart ----
            with sub_price:
                period_map = {
                    "1 Month": "1mo", "3 Months": "3mo", "6 Months": "6mo",
                    "1 Year": "1y", "2 Years": "2y", "5 Years": "5y", "Max": "max",
                }
                period_label = st.select_slider("Period", options=list(period_map.keys()), value="1 Year", key="price_period")
                hist = get_history(ticker, period_map[period_label])

                if hist.empty:
                    st.warning("No price history available.")
                else:
                    hist_ind = add_technical_indicators(hist)
                    show_ma = st.checkbox("Show moving averages (SMA20 / SMA50 / SMA200)", value=True)

                    fig = go.Figure()
                    fig.add_trace(go.Candlestick(
                        x=hist_ind.index, open=hist_ind["Open"], high=hist_ind["High"],
                        low=hist_ind["Low"], close=hist_ind["Close"], name=ticker,
                        increasing_line_color="#00F5A0", decreasing_line_color="#FF3B6B",
                        increasing_fillcolor="rgba(0, 245, 160, 0.75)",
                        decreasing_fillcolor="rgba(255, 59, 107, 0.75)",
                    ))
                    if show_ma:
                        for col, color in [("SMA20", "#F5C542"), ("SMA50", "#00F0FF"), ("SMA200", "#C084FC")]:
                            fig.add_trace(go.Scatter(
                                x=hist_ind.index, y=hist_ind[col], name=col,
                                line=dict(width=1.6, color=color),
                            ))
                    fig.update_layout(
                        xaxis_rangeslider_visible=False,
                        margin=dict(l=10, r=10, t=30, b=10),
                        yaxis_title="Price (₹)",
                        legend=dict(orientation="h", yanchor="bottom", y=1.02),
                    )
                    st.plotly_chart(style_plotly(fig, 450), use_container_width=True)

                    vol_colors = ["#00F5A0" if c >= o else "#FF3B6B" for c, o in zip(hist["Close"], hist["Open"])]
                    vol_fig = go.Figure(go.Bar(x=hist.index, y=hist["Volume"], marker_color=vol_colors, opacity=0.65, name="Volume"))
                    vol_fig.update_layout(margin=dict(l=10, r=10, t=10, b=10), yaxis_title="Volume", showlegend=False)
                    st.plotly_chart(style_plotly(vol_fig, 170), use_container_width=True)

                    p_start, p_end = hist["Close"].iloc[0], hist["Close"].iloc[-1]
                    period_return = (p_end - p_start) / p_start * 100
                    s1, s2, s3, s4 = st.columns(4)
                    s1.metric(f"Return ({period_label})", f"{period_return:+.2f}%")
                    s2.metric("Period High", f"₹{hist['High'].max():,.2f}")
                    s3.metric("Period Low", f"₹{hist['Low'].min():,.2f}")
                    s4.metric("Avg Volume", fmt_num(hist["Volume"].mean()))

            # ---- Technicals ----
            with sub_technicals:
                st.caption(
                    "Indicators computed locally from price history (not investment "
                    "advice — technical indicators are lagging and can generate false signals)."
                )
                tech_period = st.select_slider(
                    "Period", options=["3 Months", "6 Months", "1 Year", "2 Years"],
                    value="1 Year", key="tech_period"
                )
                tech_period_map = {"3 Months": "3mo", "6 Months": "6mo", "1 Year": "1y", "2 Years": "2y"}
                thist = get_history(ticker, tech_period_map[tech_period])

                if thist.empty or len(thist) < 20:
                    st.warning("Not enough price history to compute indicators.")
                else:
                    tind = add_technical_indicators(thist)

                    st.markdown("**Bollinger Bands (20-period, ±2σ)**")
                    bb_fig = go.Figure()
                    bb_fig.add_trace(go.Scatter(x=tind.index, y=tind["BB_upper"], name="Upper Band", line=dict(width=1.2, color="#9D4EDD", dash="dot")))
                    bb_fig.add_trace(go.Scatter(x=tind.index, y=tind["BB_lower"], name="Lower Band", line=dict(width=1.2, color="#9D4EDD", dash="dot"), fill="tonexty", fillcolor="rgba(157, 78, 221, 0.14)"))
                    bb_fig.add_trace(go.Scatter(x=tind.index, y=tind["Close"], name="Close", line=dict(width=2, color="#00F0FF")))
                    bb_fig.update_layout(margin=dict(l=10, r=10, t=10, b=10), yaxis_title="Price (₹)")
                    st.plotly_chart(style_plotly(bb_fig, 340), use_container_width=True)

                    rsi_col, macd_col = st.columns(2)
                    with rsi_col:
                        with st.container(border=True):
                            st.markdown("**RSI (14-period)**")
                            latest_rsi = tind["RSI14"].iloc[-1]
                            rsi_status = "Overbought (>70)" if latest_rsi > 70 else ("Oversold (<30)" if latest_rsi < 30 else "Neutral")
                            st.metric("Current RSI", f"{latest_rsi:.1f}", rsi_status)
                            rsi_fig = go.Figure()
                            rsi_fig.add_trace(go.Scatter(x=tind.index, y=tind["RSI14"], line=dict(color="#C084FC", width=2), name="RSI14"))
                            rsi_fig.add_hline(y=70, line_dash="dash", line_color="#FF3B6B", opacity=0.65)
                            rsi_fig.add_hline(y=30, line_dash="dash", line_color="#00F5A0", opacity=0.65)
                            rsi_fig.update_layout(margin=dict(l=10, r=10, t=10, b=10), yaxis_range=[0, 100])
                            st.plotly_chart(style_plotly(rsi_fig, 240), use_container_width=True)

                    with macd_col:
                        with st.container(border=True):
                            st.markdown("**MACD (12, 26, 9)**")
                            latest_macd = tind["MACD"].iloc[-1]
                            latest_signal = tind["MACD_signal"].iloc[-1]
                            macd_status = "Bullish crossover" if latest_macd > latest_signal else "Bearish crossover"
                            st.metric("MACD vs Signal", f"{latest_macd:.2f}", macd_status)
                            hist_colors = ["#00F5A0" if v >= 0 else "#FF3B6B" for v in tind["MACD_hist"].fillna(0)]
                            macd_fig = go.Figure()
                            macd_fig.add_trace(go.Bar(x=tind.index, y=tind["MACD_hist"], name="Histogram", marker_color=hist_colors, opacity=0.6))
                            macd_fig.add_trace(go.Scatter(x=tind.index, y=tind["MACD"], name="MACD", line=dict(color="#00F0FF", width=1.8)))
                            macd_fig.add_trace(go.Scatter(x=tind.index, y=tind["MACD_signal"], name="Signal", line=dict(color="#F5C542", width=1.6)))
                            macd_fig.update_layout(margin=dict(l=10, r=10, t=10, b=10), legend=dict(orientation="h", y=1.15))
                            st.plotly_chart(style_plotly(macd_fig, 240), use_container_width=True)

                    st.write("")
                    ma_col1, ma_col2, ma_col3 = st.columns(3)
                    latest_close = tind["Close"].iloc[-1]
                    for col, label, ma_key in [(ma_col1, "SMA20", "SMA20"), (ma_col2, "SMA50", "SMA50"), (ma_col3, "SMA200", "SMA200")]:
                        ma_val = tind[ma_key].iloc[-1]
                        if pd.notna(ma_val):
                            position = "Above" if latest_close > ma_val else "Below"
                            col.metric(label, f"₹{ma_val:,.2f}", f"Price is {position}")
                        else:
                            col.metric(label, "N/A")

            # ---- Financial Statements ----
            with sub_financials:
                fin = get_financials(ticker)
                stmt_choice = st.radio(
                    "Statement", ["Income Statement", "Balance Sheet", "Cash Flow"],
                    horizontal=True,
                )
                freq_choice = st.radio("Frequency", ["Annual", "Quarterly"], horizontal=True)

                key_map = {
                    ("Income Statement", "Annual"): "income_annual",
                    ("Income Statement", "Quarterly"): "income_quarterly",
                    ("Balance Sheet", "Annual"): "balance_annual",
                    ("Balance Sheet", "Quarterly"): "balance_quarterly",
                    ("Cash Flow", "Annual"): "cashflow_annual",
                    ("Cash Flow", "Quarterly"): "cashflow_quarterly",
                }
                df = fin.get(key_map[(stmt_choice, freq_choice)])

                if df is None or df.empty:
                    st.warning("Not available for this ticker.")
                else:
                    df_display = df.copy()
                    df_display.columns = [c.strftime("%b %Y") if hasattr(c, "strftime") else str(c) for c in df_display.columns]
                    st.dataframe(df_display.style.format(precision=0, na_rep="—"), use_container_width=True, height=450)

                    chartable_rows = [r for r in ["Total Revenue", "Net Income", "Gross Profit", "Operating Income", "EBITDA"] if r in df.index]
                    if chartable_rows:
                        st.markdown("**Financial Trend**")
                        row_pick = st.selectbox("Metric to chart", chartable_rows)
                        row_data = df.loc[row_pick].sort_index()
                        trend_fig = go.Figure(go.Bar(
                            x=[c.strftime("%b %Y") if hasattr(c, "strftime") else str(c) for c in row_data.index],
                            y=row_data.values,
                            marker=dict(color="#00F0FF", line=dict(color="#9D4EDD", width=1)),
                            name=row_pick,
                        ))
                        trend_fig.update_layout(margin=dict(l=10, r=10, t=10, b=10), xaxis_title="Period", yaxis_title=row_pick)
                        st.plotly_chart(style_plotly(trend_fig, 310), use_container_width=True)

                    csv = df_display.to_csv().encode("utf-8")
                    st.download_button("⬇️ Download Statement (CSV)", csv, f"{ticker}_{stmt_choice.replace(' ','_')}_{freq_choice}.csv", "text/csv")

            # ---- Ratios ----
            with sub_ratios:
                r1, r2, r3 = st.columns(3)
                with r1:
                    with st.container(border=True):
                        st.markdown("**💎 Profitability**")
                        st.write(f"Gross Margin: **{fmt_pct(info.get('grossMargins'))}**")
                        st.write(f"Operating Margin: **{fmt_pct(info.get('operatingMargins'))}**")
                        st.write(f"Net Margin: **{fmt_pct(info.get('profitMargins'))}**")
                        st.write(f"ROE: **{fmt_pct(info.get('returnOnEquity'))}**")
                        st.write(f"ROA: **{fmt_pct(info.get('returnOnAssets'))}**")
                with r2:
                    with st.container(border=True):
                        st.markdown("**⚡ Valuation**")
                        st.write(f"P/E (TTM): **{safe(info, 'trailingPE')}**")
                        st.write(f"Forward P/E: **{safe(info, 'forwardPE')}**")
                        st.write(f"P/B: **{safe(info, 'priceToBook')}**")
                        st.write(f"EV/EBITDA: **{safe(info, 'enterpriseToEbitda')}**")
                        st.write(f"Beta: **{safe(info, 'beta')}**")
                with r3:
                    with st.container(border=True):
                        st.markdown("**🛡️ Balance Sheet Health**")
                        st.write(f"Debt/Equity: **{safe(info, 'debtToEquity')}**")
                        st.write(f"Current Ratio: **{safe(info, 'currentRatio')}**")
                        st.write(f"Quick Ratio: **{safe(info, 'quickRatio')}**")
                        st.write(f"Total Debt: **{fmt_crore(info.get('totalDebt'))}**")
                        st.write(f"Total Cash: **{fmt_crore(info.get('totalCash'))}**")

                st.write("")
                g1, g2 = st.columns(2)
                g1.metric("Revenue Growth (YoY)", fmt_pct(info.get("revenueGrowth")))
                g2.metric("Earnings Growth (YoY)", fmt_pct(info.get("earningsGrowth")))

            # ---- DCF Valuation ----
            with sub_valuation:
                st.subheader("💰 Simplified Discounted Cash Flow (DCF)")
                st.warning(
                    "**Educational estimate only — not a price target or "
                    "investment advice.** Treat this as a way to see how sensitive "
                    "'fair value' is to the assumptions you feed it."
                )

                fcf = info.get("freeCashflow")
                shares = info.get("sharesOutstanding")
                sector = info.get("sector", "")

                if not fcf or not shares or fcf <= 0:
                    bank_note = (
                        " Banks/NBFCs/insurers don't have a meaningful 'Free Cash "
                        "Flow' the way industrial companies do — a dividend-discount "
                        "or excess-return model would be appropriate instead."
                        if any(k in (sector or "").lower() for k in ["financ", "bank"])
                        else " This happens for companies with negative free cash flow "
                        "(heavy capex phase, cyclical downturn) or missing cash flow data."
                    )
                    st.error(f"Cannot run a DCF here: no positive Free Cash Flow figure is available.{bank_note}")
                else:
                    with st.container(border=True):
                        dc1, dc2, dc3, dc4 = st.columns(4)
                        default_growth = info.get("revenueGrowth")
                        default_growth = min(max(default_growth, 0.02), 0.20) if default_growth else 0.08

                        growth_input = dc1.slider("FCF growth rate (yrs 1-5)", 0.0, 0.30, float(default_growth), 0.01, key="dcf_growth")
                        discount_input = dc2.slider("Discount rate (WACC proxy)", 0.06, 0.20, 0.11, 0.005, key="dcf_disc")
                        terminal_input = dc3.slider("Terminal growth rate", 0.0, 0.06, 0.04, 0.005, key="dcf_term")
                        years_input = dc4.slider("Projection years", 3, 10, 5, 1, key="dcf_years")

                    if discount_input <= terminal_input:
                        st.caption(
                            f"⚠️ Discount rate must exceed terminal growth rate — using "
                            f"{terminal_input + 0.01:.1%} as the effective discount rate."
                        )

                    dcf_result = simple_dcf(
                        info, years=years_input, growth_rate=growth_input,
                        terminal_growth=terminal_input, discount_rate=discount_input,
                    )

                    if dcf_result is None:
                        st.error("Could not compute DCF with current inputs.")
                    else:
                        iv = dcf_result["intrinsic_value_per_share"]
                        cp = dcf_result["current_price"]
                        r1, r2, r3 = st.columns(3)
                        r1.metric("Estimated Intrinsic Value / Share", f"₹{iv:,.2f}")
                        r2.metric("Current Market Price", f"₹{cp:,.2f}" if cp else "N/A")
                        if cp:
                            gap_pct = (iv - cp) / cp * 100
                            r3.metric("Implied Gap", f"{gap_pct:+.1f}%", "Model above market" if gap_pct > 0 else "Model below market")

                        proj_df = pd.DataFrame(dcf_result["projected"])
                        proj_df["fcf"] = proj_df["fcf"].apply(lambda x: fmt_crore(x))
                        proj_df["pv"] = proj_df["pv"].apply(lambda x: fmt_crore(x))
                        proj_df.columns = ["Year", "Projected FCF", "Present Value"]
                        st.dataframe(proj_df.set_index("Year"), use_container_width=True)

                        st.write(f"**Terminal Value:** {fmt_crore(dcf_result['terminal_value'])}  ·  "
                                 f"**PV of Terminal Value:** {fmt_crore(dcf_result['pv_terminal'])}")
                        st.write(f"**Enterprise Value:** {fmt_crore(dcf_result['enterprise_value'])}  ·  "
                                 f"**Equity Value:** {fmt_crore(dcf_result['equity_value'])}")

            # ---- Analyst Views ----
            with sub_analyst:
                st.subheader("🎯 Analyst Price Targets & Recommendations")
                adata = get_analyst_data(ticker)

                pt = adata.get("price_targets")
                if pt:
                    pc1, pc2, pc3, pc4 = st.columns(4)
                    pc1.metric("Mean Target", f"₹{pt.get('mean'):,.2f}" if pt.get("mean") else "N/A")
                    pc2.metric("High Target", f"₹{pt.get('high'):,.2f}" if pt.get("high") else "N/A")
                    pc3.metric("Low Target", f"₹{pt.get('low'):,.2f}" if pt.get("low") else "N/A")
                    pc4.metric("Current Price", f"₹{pt.get('current'):,.2f}" if pt.get("current") else "N/A")
                else:
                    st.info("No analyst price target data available for this ticker.")

                rs = adata.get("rec_summary")
                if rs is not None and not (hasattr(rs, "empty") and rs.empty):
                    st.markdown("**Recommendation Summary (Strong Buy → Sell)**")
                    st.dataframe(rs, use_container_width=True)

                recs = adata.get("recommendations")
                if recs is not None and not (hasattr(recs, "empty") and recs.empty):
                    st.markdown("**Recent Recommendation History**")
                    st.dataframe(recs.head(15), use_container_width=True)

                ud = adata.get("upgrades_downgrades")
                if ud is not None and not (hasattr(ud, "empty") and ud.empty):
                    st.markdown("**Recent Upgrades / Downgrades**")
                    st.dataframe(ud.head(15), use_container_width=True)

                ge = adata.get("growth_estimates")
                if ge is not None and not (hasattr(ge, "empty") and ge.empty):
                    st.markdown("**Growth Estimates**")
                    st.dataframe(ge, use_container_width=True)

            # ---- Earnings ----
            with sub_earnings:
                st.subheader("📅 Earnings")
                edata = get_earnings_data(ticker)

                edates = edata.get("earnings_dates")
                if edates is not None and not (hasattr(edates, "empty") and edates.empty):
                    st.markdown("**Earnings Dates (past & upcoming)**")
                    st.dataframe(edates, use_container_width=True)
                else:
                    st.info("No earnings date data available for this ticker.")

                ehist = edata.get("earnings_history")
                if ehist is not None and not (hasattr(ehist, "empty") and ehist.empty):
                    st.markdown("**EPS: Estimate vs Actual**")
                    st.dataframe(ehist, use_container_width=True)

                cal = edata.get("calendar")
                if cal:
                    st.markdown("**Next Earnings / Calendar**")
                    if isinstance(cal, dict):
                        st.dataframe(pd.DataFrame([cal]), use_container_width=True)
                    else:
                        st.dataframe(cal, use_container_width=True)

            # ---- Dividends & Splits ----
            with sub_dividends:
                st.subheader("💵 Dividend & Split History")
                corp = get_corp_actions(ticker)
                divs = corp.get("dividends")
                splits = corp.get("splits")

                if divs is not None and not divs.empty:
                    total_1y = divs[divs.index >= (pd.Timestamp.now(tz=divs.index.tz) - pd.DateOffset(years=1))].sum()
                    d1, d2 = st.columns(2)
                    d1.metric("Dividend Yield (current)", fmt_pct(info.get("dividendYield")))
                    d2.metric("Dividends Paid (last 12M)", f"₹{total_1y:,.2f}/share")

                    div_fig = go.Figure(go.Bar(x=divs.index, y=divs.values, marker_color="#00F5A0", name="Dividend"))
                    div_fig.update_layout(margin=dict(l=10, r=10, t=10, b=10), xaxis_title="Date", yaxis_title="Dividend (₹/share)")
                    st.plotly_chart(style_plotly(div_fig, 300), use_container_width=True)

                    with st.expander("Full dividend history"):
                        st.dataframe(divs.sort_index(ascending=False).to_frame("Dividend (₹/share)"), use_container_width=True)
                else:
                    st.info("No dividend history found for this ticker.")

                if splits is not None and not splits.empty:
                    st.markdown("**Stock Split History**")
                    st.dataframe(splits.sort_index(ascending=False).to_frame("Split Ratio"), use_container_width=True)

            # ---- Business & Revenue ----
            with sub_revenue:
                st.subheader("What business is it in?")
                st.write(f"**Sector:** {safe(info, 'sector')}  \n**Industry:** {safe(info, 'industry')}")
                st.write(safe(info, "longBusinessSummary", "No summary available."))

                st.divider()
                st.subheader("Revenue streams & market share")
                st.warning(
                    "**Not available via yfinance or any free API.** Segment-wise "
                    "revenue breakdowns and market share figures are disclosed only in "
                    "the company's **Annual Report** or investor presentations.\n\n"
                    "**Where to find this:**\n"
                    f"- Search: `{name} annual report segment revenue`\n"
                    f"- Investor relations page: {safe(info, 'website')}\n"
                    "- [Screener.in](https://www.screener.in) for Indian listed companies"
                )

            # ---- Holders ----
            with sub_holders:
                holders = get_holders(ticker)
                if holders["major"] is not None and not holders["major"].empty:
                    st.markdown("**Major Holders**")
                    st.dataframe(holders["major"], use_container_width=True)
                if holders["institutional"] is not None and not holders["institutional"].empty:
                    st.markdown("**Top Institutional Holders**")
                    st.dataframe(holders["institutional"], use_container_width=True)
                if holders["mutualfund"] is not None and not holders["mutualfund"].empty:
                    st.markdown("**Top Mutual Fund Holders**")
                    st.dataframe(holders["mutualfund"], use_container_width=True)
                if all(
                    (holders[k] is None or holders[k].empty) for k in ["major", "institutional", "mutualfund"]
                ):
                    st.info("Holder data not available for this ticker via yfinance.")

            # ---- Insider Activity ----
            with sub_insider:
                st.subheader("👤 Insider Activity")
                st.caption("Insider trading disclosure data as reported to Yahoo Finance.")
                idata = get_insider_data(ticker)

                trans = idata.get("transactions")
                if trans is not None and not (hasattr(trans, "empty") and trans.empty):
                    st.markdown("**Recent Insider Transactions**")
                    st.dataframe(trans, use_container_width=True)
                else:
                    st.info("No insider transaction data available for this ticker.")

                purch = idata.get("purchases")
                if purch is not None and not (hasattr(purch, "empty") and purch.empty):
                    st.markdown("**Insider Purchases Summary**")
                    st.dataframe(purch, use_container_width=True)

                roster = idata.get("roster")
                if roster is not None and not (hasattr(roster, "empty") and roster.empty):
                    st.markdown("**Insider Roster (Key Holders)**")
                    st.dataframe(roster, use_container_width=True)

            # ---- News ----
            with sub_news:
                news = get_news(ticker)
                if not news:
                    st.info("No recent news found via yfinance.")
                else:
                    for item in news[:10]:
                        title = item.get("title") or item.get("content", {}).get("title", "Untitled")
                        publisher = item.get("publisher") or item.get("content", {}).get("provider", {}).get("displayName", "")
                        link = item.get("link") or item.get("content", {}).get("clickThroughUrl", {}).get("url", "")
                        with st.container(border=True):
                            st.markdown(f"**[{title}]({link})**" if link else f"**{title}**")
                            if publisher:
                                st.caption(publisher)

# ============================== SECTOR PEERS TAB ==============================
with tab_peers:
    st.subheader("🏭 Sector Peer Benchmarking")
    st.caption("Compares the selected company against other companies in this app's curated category list.")

    if not st.session_state.selected_ticker:
        st.info("👆 Select a company first, then come back here to see its sector peers.")
    else:
        base_ticker = st.session_state.selected_ticker
        base_name = st.session_state.selected_name
        base_category = category_of(base_ticker)

        st.write(f"**{base_name}** is grouped under **{base_category}** "
                 f"({len(CATEGORIES.get(base_category, []))} companies in this category).")

        all_peers_in_category = [
            (n, t) for n, t in CATEGORIES.get(base_category, []) if t != base_ticker
        ]

        if not all_peers_in_category:
            st.warning(f"No other companies found in '{base_category}'. Try the Compare tab instead.")
        else:
            max_available = len(all_peers_in_category)
            n_peers = st.slider(
                "Number of peers to fetch & display", 5, min(50, max_available),
                min(15, max_available),
            )

            with st.spinner(f"Fetching data for up to {n_peers} peers..."):
                peer_rows = []
                for pname, ptick in all_peers_in_category:
                    if len(peer_rows) >= n_peers:
                        break
                    pinfo = get_info(ptick)
                    if pinfo is None:
                        continue
                    pinfo = lightweight_backfill(pinfo)
                    peer_rows.append({
                        "Company": pname,
                        "Ticker": ptick,
                        "Industry": pinfo.get("industry") or "—",
                        "Market Cap": pinfo.get("marketCap") or 0,
                        "P/E": pinfo.get("trailingPE"),
                        "ROE": pinfo.get("returnOnEquity"),
                        "Net Margin": pinfo.get("profitMargins"),
                        "Revenue Growth": pinfo.get("revenueGrowth"),
                    })

            if not peer_rows:
                st.warning("Could not fetch live peer data right now — Yahoo Finance may be rate-limiting.")
            else:
                peer_df = pd.DataFrame(peer_rows).sort_values("Market Cap", ascending=False)
                display_df = peer_df.copy()
                display_df["Market Cap"] = display_df["Market Cap"].apply(fmt_crore)
                display_df["ROE"] = display_df["ROE"].apply(fmt_pct)
                display_df["Net Margin"] = display_df["Net Margin"].apply(fmt_pct)
                display_df["Revenue Growth"] = display_df["Revenue Growth"].apply(fmt_pct)
                st.dataframe(display_df.set_index("Company"), use_container_width=True)

                metric_pick = st.selectbox("Chart peers by", ["Market Cap", "P/E"])
                chart_data = peer_df.copy()
                if metric_pick == "Market Cap":
                    fig = px.bar(chart_data, x="Company", y="Market Cap", color="Company", color_discrete_sequence=NEON_SEQ)
                else:
                    fig = px.bar(chart_data.dropna(subset=["P/E"]), x="Company", y="P/E", color="Company", color_discrete_sequence=NEON_SEQ)
                fig.update_layout(showlegend=False)
                st.plotly_chart(style_plotly(fig, 400), use_container_width=True)

                csv = peer_df.to_csv(index=False).encode("utf-8")
                st.download_button("⬇️ Download peer set as CSV", csv, f"{base_ticker}_peers.csv", "text/csv")

# ============================== COMPARE TAB ==============================
with tab_compare:
    st.subheader("⚖️ Compare up to 5 companies side by side")
    default_sel = [st.session_state.selected_name] if st.session_state.selected_name else []
    compare_names = st.multiselect(
        "Select companies to compare",
        options=sorted(COMPANIES.keys()),
        default=default_sel,
        max_selections=5,
    )

    if compare_names:
        rows = []
        with st.spinner("Fetching comparison data..."):
            for cname in compare_names:
                ctick = COMPANIES[cname]
                cinfo = get_info(ctick)
                if cinfo is None:
                    continue
                cinfo = derive_missing_metrics(cinfo, get_financials(ctick))
                rows.append({
                    "Company": cname,
                    "Ticker": ctick,
                    "Price (₹)": cinfo.get("currentPrice"),
                    "Market Cap": fmt_crore(cinfo.get("marketCap")),
                    "P/E": cinfo.get("trailingPE"),
                    "P/B": cinfo.get("priceToBook"),
                    "ROE": fmt_pct(cinfo.get("returnOnEquity")),
                    "Net Margin": fmt_pct(cinfo.get("profitMargins")),
                    "Debt/Equity": cinfo.get("debtToEquity"),
                    "Div Yield": fmt_pct(cinfo.get("dividendYield")),
                    "Revenue Growth": fmt_pct(cinfo.get("revenueGrowth")),
                })
        if rows:
            comp_df = pd.DataFrame(rows).set_index("Company")
            st.dataframe(comp_df, use_container_width=True)

            numeric_metric = st.selectbox("Chart a metric", ["Price (₹)", "P/E", "P/B", "Debt/Equity"])
            chart_df = pd.DataFrame(rows)
            chart_df[numeric_metric] = pd.to_numeric(chart_df[numeric_metric], errors="coerce")
            fig = px.bar(chart_df, x="Company", y=numeric_metric, color="Company", color_discrete_sequence=NEON_SEQ)
            fig.update_layout(showlegend=False)
            st.plotly_chart(style_plotly(fig, 400), use_container_width=True)

            csv = comp_df.to_csv().encode("utf-8")
            st.download_button("⬇️ Download comparison as CSV", csv, "comparison.csv", "text/csv")
        else:
            st.warning("Could not fetch data for the selected companies.")
    else:
        st.info("Pick 2–5 companies above to compare valuation & fundamentals side by side.")

# ============================== WATCHLIST TAB ==============================
with tab_watchlist:
    st.subheader("⭐ Your Watchlist")
    if not st.session_state.watchlist:
        st.info("Your watchlist is empty. Search for a company and click 'Pin to Watchlist' to track it here.")
    else:
        rows = []
        with st.spinner("Refreshing watchlist prices..."):
            for wt in st.session_state.watchlist:
                winfo = get_info(wt)
                if winfo is None:
                    continue
                price = winfo.get("currentPrice")
                prev = winfo.get("previousClose")
                change_pct = ((price - prev) / prev * 100) if price and prev else None
                rows.append({
                    "Company": TICKER_TO_NAME.get(wt, wt),
                    "Ticker": wt,
                    "Price (₹)": price,
                    "Change %": round(change_pct, 2) if change_pct is not None else None,
                    "Market Cap": fmt_crore(winfo.get("marketCap")),
                    "P/E": winfo.get("trailingPE"),
                })
        if rows:
            wl_df = pd.DataFrame(rows).set_index("Company")
            styler = wl_df.style
            map_fn = getattr(styler, "map", styler.applymap)
            styled_wl = map_fn(
                lambda v: "color: #00F5A0; font-weight: 700" if isinstance(v, (int, float)) and v > 0 else (
                    "color: #FF3B6B; font-weight: 700" if isinstance(v, (int, float)) and v < 0 else ""
                ),
                subset=["Change %"],
            )
            st.dataframe(styled_wl, use_container_width=True)
        st.caption("Note: watchlist is stored only for this browser session and resets when the app restarts.")

# ============================== DIRECTORY TAB ==============================
with tab_directory:
    st.subheader(f"📋 Full Company Directory ({company_count()} entries)")

    dc1, dc2 = st.columns([2, 1])
    dir_search = dc1.text_input("Filter directory", placeholder="Type to filter by name or ticker...")
    cat_filter_options = ["All categories"] + sorted(CATEGORIES.keys(), key=lambda c: (-len(CATEGORIES[c]), c))
    dir_cat_filter = dc2.selectbox("Category", cat_filter_options)

    dir_df = pd.DataFrame(
        [{"Company": n, "Ticker": t, "Category": category_of(t)} for n, t in sorted(COMPANIES.items())]
    )
    if dir_search:
        mask = (
            dir_df["Company"].str.contains(dir_search, case=False)
            | dir_df["Ticker"].str.contains(dir_search, case=False)
        )
        dir_df = dir_df[mask]
    if dir_cat_filter != "All categories":
        dir_df = dir_df[dir_df["Category"] == dir_cat_filter]

    st.dataframe(dir_df, use_container_width=True, height=500)
    st.caption(f"Showing {len(dir_df)} of {company_count()} entries.")

    with st.expander("📊 Category breakdown"):
        cat_counts = pd.DataFrame(
            [{"Category": c, "Companies": len(items)} for c, items in CATEGORIES.items()]
        ).sort_values("Companies", ascending=False)
        cat_fig = go.Figure(go.Bar(
            x=cat_counts["Companies"],
            y=cat_counts["Category"],
            orientation="h",
            marker=dict(color="#00F0FF", line=dict(color="#9D4EDD", width=0.8)),
        ))
        cat_fig.update_layout(margin=dict(l=10, r=10, t=10, b=10), yaxis=dict(autorange="reversed"))
        st.plotly_chart(style_plotly(cat_fig, 550), use_container_width=True)

st.markdown("""
<div class="grand-footer">
    <div>⚡ <b>Indian Stocks Research Terminal</b> · Neon-Obsidian Edition</div>
    <div>Data via <a href="https://pypi.org/project/yfinance/" target="_blank">yfinance</a> / Yahoo Finance · Delayed quotes · Informational &amp; educational use only.</div>
</div>
""", unsafe_allow_html=True)
