import html
import streamlit as st

PANEL = "#DDE4EE"
BLUE = "#1E73C8"
BLUE_MID = "#4C94DA"
BLUE_LIGHT = "#9FC4EA"
NAVY = "#0F2A4A"
INK = "#101828"
SLATE = "#93A3BA"
ORANGE = "#F39C3D"
TEXT = "#0F1D33"
MUTED = "#3F4C66"

SEQ = [BLUE, NAVY, BLUE_MID, SLATE, BLUE_LIGHT, "#2B4F7E", "#6FA8DC", "#B8C4D6"]
SCALE = [[0.0, "#8DB8E8"], [0.5, "#3F86D4"], [1.0, NAVY]]
STATUS = {"Sudah EOL": NAVY, "Belum EOL": BLUE, "Tidak ditandai EOL": BLUE_LIGHT, "Tidak cocok ke lifecycle": SLATE}

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');
html {font-size: 15px; scroll-behavior: smooth;}
html, body, .stApp, .stMarkdown, [data-testid="stSidebar"] {font-family: 'Plus Jakarta Sans', 'Segoe UI', sans-serif; color: #0F1D33;}
.stApp {background: radial-gradient(circle at 8% 10%, rgba(76, 148, 218, 0.55) 0, transparent 32%), radial-gradient(circle at 92% 6%, rgba(30, 115, 200, 0.4) 0, transparent 30%), radial-gradient(circle at 82% 92%, rgba(159, 196, 234, 0.7) 0, transparent 34%), radial-gradient(circle at 10% 90%, rgba(15, 42, 74, 0.22) 0, transparent 30%), #C8CFD9; background-attachment: fixed;}
header[data-testid="stHeader"] {background: transparent;}
#MainMenu, footer, .stDeployButton {visibility: hidden;}
::-webkit-scrollbar {width: 10px; height: 10px;}
::-webkit-scrollbar-thumb {background: rgba(30, 115, 200, 0.45); border-radius: 10px;}
@keyframes rise {from {opacity: 0; transform: translateY(16px);} to {opacity: 1; transform: none;}}
@keyframes pulse {0% {box-shadow: 0 0 0 0 rgba(30, 115, 200, 0.55);} 70% {box-shadow: 0 0 0 10px rgba(30, 115, 200, 0);} 100% {box-shadow: 0 0 0 0 rgba(30, 115, 200, 0);}}
[data-testid="stMainBlockContainer"] {background: radial-gradient(circle at 6% 3%, rgba(76, 148, 218, 0.3), transparent 28%), radial-gradient(circle at 97% 18%, rgba(30, 115, 200, 0.2), transparent 30%), radial-gradient(circle at 50% 100%, rgba(159, 196, 234, 0.5), transparent 35%), linear-gradient(160deg, #F4F7FB, #E6ECF4); border-radius: 30px; max-width: 1500px !important; margin: 1rem auto 2rem auto; padding: 1.6rem 2rem 2.2rem 2rem !important; border: 1px solid rgba(255, 255, 255, 0.8); box-shadow: 0 24px 60px rgba(25, 40, 65, 0.22);}
[data-testid="stMainBlockContainer"] [data-testid="stHorizontalBlock"] {flex-wrap: wrap; row-gap: 0.85rem;}
[data-testid="stMainBlockContainer"] [data-testid="stColumn"], [data-testid="stMainBlockContainer"] [data-testid="column"] {min-width: min(165px, 100%) !important;}
@media (max-width: 900px) {[data-testid="stMainBlockContainer"] {padding: 1.2rem 1rem 1.6rem 1rem !important; border-radius: 22px;}}
[data-testid="stSidebar"] {background: linear-gradient(180deg, rgba(249, 251, 254, 0.88), rgba(231, 238, 248, 0.82)); backdrop-filter: blur(18px); -webkit-backdrop-filter: blur(18px); border-right: 1px solid rgba(255, 255, 255, 0.8); box-shadow: 6px 0 30px rgba(31, 60, 110, 0.1);}
[data-testid="stSidebarCollapseButton"], [data-testid="stSidebarCollapseButton"] button {opacity: 1 !important; visibility: visible !important;}
[data-testid="stSidebarCollapseButton"] button, [data-testid="stExpandSidebarButton"] {background: #1E73C8 !important; border-radius: 12px !important; box-shadow: 0 0 18px rgba(30, 115, 200, 0.45);}
[data-testid="stSidebarCollapseButton"] svg, [data-testid="stExpandSidebarButton"] svg {color: #FFFFFF !important; fill: #FFFFFF !important;}
.stButton button, .stDownloadButton button {background: rgba(255, 255, 255, 0.6); border: 1px solid rgba(255, 255, 255, 0.9); border-radius: 12px; color: #0F1D33; font-weight: 600; transition: all 0.25s ease;}
.stButton button:hover, .stDownloadButton button:hover {border-color: #1E73C8; color: #1E73C8; box-shadow: 0 0 0 3px rgba(30, 115, 200, 0.15), 0 8px 20px rgba(30, 115, 200, 0.25); transform: translateY(-2px);}
.st-key-nav button {justify-content: flex-start !important; text-align: left !important; border: none !important; padding: 0.6rem 1rem !important; border-radius: 12px; box-shadow: none; transform: none;}
.st-key-nav button > div, .st-key-nav button [data-testid="stMarkdownContainer"] {width: 100%; justify-content: flex-start !important; text-align: left !important;}
.st-key-nav button p {font-size: 1rem; font-weight: 600; text-align: left !important; width: 100%;}
.st-key-nav button [data-testid="stIconMaterial"] {font-size: 1.25rem; margin-right: 0.5rem;}
.st-key-nav [data-testid="stBaseButton-secondary"] {background: transparent; color: #26354F;}
.st-key-nav [data-testid="stBaseButton-secondary"]:hover {background: rgba(30, 115, 200, 0.1); color: #1E73C8; box-shadow: inset 3px 0 0 #1E73C8; transform: translateX(3px);}
.st-key-nav [data-testid="stBaseButton-primary"] {background: linear-gradient(135deg, #1E73C8, #4C94DA); box-shadow: 0 8px 22px rgba(30, 115, 200, 0.45), 0 0 18px rgba(76, 148, 218, 0.5);}
.st-key-nav [data-testid="stBaseButton-primary"] p, .st-key-nav [data-testid="stBaseButton-primary"] span {color: #FFFFFF;}
div[data-baseweb="input"] {border-radius: 999px; background: rgba(255, 255, 255, 0.6); border: 1px solid rgba(255, 255, 255, 0.9); transition: all 0.25s ease;}
div[data-baseweb="input"] > div {background: transparent;}
div[data-baseweb="input"]:focus-within {border-color: #1E73C8; box-shadow: 0 0 0 3px rgba(30, 115, 200, 0.22), 0 0 20px rgba(30, 115, 200, 0.28);}
div[data-baseweb="select"] > div {background: rgba(255, 255, 255, 0.6); border: 1px solid rgba(255, 255, 255, 0.9); border-radius: 12px; transition: all 0.25s ease;}
div[data-baseweb="select"] > div:hover {border-color: #1E73C8; box-shadow: 0 0 14px rgba(30, 115, 200, 0.2);}
[class*="st-key-panel_"], .kpi {background: linear-gradient(145deg, rgba(224, 231, 242, 0.8), rgba(204, 214, 230, 0.62)); backdrop-filter: blur(16px) saturate(140%); -webkit-backdrop-filter: blur(16px) saturate(140%); border: 1px solid rgba(255, 255, 255, 0.75); box-shadow: 0 10px 30px rgba(31, 60, 110, 0.13), inset 0 1px 0 rgba(255, 255, 255, 0.85); animation: rise 0.55s cubic-bezier(0.2, 0.7, 0.2, 1); transition: transform 0.3s ease, box-shadow 0.3s ease, border-color 0.3s ease;}
[class*="st-key-panel_"] {border-radius: 20px; padding: 18px 22px 22px 22px;}
[class*="st-key-panel_"]:hover, .kpi:hover {transform: translateY(-3px); border-color: rgba(30, 115, 200, 0.4); box-shadow: 0 20px 46px rgba(30, 115, 200, 0.22), 0 0 0 1px rgba(30, 115, 200, 0.18), inset 0 1px 0 rgba(255, 255, 255, 0.9);}
.brand {display: flex; align-items: center; gap: 12px; margin-bottom: 14px;}
.brand-logo {width: 42px; height: 42px; border-radius: 14px; background: linear-gradient(135deg, #1E73C8, #4C94DA); display: flex; align-items: center; justify-content: center; box-shadow: 0 0 22px rgba(30, 115, 200, 0.5);}
.brand-name {font-weight: 800; font-size: 1.1rem; color: #0F1D33; line-height: 1.1;}
.brand-sub {font-size: 0.76rem; color: #3F4C66; letter-spacing: 0.05em;}
.side-h {font-size: 0.78rem; text-transform: uppercase; letter-spacing: 0.09em; color: #3F4C66; font-weight: 800; margin: 16px 0 6px 0;}
.legend {background: rgba(255, 255, 255, 0.55); border: 1px solid rgba(255, 255, 255, 0.9); border-radius: 14px; padding: 14px 16px 16px 16px; font-size: 0.92rem; color: #0F1D33; line-height: 1.9;}
.lg {display: inline-block; width: 12px; height: 12px; border-radius: 4px; margin-right: 8px; vertical-align: middle;}
.topr {display: flex; justify-content: flex-end; align-items: center; gap: 12px; flex-wrap: wrap; padding-top: 2px;}
.pill {display: inline-flex; align-items: center; gap: 9px; white-space: nowrap; background: rgba(255, 255, 255, 0.6); border: 1px solid rgba(255, 255, 255, 0.9); color: #0F1D33; padding: 9px 16px; border-radius: 999px; font-size: 0.88rem; font-weight: 600; box-shadow: 0 6px 16px rgba(31, 60, 110, 0.1);}
.dot {width: 9px; height: 9px; border-radius: 50%; background: #1E73C8; animation: pulse 2s infinite;}
.avatar {width: 40px; height: 40px; border-radius: 50%; background: linear-gradient(135deg, #1E73C8, #4C94DA); color: #FFFFFF; font-weight: 800; display: inline-flex; align-items: center; justify-content: center; box-shadow: 0 0 20px rgba(30, 115, 200, 0.45);}
.hero-t {font-size: 1.9rem; font-weight: 800; color: #0F1D33; letter-spacing: -0.02em; line-height: 1.15; margin-top: 6px;}
.hero-s {color: #3F4C66; font-size: 1rem; margin-top: 6px; max-width: 950px; line-height: 1.5;}
.chips {margin: 10px 0 12px 0;}
.chip {display: inline-block; background: rgba(255, 255, 255, 0.6); border: 1px solid rgba(255, 255, 255, 0.9); color: #3F4C66; padding: 6px 14px; border-radius: 999px; font-size: 0.88rem; margin: 0 8px 8px 0; transition: all 0.25s ease;}
.chip:hover {border-color: #1E73C8; box-shadow: 0 0 14px rgba(30, 115, 200, 0.25);}
.chip b {color: #0F1D33; font-weight: 700;}
.kpi {border-radius: 18px; padding: 14px 18px 16px 18px; height: 100%; position: relative;}
[data-testid="stColumn"]:has(.kpi) :is([data-testid="stVerticalBlock"], [data-testid="stElementContainer"], [data-testid="stMarkdown"], [data-testid="stMarkdown"] > div, [data-testid="stMarkdownContainer"]) {height: 100%;}
.kpi.main {background: linear-gradient(135deg, #1E73C8, #4C94DA); border: none; box-shadow: 0 14px 32px rgba(30, 115, 200, 0.4), 0 0 28px rgba(76, 148, 218, 0.4);}
.kpi-l {font-size: 0.78rem; text-transform: uppercase; letter-spacing: 0.07em; color: #3F4C66; font-weight: 700; padding-right: 62px; line-height: 1.4;}
.kpi-v {font-size: 2.15rem; font-weight: 800; color: #0F1D33; line-height: 1.15; margin-top: 6px; letter-spacing: -0.03em;}
.kpi-s {font-size: 0.88rem; color: #3F4C66; margin-top: 3px; line-height: 1.4;}
.kpi.main .kpi-l, .kpi.main .kpi-s {color: rgba(255, 255, 255, 0.95);}
.kpi.main .kpi-v {color: #FFFFFF;}
.alert {display: inline-block; background: #F39C3D; color: #FFFFFF; font-weight: 700; font-size: 0.78rem; padding: 4px 12px; border-radius: 999px; box-shadow: 0 0 16px rgba(243, 156, 61, 0.6);}
.kpi .alert {position: absolute; top: 12px; right: 14px;}
.ph {display: flex; justify-content: space-between; align-items: flex-start; gap: 12px; flex-wrap: wrap; margin-bottom: 8px;}
.pt {font-size: 1.15rem; font-weight: 800; color: #0F1D33;}
.ps {font-size: 0.92rem; color: #3F4C66; margin-top: 2px; line-height: 1.45;}
.pr {display: flex; align-items: center; gap: 12px; text-align: right;}
.big {font-size: 2.2rem; font-weight: 800; color: #0F1D33; line-height: 1; letter-spacing: -0.03em;}
.big small {font-size: 0.95rem; font-weight: 600; color: #3F4C66; margin-left: 6px; letter-spacing: 0;}
.ins {display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; margin-top: 6px;}
.ins-i {background: rgba(255, 255, 255, 0.6); border: 1px solid rgba(255, 255, 255, 0.9); border-radius: 14px; padding: 14px 16px 16px 16px; border-top: 4px solid #1E73C8; transition: all 0.3s ease;}
.ins-i:hover {transform: translateY(-3px); box-shadow: 0 12px 28px rgba(30, 115, 200, 0.2);}
.ins-i.b {border-top-color: #93A3BA;}
.ins-i.c {border-top-color: #F39C3D;}
.ins-i.d {border-top-color: #0F2A4A;}
.ins-h {font-size: 0.78rem; text-transform: uppercase; letter-spacing: 0.08em; color: #3F4C66; font-weight: 800; margin-bottom: 8px;}
.ins-t {font-size: 0.95rem; color: #0F1D33; line-height: 1.6;}
.flow {display: flex; gap: 10px; align-items: stretch; flex-wrap: wrap;}
.node {flex: 1; min-width: 150px; background: rgba(255, 255, 255, 0.6); border: 1px solid rgba(255, 255, 255, 0.9); border-radius: 14px; padding: 14px 16px 18px 16px; transition: all 0.3s ease;}
.node:hover {transform: translateY(-3px); box-shadow: 0 12px 28px rgba(30, 115, 200, 0.2);}
.node-t {font-weight: 800; color: #0F2A4A; font-size: 1rem;}
.node-d {font-size: 0.9rem; color: #3F4C66; margin-top: 5px; line-height: 1.5;}
.arrow {align-self: center; color: #1E73C8; font-weight: 800; font-size: 1.2rem;}
.tbl {width: 100%; border-collapse: separate; border-spacing: 0; font-size: 0.98rem; border-radius: 14px; overflow: hidden; margin-bottom: 6px;}
.tbl th {background: rgba(170, 186, 210, 0.75); color: #0F1D33; text-align: left; padding: 10px 12px; font-weight: 800; font-size: 0.86rem;}
.tbl td {padding: 9px 12px; color: #0F1D33; transition: background 0.2s ease;}
.tbl tbody tr:nth-child(odd) td {background: rgba(255, 255, 255, 0.55);}
.tbl tbody tr:nth-child(even) td {background: rgba(196, 208, 226, 0.5);}
.tbl tbody tr:hover td {background: rgba(30, 115, 200, 0.18);}
.badge {display: inline-block; padding: 4px 12px; border-radius: 999px; font-size: 0.82rem; font-weight: 700;}
.b-ok {background: rgba(30, 115, 200, 0.18); color: #0F3F73;}
.b-bad {background: rgba(243, 156, 61, 0.28); color: #8A4A05;}
.b-info {background: rgba(147, 163, 186, 0.35); color: #1F2A40;}
.note {font-size: 0.9rem; color: #3F4C66; margin-top: 8px; line-height: 1.55;}
.callout {display: flex; gap: 14px; align-items: flex-start; border-radius: 16px; padding: 18px 22px 20px 22px; margin: 6px 0 16px 0; border: 1px solid rgba(183, 198, 218, 0.9); background: rgba(226, 236, 248, 0.8);}
.callout.warn, .callout.err {background: rgba(252, 235, 214, 0.85); border-color: #F2C890;}
.callout-i {flex-shrink: 0; width: 34px; height: 34px; border-radius: 50%; background: #1E73C8; color: #FFFFFF; font-weight: 800; display: flex; align-items: center; justify-content: center; box-shadow: 0 0 14px rgba(30, 115, 200, 0.4);}
.callout.warn .callout-i, .callout.err .callout-i {background: #F39C3D; box-shadow: 0 0 14px rgba(243, 156, 61, 0.5);}
.callout-t {font-weight: 800; color: #0F2A4A; font-size: 1.02rem;}
.callout-d {color: #0F1D33; font-size: 0.96rem; margin-top: 3px; line-height: 1.55;}
@media (max-width: 1100px) {.ins {grid-template-columns: repeat(2, 1fr);}}
@media (max-width: 640px) {.ins {grid-template-columns: 1fr;} .hero-t {font-size: 1.6rem;}}
</style>
"""

SHIELD = (
    '<svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" stroke-width="2" '
    'stroke-linecap="round" stroke-linejoin="round"><path d="M12 3l8 3v6c0 4.5-3.2 8-8 9-4.8-1-8-4.5-8-9V6l8-3z"/>'
    '<path d="M9 12l2 2 4-4"/></svg>'
)


def inject_css():
    st.markdown(CSS, unsafe_allow_html=True)


def idn(n):
    return f"{int(round(float(n))):,}".replace(",", ".")


def dec(x, d=1):
    return f"{float(x):.{d}f}".replace(".", ",")


def esc(x):
    return html.escape(str(x))


def brand():
    return (
        f'<div class="brand"><div class="brand-logo">{SHIELD}</div><div><div class="brand-name">Garda Aksara Siber</div>'
        '<div class="brand-sub">CYBER RISK DASHBOARD</div></div></div>'
    )


def legend():
    items = [
        (BLUE, "Biru: data utama"),
        (NAVY, "Biru tua: bagian berisiko (ransomware, produk EOL)"),
        (BLUE_LIGHT, "Biru muda: belum pasti"),
        (SLATE, "Abu-abu: tidak ada data atau tidak cocok"),
        (ORANGE, "Oranye: label peringatan"),
    ]
    body = "".join(f'<div><span class="lg" style="background:{c}"></span>{t}</div>' for c, t in items)
    return f'<div class="legend">{body}</div>'


def hero(title, sub):
    return f'<div class="hero-t">{title}</div><div class="hero-s">{sub}</div>'


def chips(items):
    return '<div class="chips">' + "".join(f'<span class="chip">{esc(k)} <b>{esc(v)}</b></span>' for k, v in items) + "</div>"


def kpi(label, value, sub="", variant=""):
    tag = '<span class="alert">Risiko</span>' if variant == "hot" else ""
    cls = "main" if variant == "main" else ""
    return f'<div class="kpi {cls}">{tag}<div class="kpi-l">{label}</div><div class="kpi-v">{value}</div><div class="kpi-s">{sub}</div></div>'


def head(title, sub="", pill="", big=""):
    s = f'<div class="ps">{sub}</div>' if sub else ""
    p = f'<span class="alert">{pill}</span>' if pill else ""
    b = f'<div class="big">{big}</div>' if big else ""
    return f'<div class="ph"><div><div class="pt">{title}</div>{s}</div><div class="pr">{p}{b}</div></div>'


def insight(apa, mengapa, dampak, rek):
    cells = [("", "Apa yang terjadi", apa), ("b", "Mengapa terjadi", mengapa), ("c", "Apa dampaknya", dampak), ("d", "Rekomendasi", rek)]
    return '<div class="ins">' + "".join(f'<div class="ins-i {c}"><div class="ins-h">{h}</div><div class="ins-t">{t}</div></div>' for c, h, t in cells) + "</div>"


def callout(kind, title, text):
    icon = {"info": "i", "warn": "!", "err": "×"}[kind]
    return f'<div class="callout {kind}"><div class="callout-i">{icon}</div><div><div class="callout-t">{title}</div><div class="callout-d">{text}</div></div></div>'


def badge(text, kind="ok"):
    return f'<span class="badge b-{kind}">{esc(text)}</span>'


def table(headers, rows):
    head_html = "".join(f"<th>{h}</th>" for h in headers)
    body = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f'<table class="tbl"><thead><tr>{head_html}</tr></thead><tbody>{body}</tbody></table>'


def flow(nodes):
    parts = []
    for i, (t, d) in enumerate(nodes):
        parts.append(f'<div class="node"><div class="node-t">{t}</div><div class="node-d">{d}</div></div>')
        if i < len(nodes) - 1:
            parts.append('<div class="arrow">➜</div>')
    return f'<div class="flow">{"".join(parts)}</div>'


def style_fig(fig, h=340, legend=True):
    fig.update_layout(
        template="plotly_white",
        height=int(h * 0.86),
        margin=dict(l=8, r=8, t=40, b=8),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Plus Jakarta Sans, Segoe UI, sans-serif", color=TEXT, size=13),
        showlegend=legend,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, font=dict(size=12, color=TEXT)),
        hoverlabel=dict(bgcolor=NAVY, font_color="#FFFFFF", font_size=13),
        bargap=0.3,
        separators=",.",
        transition=dict(duration=500, easing="cubic-in-out"),
    )
    fig.update_xaxes(showgrid=False, linecolor="#8E9DB5", zeroline=False, tickfont=dict(size=12, color=TEXT), title_font=dict(size=13, color=TEXT))
    fig.update_yaxes(gridcolor="#B9C5D6", zeroline=False, tickfont=dict(size=12, color=TEXT), title_font=dict(size=13, color=TEXT))
    return fig