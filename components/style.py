from __future__ import annotations
import streamlit as st

_SLACK_CSS = """
<style>
/* ═══════════════════════════════════════════
   SLACK DESIGN SYSTEM
   Palette:
     Aubergine  #3f0f40 / #4A154B
     Blue       #36C5F0
     Green      #2EB67D
     Yellow     #ECB22E
     Red        #E01E5A
     BG-1       #1a1d21
     BG-2       #222529
     BG-3       #2c2d30
     Border     #383a40
     Text-1     #e8e8e8
     Text-2     #ababad
═══════════════════════════════════════════ */

/* ── 전역 ── */
.stApp { background-color: #1a1d21; }
[data-testid="stHeader"] {
    background-color: #1a1d21 !important;
    border-bottom: 1px solid #383a40;
}

/* ── 사이드바 (Slack Aubergine) ── */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #3f0f40 0%, #350d36 100%) !important;
    border-right: 1px solid #5c2a5d !important;
}
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] span,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] div {
    color: #d1c4d2 !important;
}
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    color: #ffffff !important;
    font-size: 11px !important;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    font-weight: 800 !important;
}
[data-testid="stSidebar"] hr {
    border-color: rgba(255,255,255,0.12) !important;
    margin: 12px 0 !important;
}
/* 사이드바 버튼 */
[data-testid="stSidebar"] .stButton > button {
    background: rgba(255,255,255,0.07) !important;
    border: 1px solid rgba(255,255,255,0.15) !important;
    color: #fff !important;
    border-radius: 6px !important;
    font-size: 13px !important;
}
[data-testid="stSidebar"] .stButton > button:hover {
    background: rgba(255,255,255,0.14) !important;
}
/* 사이드바 info 박스 */
[data-testid="stSidebar"] [data-testid="stAlert"] {
    background: rgba(255,255,255,0.06) !important;
    border: 1px solid rgba(255,255,255,0.12) !important;
    border-radius: 8px !important;
}
/* 사이드바 입력 */
[data-testid="stSidebar"] [data-baseweb="input"] input,
[data-testid="stSidebar"] [data-baseweb="select"] div {
    background: rgba(0,0,0,0.25) !important;
    border-color: rgba(255,255,255,0.15) !important;
    color: #ffffff !important;
}
/* 사이드바 날짜 입력 */
[data-testid="stSidebar"] [data-testid="stDateInput"] input {
    background: rgba(0,0,0,0.25) !important;
    color: #ffffff !important;
    border-color: rgba(255,255,255,0.15) !important;
}
/* 사이드바 체크박스 */
[data-testid="stSidebar"] [data-testid="stCheckbox"] span {
    color: #d1c4d2 !important;
}
/* 사이드바 caption */
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {
    color: rgba(255,255,255,0.45) !important;
}

/* ── 타이포그래피 ── */
h1 {
    color: #ffffff !important;
    font-weight: 900 !important;
    letter-spacing: -0.02em;
}
h2 {
    color: #e8e8e8 !important;
    font-weight: 700 !important;
}
h3 {
    color: #d1d2d3 !important;
    font-weight: 600 !important;
    font-size: 15px !important;
}
p, li { color: #ababad; }

/* ── 메트릭 카드 ── */
[data-testid="stMetric"] {
    background: #222529 !important;
    border: 1px solid #383a40 !important;
    border-left: 3px solid #36C5F0 !important;
    border-radius: 8px !important;
    padding: 16px 20px !important;
}
[data-testid="stMetricValue"] > div {
    color: #ffffff !important;
    font-size: 26px !important;
    font-weight: 800 !important;
}
[data-testid="stMetricLabel"] > div {
    color: #ababad !important;
    font-size: 11px !important;
    font-weight: 600 !important;
    text-transform: uppercase;
    letter-spacing: 0.06em;
}

/* ── 기본 버튼 ── */
.stButton > button {
    border-radius: 6px !important;
    font-weight: 600 !important;
    font-size: 13px !important;
    transition: all 0.15s ease !important;
}
.stButton > button[kind="primary"] {
    background: #36C5F0 !important;
    border-color: #36C5F0 !important;
    color: #1a1d21 !important;
    letter-spacing: 0.02em;
}
.stButton > button[kind="primary"]:hover {
    background: #2baedb !important;
    border-color: #2baedb !important;
    box-shadow: 0 0 0 3px rgba(54,197,240,0.25) !important;
}
.stButton > button[kind="secondary"] {
    background: transparent !important;
    border: 1px solid #383a40 !important;
    color: #d1d2d3 !important;
}
.stButton > button[kind="secondary"]:hover {
    background: #2c2d30 !important;
    border-color: #36C5F0 !important;
    color: #36C5F0 !important;
}

/* ── Expander ── */
[data-testid="stExpander"] {
    background: #222529 !important;
    border: 1px solid #383a40 !important;
    border-radius: 8px !important;
    margin-bottom: 6px !important;
}
[data-testid="stExpander"] summary {
    color: #e8e8e8 !important;
    font-weight: 500 !important;
}
[data-testid="stExpander"] summary:hover {
    color: #36C5F0 !important;
}

/* ── Tabs ── */
[data-testid="stTabs"] [role="tab"] {
    color: #ababad !important;
    font-size: 13px !important;
    font-weight: 500 !important;
    padding: 8px 16px !important;
}
[data-testid="stTabs"] [role="tab"][aria-selected="true"] {
    color: #36C5F0 !important;
    border-bottom: 2px solid #36C5F0 !important;
}
[data-testid="stTabs"] [role="tablist"] {
    border-bottom: 1px solid #383a40 !important;
    gap: 0 !important;
}

/* ── Alert 박스 ── */
[data-testid="stAlert"] {
    border-radius: 8px !important;
    border-left-width: 3px !important;
}
[data-testid="stAlert"][data-type="info"],
.element-container [data-testid="stAlert"] {
    background: rgba(54, 197, 240, 0.07) !important;
    border-color: rgba(54, 197, 240, 0.35) !important;
}
[data-testid="stAlert"][data-type="warning"] {
    background: rgba(236, 178, 46, 0.07) !important;
    border-color: rgba(236, 178, 46, 0.35) !important;
}
[data-testid="stAlert"][data-type="error"] {
    background: rgba(224, 30, 90, 0.07) !important;
    border-color: rgba(224, 30, 90, 0.35) !important;
}
[data-testid="stAlert"][data-type="success"] {
    background: rgba(46, 182, 125, 0.07) !important;
    border-color: rgba(46, 182, 125, 0.35) !important;
}

/* ── Divider ── */
hr {
    border: none !important;
    border-top: 1px solid #383a40 !important;
    margin: 20px 0 !important;
}

/* ── Multiselect 태그 ── */
[data-baseweb="tag"] {
    background: rgba(54, 197, 240, 0.12) !important;
    border: 1px solid rgba(54, 197, 240, 0.35) !important;
    border-radius: 4px !important;
}
[data-baseweb="tag"] span { color: #36C5F0 !important; }
[data-baseweb="tag"] button svg { fill: #36C5F0 !important; }

/* ── DataFrame ── */
[data-testid="stDataFrame"] {
    border: 1px solid #383a40 !important;
    border-radius: 8px !important;
    overflow: hidden !important;
}

/* ── Status (분석 중) ── */
[data-testid="stStatus"] {
    background: #222529 !important;
    border: 1px solid #383a40 !important;
    border-radius: 8px !important;
}

/* ── Caption ── */
[data-testid="stCaptionContainer"] p { color: #7a7b7d !important; }

/* ── Slider ── */
[data-testid="stSlider"] [role="slider"] {
    background: #36C5F0 !important;
}

/* ── Page link ── */
[data-testid="stPageLink"] a {
    background: #222529 !important;
    border: 1px solid #383a40 !important;
    border-radius: 8px !important;
    padding: 12px 16px !important;
    color: #36C5F0 !important;
    font-weight: 600 !important;
    transition: all 0.15s ease !important;
}
[data-testid="stPageLink"] a:hover {
    border-color: #36C5F0 !important;
    background: rgba(54,197,240,0.07) !important;
    box-shadow: 0 0 0 2px rgba(54,197,240,0.2) !important;
}
</style>
"""


def inject_css():
    st.markdown(_SLACK_CSS, unsafe_allow_html=True)


def slack_card(body: str, border_color: str = "#383a40") -> str:
    """HTML 카드 래퍼 반환 — st.markdown(unsafe_allow_html=True)에 전달."""
    return f"""<div style="
        background:#222529;
        border:1px solid {border_color};
        border-radius:8px;
        padding:16px 20px;
        margin-bottom:10px;
    ">{body}</div>"""


def mention_chip(name: str, color: str = "#36C5F0") -> str:
    """Slack @멘션 스타일 이름 칩 반환."""
    return (
        f'<span style="'
        f'background:rgba(54,197,240,0.12);'
        f'border:1px solid rgba(54,197,240,0.3);'
        f'border-radius:4px;'
        f'color:{color};'
        f'font-size:12px;'
        f'padding:2px 8px;'
        f'margin:2px 3px;'
        f'display:inline-block;'
        f'font-weight:600;'
        f'">@{name}</span>'
    )
