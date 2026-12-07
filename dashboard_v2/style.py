import html

import plotly.io as pio
import streamlit as st

# template diset sekali di sini; menyetelnya di setiap grafik memakan sekitar 30 ms per grafik
pio.templates.default = "plotly_white"

PANEL = "#FFFFFF"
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
VENDOR = [BLUE, "#17A2A0", "#7B5CC4", NAVY, "#4FA34A", "#D0507E", "#6FB7E8"]
STATUS = {"Sudah EOL": NAVY, "Belum EOL": BLUE, "Tidak ditandai EOL": BLUE_LIGHT, "Tidak cocok ke lifecycle": SLATE}

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:opsz,wght@14..32,400..800&family=Manrope:wght@500;600;700;800&display=swap');
html {font-size: 15px;}
html, body, .stApp, .stMarkdown, [data-testid="stSidebar"], button, input, textarea, [data-baseweb] {font-family: 'Inter', 'Segoe UI', system-ui, sans-serif; color: #0F1D33; font-feature-settings: 'cv11', 'ss01'; -webkit-font-smoothing: antialiased; -moz-osx-font-smoothing: grayscale;}
.stApp {background: radial-gradient(circle at 8% 10%, rgba(76, 148, 218, 0.55) 0, transparent 32%), radial-gradient(circle at 92% 6%, rgba(30, 115, 200, 0.4) 0, transparent 30%), radial-gradient(circle at 82% 92%, rgba(159, 196, 234, 0.7) 0, transparent 34%), radial-gradient(circle at 10% 90%, rgba(15, 42, 74, 0.22) 0, transparent 30%), #C8CFD9;}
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
[data-testid="stSidebar"] {background: linear-gradient(180deg, rgba(249, 251, 254, 0.88), rgba(231, 238, 248, 0.82)); border-right: 1px solid rgba(255, 255, 255, 0.8); box-shadow: 6px 0 30px rgba(31, 60, 110, 0.1);}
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
[class*="st-key-panel_"], .kpi {background: linear-gradient(145deg, rgba(228, 234, 244, 0.95), rgba(210, 219, 233, 0.9)); border: 1px solid rgba(255, 255, 255, 0.75); box-shadow: 0 8px 22px rgba(31, 60, 110, 0.12), inset 0 1px 0 rgba(255, 255, 255, 0.85); animation: rise 0.4s ease-out; transition: box-shadow 0.2s ease, border-color 0.2s ease;}
[class*="st-key-panel_"] {border-radius: 20px; padding: 20px 26px 26px 26px;}
[data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [data-testid="stLayoutWrapper"]:last-child:has(> [class*="st-key-panel_"]) {flex-grow: 1;}
[data-testid="stLayoutWrapper"] > [class*="st-key-panel_"] {flex: 1 1 auto; align-self: stretch;}
[class*="st-key-panel_"]:hover, .kpi:hover {border-color: rgba(30, 115, 200, 0.4); box-shadow: 0 20px 46px rgba(30, 115, 200, 0.22), 0 0 0 1px rgba(30, 115, 200, 0.18), inset 0 1px 0 rgba(255, 255, 255, 0.9);}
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
.chips {margin: 10px 0 12px 0; font-size: 0.88rem; color: #3F4C66;}
.chips-l {font-weight: 800; text-transform: uppercase; letter-spacing: 0.07em; font-size: 0.74rem; margin-right: 10px;}
.chip {display: inline-block; color: #3F4C66; padding: 2px 0; margin: 0 16px 6px 0; font-size: 0.88rem; cursor: default;}
.chip::before {content: ""; display: inline-block; width: 6px; height: 6px; border-radius: 50%; background: #93A3BA; margin-right: 7px; vertical-align: middle;}
.chip b {color: #0F1D33; font-weight: 700;}
.kpi {border-radius: 18px; padding: 16px 20px 20px 20px; height: 100%; position: relative;}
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
.ins-i {background: rgba(255, 255, 255, 0.6); border: 1px solid rgba(255, 255, 255, 0.9); border-radius: 14px; padding: 16px 18px 20px 18px; border-top: 4px solid #1E73C8; transition: all 0.3s ease;}
.ins-i:hover {box-shadow: 0 12px 28px rgba(30, 115, 200, 0.2);}
.ins-i.b {border-top-color: #93A3BA;}
.ins-i.c {border-top-color: #F39C3D;}
.ins-i.d {border-top-color: #0F2A4A;}
.ins-h {font-size: 0.95rem; color: #0F1D33; font-weight: 800; margin-bottom: 8px;}
.ins-t {font-size: 0.95rem; color: #0F1D33; line-height: 1.6;}
.flow {display: flex; gap: 10px; align-items: stretch; flex-wrap: wrap;}
.node {flex: 1; min-width: 150px; background: rgba(255, 255, 255, 0.6); border: 1px solid rgba(255, 255, 255, 0.9); border-radius: 14px; padding: 14px 16px 18px 16px; transition: all 0.3s ease;}
.node:hover {box-shadow: 0 12px 28px rgba(30, 115, 200, 0.2);}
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
.tip {display: inline-flex; align-items: center; justify-content: center; width: 17px; height: 17px; border-radius: 50%; background: rgba(30, 115, 200, 0.16); color: #0F3F73; font-size: 0.72rem; font-weight: 800; margin-left: 6px; cursor: help; position: relative; vertical-align: middle; text-transform: none; letter-spacing: 0;}
.kpi.main .tip {background: rgba(255, 255, 255, 0.3); color: #FFFFFF;}
.tip:hover::after {content: attr(data-tip); position: absolute; left: 50%; top: 24px; transform: translateX(-50%); width: 240px; background: #0F2A4A; color: #FFFFFF; font-size: 0.82rem; font-weight: 500; line-height: 1.45; padding: 9px 12px; border-radius: 10px; z-index: 1000; box-shadow: 0 8px 20px rgba(15, 42, 74, 0.3); white-space: normal; text-align: left;}
.about {font-size: 0.95rem; color: #0F1D33; line-height: 1.6; background: rgba(255, 255, 255, 0.55); border: 1px solid rgba(255, 255, 255, 0.9); border-left: 4px solid #1E73C8; border-radius: 14px; padding: 12px 18px; margin: 4px 0 14px 0;}
.found {font-size: 0.9rem; color: #0F3F73; background: rgba(30, 115, 200, 0.12); border-radius: 10px; padding: 7px 12px; margin: 2px 0 10px 0;}
[data-testid="stSidebar"] [data-testid="stSlider"] label {margin-bottom: 12px;}
.stApp[data-test-script-state="running"]::after {content: "Memuat data..."; position: fixed; top: 14px; left: 50%; transform: translateX(-50%); z-index: 100000; background: #0F2A4A; color: #FFFFFF; font-weight: 700; font-size: 0.9rem; padding: 8px 18px; border-radius: 999px; box-shadow: 0 8px 22px rgba(15, 42, 74, 0.35);}
@media (max-width: 1100px) {.ins {grid-template-columns: repeat(2, 1fr);}}
@media (max-width: 640px) {.ins {grid-template-columns: 1fr;} .hero-t {font-size: 1.6rem;}}

/* ===== v2: tampilan premium (glass ringan tanpa blur di panel besar agar scroll tetap cepat) ===== */
:root {--navy: #0B1F3A; --blue: #1E73C8; --sky: #4C94DA; --glow: rgba(76, 148, 218, 0.45); --line: rgba(255, 255, 255, 0.75); --ease: cubic-bezier(0.22, 1, 0.36, 1);}
.stApp {background:
  radial-gradient(1100px 700px at 8% -8%, rgba(76, 148, 218, 0.55), transparent 60%),
  radial-gradient(900px 650px at 100% 0%, rgba(123, 92, 196, 0.42), transparent 62%),
  radial-gradient(1000px 750px at 75% 110%, rgba(23, 162, 160, 0.32), transparent 62%),
  radial-gradient(700px 500px at 30% 70%, rgba(30, 115, 200, 0.22), transparent 65%),
  linear-gradient(160deg, #040B19 0%, #081B38 45%, #0C2850 100%);}
.stApp::before {content: ""; position: fixed; inset: 0; pointer-events: none; z-index: 0; opacity: 0.5;
  background-image: radial-gradient(rgba(255, 255, 255, 0.35) 0.6px, transparent 0.6px); background-size: 26px 26px;
  -webkit-mask-image: radial-gradient(ellipse at 50% 0%, #000 0%, transparent 70%); mask-image: radial-gradient(ellipse at 50% 0%, #000 0%, transparent 70%);}
header[data-testid="stHeader"] {color: #E6EEF8;}
header[data-testid="stHeader"] button, header[data-testid="stHeader"] span, header[data-testid="stHeader"] svg {color: #E6EEF8 !important; fill: #E6EEF8;}
[data-testid="stMainBlockContainer"] {position: relative; background:
  radial-gradient(800px 400px at 0% 0%, rgba(76, 148, 218, 0.26), transparent 60%),
  radial-gradient(700px 420px at 100% 30%, rgba(123, 92, 196, 0.18), transparent 60%),
  radial-gradient(800px 500px at 50% 100%, rgba(23, 162, 160, 0.16), transparent 60%),
  linear-gradient(160deg, rgba(250, 252, 255, 0.97), rgba(236, 242, 250, 0.95));
  border: 1px solid rgba(255, 255, 255, 0.45); border-radius: 30px;
  box-shadow: 0 0 0 1px rgba(255, 255, 255, 0.06), 0 40px 100px rgba(0, 0, 0, 0.38), 0 0 80px rgba(76, 148, 218, 0.22), inset 0 1px 0 #FFFFFF;}
[data-testid="stSidebar"] {background: linear-gradient(180deg, rgba(250, 252, 255, 0.90), rgba(232, 240, 250, 0.84)); backdrop-filter: blur(24px) saturate(170%); -webkit-backdrop-filter: blur(24px) saturate(170%); border-right: 1px solid rgba(255, 255, 255, 0.4); box-shadow: 10px 0 50px rgba(0, 0, 0, 0.25);}
.brand-logo {background: linear-gradient(135deg, #0B1F3A, #1E73C8 70%, #4C94DA); box-shadow: 0 0 0 1px rgba(255, 255, 255, 0.6) inset, 0 8px 22px rgba(30, 115, 200, 0.35);}
.brand-sub {color: #6B7A93; letter-spacing: 0.14em; font-size: 0.68rem; font-weight: 700;}

/* navigasi */
.st-key-nav button {transition: background 0.35s var(--ease), color 0.35s var(--ease), box-shadow 0.35s var(--ease), transform 0.35s var(--ease) !important;}
.st-key-nav [data-testid="stBaseButton-primary"] {background: linear-gradient(135deg, #0B1F3A, #1E5FA8); box-shadow: 0 8px 22px rgba(15, 42, 74, 0.25), 0 0 22px rgba(76, 148, 218, 0.35);}
.st-key-nav [data-testid="stBaseButton-secondary"]:hover {background: rgba(30, 115, 200, 0.08); color: #0B1F3A; box-shadow: inset 3px 0 0 var(--blue); transform: translateX(4px);}

/* tombol dan input */
.stButton button, .stDownloadButton button {background: linear-gradient(180deg, rgba(255, 255, 255, 0.95), rgba(244, 247, 252, 0.9)); border: 1px solid #D7E0EC; box-shadow: 0 1px 2px rgba(15, 42, 74, 0.06); transition: all 0.35s var(--ease);}
.stButton button:hover, .stDownloadButton button:hover {transform: translateY(-1px); border-color: var(--sky); color: var(--blue); box-shadow: 0 0 0 3px rgba(30, 115, 200, 0.12), 0 8px 20px rgba(30, 115, 200, 0.18);}
.stButton button:active, .stDownloadButton button:active {transform: translateY(0) scale(0.98);}
div[data-baseweb="input"], div[data-baseweb="select"] > div {background: rgba(255, 255, 255, 0.85); border: 1px solid #D7E0EC; transition: all 0.35s var(--ease);}
div[data-baseweb="input"]:focus-within {border-color: var(--blue); box-shadow: 0 0 0 4px rgba(30, 115, 200, 0.14), 0 0 24px rgba(76, 148, 218, 0.30);}

/* filter ransomware: semua kotak berbentuk sama */
[role="radiogroup"] {display: flex !important; flex-wrap: wrap; gap: 6px;}
button[data-variant="segmented_control"] {border-radius: 999px !important; margin: 0 !important; border: 1px solid #D7E0EC !important; background: rgba(255, 255, 255, 0.9) !important; color: #26354F !important; padding: 5px 15px !important; min-height: 34px; transition: all 0.35s var(--ease);}
button[data-variant="segmented_control"]:hover {border-color: var(--sky) !important; color: var(--blue) !important; box-shadow: 0 0 0 3px rgba(30, 115, 200, 0.10);}
button[data-variant="segmented_control"][data-selected="true"] {background: linear-gradient(135deg, #0B1F3A, #1E5FA8) !important; border-color: transparent !important; color: #FFFFFF !important; box-shadow: 0 4px 14px rgba(30, 115, 200, 0.35), 0 0 16px rgba(76, 148, 218, 0.35);}
button[data-variant="segmented_control"][data-selected="true"] * {color: #FFFFFF !important;}

/* penghitung vendor dan tag ringkas */
.vcount {display: flex; align-items: flex-start; gap: 8px; font-size: 0.76rem; line-height: 1.35; color: #5A6883; margin: -6px 0 10px 2px;}
.vcount .vbar {flex: 0 0 48px; margin-top: 6px;}
.vbar {display: inline-block; width: 64px; height: 5px; border-radius: 9px; background: #DCE4EF; overflow: hidden;}
.vbar span {display: block; height: 100%; border-radius: 9px; background: linear-gradient(90deg, #1E73C8, #4C94DA); box-shadow: 0 0 8px rgba(76, 148, 218, 0.6); transition: width 0.45s var(--ease);}
[data-testid="stSidebar"] [data-baseweb="tag"] {background: linear-gradient(135deg, #0B1F3A, #1E5FA8) !important; border-radius: 999px !important; font-size: 0.76rem; height: 24px; margin: 2px 3px 2px 0 !important; box-shadow: 0 2px 8px rgba(15, 42, 74, 0.2);}
[data-testid="stSidebar"] [data-baseweb="tag"] span {color: #FFFFFF !important;}

/* tipografi: Manrope untuk judul dan angka, Inter untuk teks */
.stApp :is(p, div, span, label, li, td, th, input, button, textarea, small, b, strong, a, h1, h2, h3, h4) {font-family: 'Inter', 'Segoe UI', system-ui, sans-serif;}
.stApp :is(.hero-t, .pt, .kpi-v, .big, .brand-name, .step-t, .node-t, .callout-t, .ins-h, .crumb b), .stApp :is(.pt, .kpi-v, .big) * {font-family: 'Manrope', 'Inter', 'Segoe UI', sans-serif;}
.stApp [data-testid="stIconMaterial"], .stApp [data-testid="stExpanderIcon"], .stApp [data-testid*="Icon"]:not(svg):not(:has(svg)), .stApp .material-symbols-rounded, .stApp [class*="material-symbols"] {font-family: 'Material Symbols Rounded' !important;}
.kpi-v, .big, .tbl td, .chip b, .pill {font-variant-numeric: tabular-nums;}
.hero-t {font-weight: 800; letter-spacing: -0.035em; line-height: 1.12;}
.hero-s {font-size: 1.02rem; line-height: 1.6; font-weight: 400;}
.pt {font-size: 1.12rem; font-weight: 800; letter-spacing: -0.015em;}
.ps {font-size: 0.9rem; line-height: 1.5;}
.kpi-l {font-size: 0.72rem; font-weight: 700; letter-spacing: 0.08em; line-height: 1.45;}
.kpi-v {font-size: 2.1rem; font-weight: 800; letter-spacing: -0.035em;}
.kpi-s {font-size: 0.84rem; line-height: 1.45;}
.big {font-weight: 800; letter-spacing: -0.035em;}
.ins-h {font-size: 0.92rem; font-weight: 800;}
.ins-t, .node-d, .callout-d, .about {line-height: 1.65;}
.tbl {font-size: 0.92rem;}
.tbl th {font-size: 0.78rem; text-transform: uppercase; letter-spacing: 0.06em; font-weight: 700;}
.st-key-nav button p {font-weight: 600; letter-spacing: -0.005em;}

/* tata letak: jarak kiri dan kanan seimbang, baris atas terisi */
[data-testid="stMainBlockContainer"] {width: calc(100% - 3rem) !important; max-width: 1480px !important; margin: 1.1rem auto 2rem auto !important; padding: 1.4rem 2.2rem 2.4rem 2.2rem !important;}
@media (max-width: 900px) {[data-testid="stMainBlockContainer"] {width: calc(100% - 1.2rem) !important; padding: 1rem 1rem 1.6rem 1rem !important;}}
.crumb {display: flex; align-items: center; gap: 10px; height: 100%; min-height: 42px; font-size: 0.86rem; color: #6B7A93;}
.crumb b {color: #0B1F3A; font-weight: 700;}
.crumb .sep {color: #A9B6C8;}
.crumb .home {display: inline-flex; width: 30px; height: 30px; border-radius: 10px; align-items: center; justify-content: center; background: rgba(30, 115, 200, 0.10); color: #1E73C8; font-weight: 800;}

/* judul halaman */
.eyebrow {display: inline-flex; align-items: center; gap: 8px; font-size: 0.7rem; font-weight: 800; letter-spacing: 0.18em; text-transform: uppercase; color: var(--blue); margin-top: 4px;}
.eyebrow::before {content: ""; width: 8px; height: 8px; border-radius: 50%; background: var(--blue); box-shadow: 0 0 0 4px rgba(30, 115, 200, 0.15), 0 0 12px var(--glow);}
.hero-t {font-size: 2.05rem; letter-spacing: -0.03em; background: linear-gradient(90deg, #0B1F3A, #1E5FA8); -webkit-background-clip: text; background-clip: text; color: transparent;}
.hero-s {color: #4A5873;}

/* banner judul aurora */
.hero-box {position: relative; overflow: hidden; margin: 6px 0 16px 0; padding: 26px 32px 28px 32px; border-radius: 24px; border: 1px solid rgba(255, 255, 255, 0.14);
  background: radial-gradient(520px 260px at 0% 0%, rgba(76, 148, 218, 0.60), transparent 62%), radial-gradient(480px 280px at 100% 0%, rgba(123, 92, 196, 0.50), transparent 62%), radial-gradient(520px 300px at 75% 130%, rgba(23, 162, 160, 0.45), transparent 62%), linear-gradient(135deg, #061229 0%, #0B2550 60%, #10356E 100%);
  box-shadow: 0 22px 50px rgba(8, 27, 56, 0.35), 0 0 46px rgba(76, 148, 218, 0.22), inset 0 1px 0 rgba(255, 255, 255, 0.18); animation: rise 0.6s var(--ease) both;}
.hero-box::after {content: ""; position: absolute; inset: 0; pointer-events: none; background-image: radial-gradient(rgba(255, 255, 255, 0.28) 0.7px, transparent 0.7px); background-size: 22px 22px; -webkit-mask-image: linear-gradient(90deg, transparent 0%, #000 60%); mask-image: linear-gradient(90deg, transparent 0%, #000 60%); opacity: 0.6;}
.hero-box::before {content: ""; position: absolute; right: -80px; top: -120px; width: 320px; height: 320px; border-radius: 50%; background: radial-gradient(circle, rgba(140, 196, 250, 0.35), transparent 70%); filter: blur(10px);}
.hero-box .eyebrow {color: #9CCBF5;}
.hero-box .eyebrow::before {background: #7CC0FF; box-shadow: 0 0 0 4px rgba(124, 192, 255, 0.18), 0 0 14px rgba(124, 192, 255, 0.8);}
.hero-box .hero-t {position: relative; z-index: 1; background: linear-gradient(90deg, #FFFFFF 0%, #CFE4FA 100%); -webkit-background-clip: text; background-clip: text; color: transparent; font-size: 2.15rem;}
.hero-box .hero-s {position: relative; z-index: 1; color: rgba(226, 236, 248, 0.88); max-width: 980px;}

/* kartu kaca */
[class*="st-key-panel_"], .kpi {background: linear-gradient(145deg, rgba(255, 255, 255, 0.88), rgba(255, 255, 255, 0.66)); border: 1px solid var(--line); box-shadow: 0 1px 1px rgba(15, 42, 74, 0.03), 0 12px 32px rgba(15, 42, 74, 0.07), inset 0 1px 0 rgba(255, 255, 255, 0.95); transition: box-shadow 0.45s var(--ease), border-color 0.45s var(--ease), transform 0.45s var(--ease); animation: rise 0.6s var(--ease) both;}
[class*="st-key-panel_"]:hover {border-color: rgba(76, 148, 218, 0.45); box-shadow: 0 1px 1px rgba(15, 42, 74, 0.03), 0 18px 44px rgba(30, 115, 200, 0.12), 0 0 0 1px rgba(76, 148, 218, 0.15), inset 0 1px 0 #FFFFFF;}
.kpi {backdrop-filter: blur(14px) saturate(150%); -webkit-backdrop-filter: blur(14px) saturate(150%); overflow: hidden;}
.kpi::before {content: ""; position: absolute; left: 0; top: 0; right: 0; height: 3px; background: linear-gradient(90deg, var(--blue), var(--sky), transparent);}
.kpi:hover {transform: translateY(-4px); border-color: rgba(76, 148, 218, 0.5); box-shadow: 0 20px 44px rgba(30, 115, 200, 0.16), 0 0 26px rgba(76, 148, 218, 0.22), inset 0 1px 0 #FFFFFF;}
.kpi.main {background: linear-gradient(140deg, #0B1F3A 0%, #143A6B 55%, #1E5FA8 100%); border: 1px solid rgba(255, 255, 255, 0.18); box-shadow: 0 16px 38px rgba(11, 31, 58, 0.32), 0 0 30px rgba(76, 148, 218, 0.30);}
.kpi.main::before {background: linear-gradient(90deg, rgba(255, 255, 255, 0.0), rgba(255, 255, 255, 0.55), rgba(255, 255, 255, 0.0)); background-size: 200% 100%; animation: sheen 4s linear infinite;}
.kpi.main::after {content: ""; position: absolute; right: -40px; top: -40px; width: 140px; height: 140px; border-radius: 50%; background: radial-gradient(circle, rgba(124, 182, 240, 0.45), transparent 70%);}
@keyframes sheen {from {background-position: 200% 0;} to {background-position: -200% 0;}}
.kpi-l {color: #5A6883; letter-spacing: 0.09em;}
.kpi-v {color: #0B1F3A; font-variant-numeric: tabular-nums;}
.kpi-s {color: #5A6883;}
.alert {box-shadow: 0 0 0 3px rgba(243, 156, 61, 0.15), 0 0 16px rgba(243, 156, 61, 0.45);}
.pt {color: #0B1F3A; letter-spacing: -0.01em;}
.ps {color: #5A6883;}
.big {color: #0B1F3A; font-variant-numeric: tabular-nums;}
.pill {background: rgba(255, 255, 255, 0.8); border: 1px solid var(--line); box-shadow: 0 4px 14px rgba(15, 42, 74, 0.06);}
.avatar {background: linear-gradient(135deg, #0B1F3A, #1E73C8); box-shadow: 0 0 0 3px rgba(255, 255, 255, 0.8), 0 6px 18px rgba(30, 115, 200, 0.35);}
.about {background: linear-gradient(135deg, rgba(255, 255, 255, 0.85), rgba(234, 242, 251, 0.75)); border: 1px solid var(--line); border-left: 4px solid var(--blue); box-shadow: 0 8px 24px rgba(15, 42, 74, 0.05);}
.ins-i, .node, .legend {background: rgba(255, 255, 255, 0.7); border: 1px solid var(--line); transition: all 0.4s var(--ease);}
.ins-i:hover, .node:hover {transform: translateY(-3px); box-shadow: 0 14px 30px rgba(30, 115, 200, 0.14);}
.tbl {border: 1px solid #E3E9F2;}
.tbl th {background: linear-gradient(180deg, #EEF3FA, #E6EDF7); color: #0B1F3A; letter-spacing: 0.02em;}
.tbl tbody tr:nth-child(odd) td {background: rgba(255, 255, 255, 0.92);}
.tbl tbody tr:nth-child(even) td {background: rgba(244, 247, 252, 0.92);}
.tbl tbody tr:hover td {background: #EAF2FB;}
.tbl td {border-top: 1px solid #EEF2F7;}
.callout {background: linear-gradient(135deg, rgba(241, 246, 252, 0.95), rgba(232, 240, 250, 0.9)); border-color: #D6E3F3;}
.found {background: #EAF2FB; border: 1px solid #D6E3F3;}

/* petunjuk interaksi dan cara membaca */
.guide {display: flex; gap: 10px; flex-wrap: wrap; margin: 2px 0 16px 0;}
.step {flex: 1; min-width: 200px; display: flex; gap: 12px; align-items: flex-start; background: linear-gradient(145deg, rgba(255, 255, 255, 0.85), rgba(255, 255, 255, 0.6)); border: 1px solid var(--line); border-radius: 16px; padding: 12px 16px; box-shadow: 0 6px 18px rgba(15, 42, 74, 0.05); transition: all 0.4s var(--ease);}
.step:hover {transform: translateY(-2px); box-shadow: 0 12px 28px rgba(30, 115, 200, 0.14);}
.step-n {flex-shrink: 0; width: 28px; height: 28px; border-radius: 50%; background: linear-gradient(135deg, #0B1F3A, #1E73C8); color: #FFFFFF; font-weight: 800; font-size: 0.85rem; display: flex; align-items: center; justify-content: center; box-shadow: 0 0 14px var(--glow);}
.step-t {font-weight: 800; color: #0B1F3A; font-size: 0.92rem;}
.step-d {font-size: 0.85rem; color: #4A5873; line-height: 1.45; margin-top: 2px;}
.read {font-size: 0.84rem; color: #4A5873; line-height: 1.5; margin: 4px 0 0 0; padding: 8px 12px; border-radius: 10px; background: rgba(30, 115, 200, 0.06);}
.read b {color: #0B1F3A;}
.click {display: inline-flex; align-items: center; gap: 6px; background: rgba(30, 115, 200, 0.12); color: #0F3F73; font-weight: 700; font-size: 0.76rem; padding: 4px 11px; border-radius: 999px; box-shadow: 0 0 0 1px rgba(30, 115, 200, 0.2) inset;}
.click::before {content: ""; width: 7px; height: 7px; border-radius: 50%; background: var(--blue); animation: pulse 2s infinite;}

/* label Risiko di samping angka KPI, agar judul kartu tidak patah */
.kpi-l {padding-right: 0 !important;}
.kpi .alert {position: static !important; display: inline-block; vertical-align: middle; margin-left: 10px; font-size: 0.66rem; padding: 3px 9px; letter-spacing: 0.04em; transform: translateY(-3px);}

/* transisi halus saat data dimuat ulang */
[data-stale="true"] {opacity: 0.55 !important; transition: opacity 0.4s var(--ease) !important;}
[data-stale="false"] {transition: opacity 0.4s var(--ease);}
.stApp[data-test-script-state="running"]::after {background: linear-gradient(135deg, #0B1F3A, #1E5FA8); box-shadow: 0 10px 30px rgba(15, 42, 74, 0.35), 0 0 24px var(--glow); animation: rise 0.35s var(--ease);}
/* ===== penyempurnaan akhir: ukuran huruf lebih lega, judul tidak terpotong, tooltip warna ===== */
html {font-size: 16px;}
.hero-t, .hero-box .hero-t {line-height: 1.25; padding-bottom: 0.14em; margin-bottom: -0.08em; display: block; width: fit-content;}
.hero-box .hero-t {font-size: 2.3rem;}
.hero-box .hero-s {display: block; font-size: 1.04rem;}
.eyebrow {font-size: 0.74rem;}
.brand-sub {font-size: 0.7rem;}
.crumb {font-size: 0.92rem;}
.pill {font-size: 0.9rem;}
.chips, .chip {font-size: 0.93rem;}
.chips-l {font-size: 0.76rem;}
.kpi {padding: 18px 22px 22px 22px;}
.kpi-l {font-size: 0.76rem;}
.kpi-v {font-size: 2.25rem;}
.kpi-s {font-size: 0.9rem;}
.kpi .alert {font-size: 0.7rem;}
.pt {font-size: 1.18rem;}
.ps {font-size: 0.95rem;}
.big {font-size: 2.3rem;}
.read {font-size: 0.9rem;}
.note {font-size: 0.92rem;}
.step-t {font-size: 0.98rem;}
.step-d {font-size: 0.9rem;}
.ins-h {font-size: 0.98rem;}
.ins-t, .about {font-size: 0.98rem;}
.tbl {font-size: 0.95rem;}
.tbl th {font-size: 0.78rem;}
.tbl td {padding: 10px 14px;}
.badge {font-size: 0.84rem;}
.click {font-size: 0.8rem;}
.vcount {font-size: 0.8rem;}
.found {font-size: 0.93rem;}
.callout-d {font-size: 0.98rem;}

/* tooltip: tanda ?, label Risiko, dan badge */
.tip {width: 18px; height: 18px; font-size: 0.74rem;}
[data-tip] {position: relative; cursor: help;}
[data-tip]:hover::after {content: attr(data-tip); position: absolute; left: 50%; top: calc(100% + 8px); transform: translateX(-50%); width: max-content; max-width: 260px; background: #0B1F3A; color: #FFFFFF; font-size: 0.84rem; font-weight: 500; line-height: 1.45; letter-spacing: 0; text-transform: none; padding: 9px 12px; border-radius: 10px; z-index: 1000; box-shadow: 0 10px 26px rgba(11, 31, 58, 0.35); white-space: normal; text-align: left; font-family: 'Inter', 'Segoe UI', sans-serif; pointer-events: none;}
.pr [data-tip]:hover::after {left: auto; right: 0; transform: none;}
.kpi .alert {position: relative !important; top: auto !important; right: auto !important; transform: translateY(-7px); margin-left: 12px;}
.kpi-l {text-transform: none; letter-spacing: 0; font-size: 0.9rem; font-weight: 650; color: #42506A; line-height: 1.35;}
.kpi.main .kpi-l {color: rgba(255, 255, 255, 0.92);}
.kpi-l .tip {margin-left: 5px; transform: translateY(-1px);}
.kpi {overflow: visible;}
.kpi::before {border-radius: 18px 18px 0 0;}
.kpi.main::after {display: none;}
.kpi.main {background: radial-gradient(180px 160px at 100% 0%, rgba(124, 182, 240, 0.42), transparent 70%), linear-gradient(140deg, #0B1F3A 0%, #143A6B 55%, #1E5FA8 100%);}
.kpi:hover, [class*="st-key-panel_"]:hover {position: relative; z-index: 30;}

/* ikon peringatan berwarna merah agar menonjol */
.callout.warn, .callout.err {background: linear-gradient(135deg, #FFF5F2, #FDECE8); border-color: #F4C3B8;}
.callout.warn .callout-i, .callout.err .callout-i {background: #E5484D; box-shadow: 0 0 0 4px rgba(229, 72, 77, 0.14), 0 0 16px rgba(229, 72, 77, 0.45);}

/* tanda memuat: roda berputar + teks */
.stApp[data-test-script-state="running"]::after {left: calc(50% - 100px); transform: none; width: 200px; box-sizing: border-box; padding: 9px 18px 9px 46px; text-align: left; font-size: 0.9rem;}
.stApp[data-test-script-state="running"] [data-testid="stMain"]::before {content: ""; position: fixed; top: 23px; left: calc(50% - 100px + 18px); width: 16px; height: 16px; box-sizing: border-box; border-radius: 50%; border: 2.5px solid rgba(255, 255, 255, 0.3); border-top-color: #FFFFFF; z-index: 100001; animation: spin 0.8s linear infinite;}
@keyframes spin {to {transform: rotate(360deg);}}

/* tanya jawab dan kamus (expander) */
[data-testid="stExpander"] details {border-radius: 14px !important; border: 1px solid #DCE5F0 !important; background: rgba(255, 255, 255, 0.8); transition: border-color 0.3s var(--ease), box-shadow 0.3s var(--ease);}
[data-testid="stExpander"] details:hover {border-color: rgba(76, 148, 218, 0.55) !important; box-shadow: 0 8px 22px rgba(30, 115, 200, 0.10);}
[data-testid="stExpander"] summary p {font-weight: 700; color: #0B1F3A; font-size: 0.98rem;}
[data-testid="stExpander"] [data-testid="stExpanderDetails"] p, [data-testid="stExpander"] li {font-size: 0.95rem; line-height: 1.65; color: #26354F;}
.st-key-panel_faq [data-testid="stExpander"] {margin-bottom: -6px;}

/* skrip kecil (kembali ke atas, sidebar ponsel) tidak memakan ruang */
[data-testid="stElementContainer"]:has(iframe[data-testid="stIFrame"]) {position: absolute !important; width: 1px !important; height: 0 !important; overflow: hidden; margin: 0 !important; opacity: 0; pointer-events: none;}

/* ===== bar atas: lokasi halaman + filter di dalam halaman ===== */
.st-key-topbar {background: linear-gradient(135deg, rgba(255, 255, 255, 0.92), rgba(240, 245, 252, 0.86)); border: 1px solid var(--line); border-radius: 24px; padding: 14px 18px 14px 22px; margin-bottom: 18px; box-shadow: 0 10px 30px rgba(15, 42, 74, 0.08), inset 0 1px 0 #FFFFFF; animation: rise 0.5s var(--ease) both;}
.crumb {align-items: center; gap: 14px; min-height: 48px;}
.crumb-t {font-size: 1.02rem; color: #4A5873;}
.crumb-t b {font-family: 'Manrope', 'Inter', sans-serif; font-size: 1.08rem;}
.crumb-s {display: flex; align-items: center; gap: 8px; font-size: 0.86rem; color: #5A6883; margin-top: 3px;}
.crumb-s b {color: #0B1F3A;}
.crumb-t .sep {margin: 0 8px; color: #A9B6C8;}
.crumb-s .dot {flex-shrink: 0;}
.crumb .home {width: 40px; height: 40px; border-radius: 13px; background: linear-gradient(135deg, rgba(30, 115, 200, 0.14), rgba(123, 92, 196, 0.12)); flex-shrink: 0;}
.st-key-topbar [data-testid="stPopover"] button {min-height: 50px; border-radius: 999px !important; background: #FFFFFF !important; border: 1px solid #D7E0EC !important; color: #0B1F3A !important; font-weight: 650; box-shadow: 0 4px 14px rgba(15, 42, 74, 0.06);}
.st-key-topbar [data-testid="stPopover"] button p {font-size: 0.98rem; font-weight: 650;}
.st-key-topbar [data-testid="stPopover"] button [data-testid="stIconMaterial"] {color: var(--blue); font-size: 1.3rem;}
.st-key-topbar [data-testid="stPopover"] button:hover {border-color: var(--sky) !important; color: var(--blue) !important; box-shadow: 0 0 0 4px rgba(30, 115, 200, 0.12), 0 10px 24px rgba(30, 115, 200, 0.18); transform: translateY(-1px);}
[data-testid="stPopoverBody"] {border-radius: 20px !important; border: 1px solid #DCE5F0 !important; box-shadow: 0 24px 60px rgba(11, 31, 58, 0.22) !important; padding: 18px 20px !important; min-width: 340px;}
[data-baseweb="tag"] {background: linear-gradient(135deg, #0B1F3A, #1E5FA8) !important; border-radius: 999px !important; font-size: 0.8rem; box-shadow: 0 2px 8px rgba(15, 42, 74, 0.2);}
[data-baseweb="tag"] span {color: #FFFFFF !important;}

/* ===== kartu pembuka: angka sorotan + pertanyaan dan jawaban ===== */
.hx {display: grid; grid-template-columns: minmax(250px, 1fr) 2.3fr; gap: 18px; margin: 0 0 18px 0; animation: rise 0.6s var(--ease) both;}
.hx.solo {grid-template-columns: 1fr;}
.hx-k {position: relative; overflow: hidden; border-radius: 26px; padding: 30px 30px 28px 30px; display: flex; flex-direction: column; justify-content: center; color: #FFFFFF;
  background: radial-gradient(420px 260px at 0% 0%, rgba(76, 148, 218, 0.55), transparent 62%), radial-gradient(380px 280px at 100% 100%, rgba(123, 92, 196, 0.45), transparent 62%), linear-gradient(140deg, #061229 0%, #0B2550 60%, #143A6B 100%);
  box-shadow: 0 22px 50px rgba(8, 27, 56, 0.32), 0 0 40px rgba(76, 148, 218, 0.22), inset 0 1px 0 rgba(255, 255, 255, 0.18);}
.hx-k::after {content: ""; position: absolute; inset: 0; pointer-events: none; background-image: radial-gradient(rgba(255, 255, 255, 0.25) 0.7px, transparent 0.7px); background-size: 22px 22px; -webkit-mask-image: linear-gradient(135deg, transparent 30%, #000 100%); mask-image: linear-gradient(135deg, transparent 30%, #000 100%);}
.hx-l {position: relative; z-index: 1; font-size: 1.02rem; font-weight: 600; color: rgba(226, 236, 248, 0.92);}
.hx-v {position: relative; z-index: 1; font-family: 'Manrope', 'Inter', sans-serif; font-size: 3.6rem; font-weight: 800; letter-spacing: -0.04em; line-height: 1.15; padding-bottom: 0.06em; margin: 8px 0 12px 0; background: linear-gradient(90deg, #FFFFFF, #BFDDFB); -webkit-background-clip: text; background-clip: text; color: transparent; font-variant-numeric: tabular-nums;}
.hx-b {position: relative; z-index: 1; align-self: flex-start; display: inline-flex; align-items: center; gap: 7px; font-size: 0.88rem; font-weight: 700; padding: 6px 14px; border-radius: 999px;}
.hx-b::before {content: ""; width: 7px; height: 7px; border-radius: 50%; background: currentColor; box-shadow: 0 0 10px currentColor;}
.hx-b.bad {background: rgba(243, 156, 61, 0.18); color: #FFC27A; border: 1px solid rgba(243, 156, 61, 0.45);}
.hx-b.warn {background: rgba(255, 214, 102, 0.15); color: #FFE08A; border: 1px solid rgba(255, 214, 102, 0.4);}
.hx-b.ok {background: rgba(80, 200, 150, 0.16); color: #8BE8C0; border: 1px solid rgba(80, 200, 150, 0.4);}
.hx-q {border-radius: 26px; padding: 30px 34px 26px 34px; background: radial-gradient(600px 300px at 100% 0%, rgba(123, 92, 196, 0.12), transparent 60%), radial-gradient(500px 300px at 0% 100%, rgba(30, 115, 200, 0.10), transparent 60%), linear-gradient(145deg, rgba(255, 255, 255, 0.95), rgba(255, 255, 255, 0.78)); border: 1px solid var(--line); box-shadow: 0 14px 40px rgba(15, 42, 74, 0.08), inset 0 1px 0 #FFFFFF;}
.hx-t {font-family: 'Manrope', 'Inter', sans-serif; font-size: 1.95rem; font-weight: 800; letter-spacing: -0.03em; line-height: 1.22; color: #0B1F3A;}
.hx-t span {background: linear-gradient(90deg, #1E5FA8, #7B5CC4); -webkit-background-clip: text; background-clip: text; color: transparent; padding-bottom: 0.08em; display: inline-block;}
.hx-a {font-size: 1.08rem; line-height: 1.7; color: #26354F; margin-top: 14px; max-width: 980px;}
.hx-a b {color: #0B1F3A;}
.hx-tags {display: flex; flex-wrap: wrap; gap: 10px; margin-top: 16px;}
.hx-tag {font-size: 0.9rem; font-weight: 600; padding: 7px 15px; border-radius: 999px; background: #FFFFFF;}
.hx-tag.bad {color: #A4471A; border: 1px solid #F3C9A8; background: #FFF6EE;}
.hx-tag.info {color: #1E4F8A; border: 1px solid #CFE0F4; background: #F3F8FE;}
.hx-f {font-size: 0.92rem; color: #5A6883; margin-top: 16px; padding-top: 14px; border-top: 1px solid #E3E9F2; line-height: 1.6;}
@media (max-width: 1000px) {.hx {grid-template-columns: 1fr;} .hx-v {font-size: 2.8rem;}}
@media (max-width: 640px) {.hx-q, .hx-k {padding: 22px 20px;} .hx-t {font-size: 1.45rem;} .st-key-topbar {padding: 12px;}}

/* grafik yang bisa diklik: kursor tangan */
:is([class*="st-key-ov_year_"], [class*="st-key-ov_vend_"], [class*="st-key-vu_vend_"], [class*="st-key-at_tactic_"]) .nsewdrag {cursor: pointer !important;}
.st-key-panel_faq [data-testid="stExpander"] {margin-bottom: 4px;}

/* ponsel */
.nw, .badge {white-space: nowrap;}
.tbl td {vertical-align: middle;}
.tbl-wrap {width: 100%; overflow-x: auto; -webkit-overflow-scrolling: touch; border-radius: 14px;}
@media (max-width: 640px) {.tbl {min-width: 520px;} .avatar {display: none;} .topr {justify-content: flex-start;} .pill {font-size: 0.8rem; padding: 7px 12px;} .eyebrow {font-size: 0.64rem; letter-spacing: 0.12em;} .crumb {min-height: 30px;}}
@media (max-width: 640px) {.hero-box {padding: 20px 20px 22px 20px;} .hero-box .hero-t {font-size: 1.75rem;} .kpi-v {font-size: 1.9rem;} [class*="st-key-panel_"] {padding: 16px 16px 20px 16px;} .tbl {font-size: 0.86rem;} .tbl td, .tbl th {padding: 8px 9px;}}
@media (prefers-reduced-motion: reduce) {*, *::before, *::after {animation: none !important; transition: none !important;}}
/* FAQ dan Kamus: details/summary bawaan browser, terbuka seketika */
.faq {display: grid; grid-template-columns: 1fr 1fr; gap: 10px 14px; align-items: start;}
.fq {border: 1px solid #DCE5F0; border-radius: 14px; background: rgba(255, 255, 255, 0.85); transition: border-color 0.15s ease, box-shadow 0.15s ease;}
.fq:hover {border-color: rgba(76, 148, 218, 0.6); box-shadow: 0 6px 18px rgba(30, 115, 200, 0.10);}
.fq[open] {border-color: rgba(30, 115, 200, 0.55); box-shadow: 0 8px 22px rgba(30, 115, 200, 0.12);}
.fq summary {list-style: none; cursor: pointer; padding: 13px 16px; display: flex; align-items: center; gap: 12px; font-weight: 700; color: #0B1F3A; font-size: 0.98rem; line-height: 1.4; user-select: none;}
.fq summary::-webkit-details-marker {display: none;}
.fq summary::after {content: ""; margin-left: auto; flex-shrink: 0; width: 9px; height: 9px; border-right: 2.5px solid #1E73C8; border-bottom: 2.5px solid #1E73C8; transform: rotate(45deg) translate(-2px, -2px); transition: transform 0.12s ease;}
.fq[open] summary::after {transform: rotate(225deg) translate(-2px, -2px);}
.fq-a {padding: 0 16px 14px 16px; font-size: 0.95rem; line-height: 1.65; color: #26354F; animation: fqin 0.12s ease-out;}
.fq-a p {margin: 0 0 6px 0;}
@keyframes fqin {from {opacity: 0; transform: translateY(-3px);} to {opacity: 1; transform: none;}}
.fq.side {background: rgba(255, 255, 255, 0.75);}
.fq.side summary {font-size: 0.95rem;}
.fq.side .fq-a {font-size: 0.88rem; line-height: 1.55;}
.fq.side .fq-more {color: #5A6883; font-style: italic;}
@media (max-width: 900px) {.faq {grid-template-columns: 1fr;}}
/* Ikon kartu KPI */
.kpi.ic .kpi-l {padding-right: 48px !important;}
.kpi-ic {position: absolute; top: 14px; right: 14px; width: 38px; height: 38px; border-radius: 12px; display: flex; align-items: center; justify-content: center; background: linear-gradient(135deg, #1E73C8, #6FB7E8); box-shadow: 0 8px 18px rgba(30, 115, 200, 0.30), inset 0 1px 0 rgba(255, 255, 255, 0.35); transition: transform 0.35s var(--ease);}
.kpi-ic.hot {background: linear-gradient(135deg, #0B1F3A, #2B5C9E); box-shadow: 0 8px 18px rgba(11, 31, 58, 0.32), inset 0 1px 0 rgba(255, 255, 255, 0.25);}
.kpi-ic svg {width: 20px; height: 20px;}
.kpi:hover .kpi-ic {transform: scale(1.08) rotate(-6deg);}
@media (max-width: 640px) {.kpi-ic {width: 36px; height: 36px; border-radius: 11px;} .kpi-ic svg {width: 19px; height: 19px;}}
/* Langkah vertikal di Panduan */
.guide.col {flex-direction: column; gap: 8px; margin-bottom: 4px;}
.guide.col .step {min-width: 0; align-items: center; padding: 12px 18px;}
.guide.col .step > div:last-child {display: grid; grid-template-columns: 150px 1fr; gap: 14px; align-items: baseline;}
@media (max-width: 640px) {.guide.col .step > div:last-child {grid-template-columns: 1fr; gap: 2px;}}
.guide.col .step-d {margin-top: 0;}
/* Kamus istilah di sidebar */
.km summary {gap: 10px; padding: 11px 14px;}
.km-ic {flex-shrink: 0; width: 26px; height: 26px; border-radius: 50%; display: inline-flex; align-items: center; justify-content: center; background: linear-gradient(135deg, #0B1F3A, #1E73C8); color: #FFFFFF; font-weight: 800; font-size: 0.85rem; box-shadow: 0 0 0 3px rgba(30, 115, 200, 0.14), 0 4px 10px rgba(30, 115, 200, 0.30);}
.km-n {margin-left: auto; font-size: 0.72rem; font-weight: 800; color: #1E73C8; background: rgba(30, 115, 200, 0.12); border-radius: 999px; padding: 2px 8px;}
.km summary::after {margin-left: 2px;}
.km-b {padding: 2px 10px 12px 10px !important; display: flex; flex-direction: column; gap: 7px;}
.km-i {position: relative; background: #FFFFFF; border: 1px solid #E3EAF4; border-radius: 11px; padding: 9px 11px 9px 14px; overflow: hidden; transition: transform 0.15s ease, box-shadow 0.15s ease, border-color 0.15s ease;}
.km-i::before {content: ""; position: absolute; left: 0; top: 0; bottom: 0; width: 3px; background: linear-gradient(180deg, #1E73C8, #6FB7E8);}
.km-i:hover {transform: translateX(2px); border-color: rgba(76, 148, 218, 0.55); box-shadow: 0 6px 14px rgba(30, 115, 200, 0.12);}
.km-t {display: inline-block; font-size: 0.74rem; font-weight: 800; letter-spacing: 0.03em; color: #0F3F73; background: linear-gradient(135deg, rgba(30, 115, 200, 0.14), rgba(111, 183, 232, 0.18)); border-radius: 6px; padding: 2px 8px; margin-bottom: 5px;}
.km-d {font-size: 0.84rem; line-height: 1.5; color: #33425C;}
.km-more {font-size: 0.8rem; color: #5A6883; text-align: center; padding: 6px 4px 0 4px; line-height: 1.45;}
.km-more b {color: #1E73C8;}
/* Jarak isi kotak seragam: blok HTML terakhir di kotak tidak lagi masuk ke padding bawah */
[data-testid="stElementContainer"]:last-child [data-testid="stMarkdownContainer"] {margin-bottom: 0 !important;}
[class*="st-key-panel_"] {padding: 24px 26px !important;}
.st-key-topbar {padding: 14px 18px 14px 22px !important;}
.st-key-topbar [data-testid="stHorizontalBlock"] {align-items: center;}
.crumb {min-height: 50px;}
.kpi {padding: 20px 22px !important;}
.step {padding: 16px 18px !important; align-items: flex-start;}
.guide.col .step {padding: 14px 18px !important; align-items: center;}
.kpi-l {min-height: 2.7em;}
.kpi-v {margin-top: 4px;}
.ins-i {padding: 18px !important;}
.guide {margin-bottom: 18px;}
[class*="st-key-panel_"] [data-testid="stElementContainer"]:last-child [data-testid="stMarkdownContainer"] > :last-child {margin-bottom: 0 !important;}
@media (max-width: 640px) {[class*="st-key-panel_"] {padding: 18px !important;} .kpi {padding: 18px !important;} .st-key-topbar {padding: 12px !important;}}
/* Ukuran huruf menyesuaikan lebar layar laptop (termasuk skala Windows 125-150%) */
@media (max-width: 1440px) {html {font-size: 15px;} .hx-t {font-size: 1.75rem;} .hx-v {font-size: 3.2rem;} .hx-a {font-size: 1.04rem;}}
@media (max-width: 1300px) {html {font-size: 14px;} .hx-t {font-size: 1.62rem;} .hx-v {font-size: 2.9rem;} .hx-k {padding: 26px;} .hx-q {padding: 26px 30px;}}
@media (min-width: 641px) {.st-key-topbar [data-testid="stHorizontalBlock"] {flex-wrap: nowrap !important;} .st-key-topbar [data-testid="stColumn"] {min-width: 0 !important;}}
@media (max-width: 640px) {html {font-size: 15px;} .hx-t {font-size: 1.4rem;} .hx-v {font-size: 2.6rem;} .hx-k, .hx-q {padding: 22px 20px;}}
/* ===== v2.1: tampilan lebih mulus =====
   Animasi masuk tidak diputar ulang setiap pindah halaman, blur kaca dan animasi tanpa henti dihapus
   karena memaksa browser menggambar ulang layar terus-menerus saat scroll. */
[class*="st-key-panel_"], .kpi, .hero-box, .st-key-topbar, .hx {animation: none !important;}
[data-testid="stSidebar"] {backdrop-filter: none !important; -webkit-backdrop-filter: none !important; background: linear-gradient(180deg, #F8FBFF, #E8F0FA) !important;}
.kpi {backdrop-filter: none !important; -webkit-backdrop-filter: none !important;}
.kpi.main::before, .dot, .click::before {animation: none !important;}
.hero-box::before {filter: none !important;}
.stApp::before {transform: translateZ(0);}
[data-stale="true"] {opacity: 0.85 !important; transition: opacity 0.15s linear !important;}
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
        (ORANGE, "Oranye: label Risiko pada angka yang berisiko tinggi"),
        ("#E5484D", "Merah: peringatan (!) saat data terlalu sedikit atau filter tidak menemukan data"),
    ]
    vend = "".join(f'<span class="lg" style="background:{c}"></span>' for c in VENDOR)
    items_html = "".join(f'<div><span class="lg" style="background:{c}"></span>{t}</div>' for c, t in items)
    body = items_html + f"<div>{vend}Grafik porsi per vendor: satu warna untuk satu vendor, agar mudah dibedakan</div>"
    return f'<div class="legend">{body}</div>'


def hero(title, sub):
    return f'<div class="hero-box"><div class="eyebrow">Garda Aksara Siber · Cyber Risk Intelligence</div><div class="hero-t">{title}</div><div class="hero-s">{sub}</div></div>'


def hero2(q1, q2, answer, tags=(), label="", value="", badge="", kind="bad", foot=""):
    tg = "".join(f'<span class="hx-tag {c}">{t}</span>' for t, c in tags)
    tg = f'<div class="hx-tags">{tg}</div>' if tg else ""
    ft = f'<div class="hx-f">{foot}</div>' if foot else ""
    right = f'<div class="hx-q"><div class="hx-t">{q1}<br><span>{q2}</span></div><div class="hx-a">{answer}</div>{tg}{ft}</div>'
    if not value:
        return f'<div class="hx solo">{right}</div>'
    b = f'<span class="hx-b {kind}">{badge}</span>' if badge else ""
    left = f'<div class="hx-k"><div class="hx-l">{label}</div><div class="hx-v">{value}</div>{b}</div>'
    return f'<div class="hx">{left}{right}</div>'


def chips(items, label="Filter aktif"):
    return f'<div class="chips"><span class="chips-l">{esc(label)}</span>' + "".join(f'<span class="chip">{esc(k)} <b>{esc(v)}</b></span>' for k, v in items) + "</div>"


def tip(text):
    return f'<span class="tip" data-tip="{esc(text)}">?</span>' if text else ""


def cap(text):
    text = str(text)
    return text[:1].upper() + text[1:]


_P = {
    "bug": '<rect x="8" y="6" width="8" height="14" rx="4"/><path d="M12 20v-9M3 13h5M16 13h5M4 7l4 3M20 7l-4 3M4 19l4-3M20 19l-4-3M9 6a3 3 0 0 1 6 0"/>',
    "lock": '<rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/><circle cx="12" cy="16" r="1.2"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    "off": '<path d="M12 3l8 3v6c0 4.5-3.2 8-8 9-4.8-1-8-4.5-8-9V6l8-3z"/><path d="M9.5 9.5l5 5M14.5 9.5l-5 5"/>',
    "ok": '<path d="M12 3l8 3v6c0 4.5-3.2 8-8 9-4.8-1-8-4.5-8-9V6l8-3z"/><path d="M9 12l2 2 4-4"/>',
    "cal": '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4M12 14v3M12 19.5v.01"/>',
    "link": '<path d="M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1"/><path d="M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1"/>',
    "target": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/>',
    "flag": '<path d="M5 21V4M5 4h11l-2 4 2 4H5"/>',
    "users": '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20a6.5 6.5 0 0 1 13 0M16 4.5a3.5 3.5 0 0 1 0 7M18 14a6 6 0 0 1 3.5 6"/>',
    "building": '<rect x="4" y="3" width="16" height="18" rx="1.5"/><path d="M9 7h1M14 7h1M9 11h1M14 11h1M9 15h1M14 15h1M10 21v-3h4v3"/>',
    "box": '<path d="M21 8l-9-5-9 5 9 5 9-5z"/><path d="M3 8v8l9 5 9-5V8M12 13v8"/>',
    "db": '<ellipse cx="12" cy="5" rx="8" ry="3"/><path d="M4 5v14c0 1.7 3.6 3 8 3s8-1.3 8-3V5M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3"/>',
    "refresh": '<path d="M20 11a8 8 0 0 0-14.8-4M4 4v4h4M4 13a8 8 0 0 0 14.8 4M20 20v-4h-4"/>',
}
_RULES = [
    ("ransomware", "lock"), ("batas waktu", "clock"), ("tanpa tanggal", "cal"), ("didukung", "ok"), ("eol", "off"),
    ("terhubung", "link"), ("att&ck", "target"), ("teknik", "target"), ("taktik", "flag"), ("kelompok", "users"),
    ("vendor", "building"), ("produk", "box"), ("baris", "db"), ("load", "refresh"), ("celah", "bug"),
]


def icon(label):
    low = label.lower()
    name = next((n for k, n in _RULES if k in low), "")
    if not name:
        return ""
    return f'<svg viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">{_P[name]}</svg>'


def kpi(label, value, sub="", variant="", help_text=""):
    tag = f'<span class="alert" data-tip="{esc(PILL_TIP["Risiko"])}">Risiko</span>' if variant == "hot" else ""
    ic = icon(label)
    cls = ("main " if variant == "main" else "") + ("ic" if ic else "")
    ic = f'<div class="kpi-ic {"hot" if variant == "hot" else ""}">{ic}</div>' if ic else ""
    sub = cap(sub)
    return f'<div class="kpi {cls}">{ic}<div class="kpi-l">{label}{tip(help_text)}</div><div class="kpi-v">{value}{tag}</div><div class="kpi-s">{sub}</div></div>'


def faq(items, side=False):
    cls = "fq side" if side else "fq"
    body = "".join(f'<details class="{cls}"><summary>{q}</summary><div class="fq-a">{a if a.lstrip().startswith("<p") else f"<p>{a}</p>"}</div></details>' for q, a in items)
    return body if side else f'<div class="faq">{body}</div>'


def kamus(items, total):
    rows = "".join(f'<div class="km-i"><div class="km-t">{esc(t)}</div><div class="km-d">{esc(d)}.</div></div>' for t, d in items)
    more = f'<div class="km-more">{total - len(items)} istilah lainnya ada di Glosarium halaman <b>Panduan</b></div>'
    head = f'<summary><span class="km-ic">?</span><span>Kamus istilah</span><span class="km-n">{len(items)}</span></summary>'
    return f'<details class="fq side km">{head}<div class="fq-a km-b">{rows}{more}</div></details>'


PILL_TIP = {
    "klik": "Klik batang grafik ini untuk melihat rincian. Klik batang yang sama sekali lagi untuk membatalkan.",
    "Risiko": "Label Risiko menandai bagian yang berisiko tinggi bagi organisasi, misalnya ransomware atau produk EOL.",
    "Top 7": "Tujuh vendor teratas diberi warna sendiri, sisanya digabung menjadi Vendor lain.",
    "Sebagian data": "Pemetaan ke teknik serangan hanya tersedia untuk sebagian celah.",
}


def head(title, sub="", pill="", big="", help_text=""):
    s = f'<div class="ps">{sub}</div>' if sub else ""
    title = f"{title}{tip(help_text)}"
    if pill == "klik":
        p = ""
    else:
        t = f' data-tip="{esc(PILL_TIP[pill])}"' if pill in PILL_TIP else ""
        p = f'<span class="alert"{t}>{pill}</span>' if pill else ""
    b = f'<div class="big">{big}</div>' if big else ""
    return f'<div class="ph"><div><div class="pt">{title}</div>{s}</div><div class="pr">{p}{b}</div></div>'


def insight(apa, mengapa, dampak, rek):
    cells = [("", "Apa yang terjadi?", apa), ("b", "Mengapa terjadi?", mengapa), ("c", "Apa dampaknya?", dampak), ("d", "Rekomendasi", rek)]
    return '<div class="ins">' + "".join(f'<div class="ins-i {c}"><div class="ins-h">{h}</div><div class="ins-t">{t}</div></div>' for c, h, t in cells) + "</div>"


def cards(items):
    cls = ["", "b", "c", "d"]
    return '<div class="ins">' + "".join(f'<div class="ins-i {cls[i % 4]}"><div class="ins-h">{h}</div><div class="ins-t">{t}</div></div>' for i, (h, t) in enumerate(items)) + "</div>"


def guide(steps, col=False):
    body = "".join(f'<div class="step"><div class="step-n">{i}</div><div><div class="step-t">{t}</div><div class="step-d">{d}</div></div></div>' for i, (t, d) in enumerate(steps, 1))
    return f'<div class="guide{" col" if col else ""}">{body}</div>'


def read(text):
    return f'<div class="read"><b>Cara membaca:</b> {text}</div>'


def callout(kind, title, text):
    icon = {"info": "i", "warn": "!", "err": "×"}[kind]
    return f'<div class="callout {kind}"><div class="callout-i">{icon}</div><div><div class="callout-t">{title}</div><div class="callout-d">{text}</div></div></div>'


def badge(text, kind="ok", tip_text=""):
    t = f' data-tip="{esc(tip_text)}"' if tip_text else ""
    return f'<span class="badge b-{kind}"{t}>{esc(text)}</span>'


def table(headers, rows):
    head_html = "".join(f"<th>{h}</th>" for h in headers)
    body = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f'<div class="tbl-wrap"><table class="tbl"><thead><tr>{head_html}</tr></thead><tbody>{body}</tbody></table></div>'


def flow(nodes):
    parts = []
    for i, (t, d) in enumerate(nodes):
        parts.append(f'<div class="node"><div class="node-t">{t}</div><div class="node-d">{d}</div></div>')
        if i < len(nodes) - 1:
            parts.append('<div class="arrow">➜</div>')
    return f'<div class="flow">{"".join(parts)}</div>'


def style_fig(fig, h=340, legend=True):
    fig.update_layout(
        height=int(h * 0.86),
        margin=dict(l=8, r=8, t=40, b=8),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, Segoe UI, sans-serif", color=TEXT, size=14),
        showlegend=legend,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, font=dict(size=13, color=TEXT)),
        hoverlabel=dict(bgcolor=NAVY, font_color="#FFFFFF", font_size=14, font_family="Inter, Segoe UI, sans-serif"),
        bargap=0.3,
        separators=",.",
    )
    fig.update_xaxes(showgrid=False, linecolor="#C9D3E1", zeroline=False, tickfont=dict(size=13, color=TEXT), title_font=dict(size=14, color=TEXT))
    fig.update_yaxes(gridcolor="#E6ECF4", zeroline=False, tickfont=dict(size=13, color=TEXT), title_font=dict(size=14, color=TEXT))
    return fig