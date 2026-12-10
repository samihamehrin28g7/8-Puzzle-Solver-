"""Design for the 8-Puzzle Solver: colours, CSS, HTML, pixel art and the browser scripts.

This file only describes how things look and how the browser pieces are built.
The puzzle logic and the Streamlit screens live in app.py.
"""

import json
import random

COLORS = {"cyan": "#00f0ff", "magenta": "#ff2bd6", "lime": "#b6ff3b", "amber": "#ffd300", "violet": "#7a6cff"}
SECTIONS = {  # tab: (stage no., icon, accent, animation class, tagline, chips)
    "Solve": ("02", "magnifier", "cyan", "sec-solve", "One algorithm, one replay", ["ONE RUN", "REPLAY"]),
    "Live search": ("03", "radar", "lime", "sec-live", "Watch the search unfold", ["STEP BY STEP", "STATES"]),
    "Compare": ("04", "bars", "amber", "sec-compare", "Six algorithms, one puzzle", ["6 ALGORITHMS", "WINNERS"]),
    "Race": ("05", "flag", "magenta", "sec-race", "Which search closes in first", ["SAME STEPS", "CLOSE IN"]),
    "Heuristics": ("06", "target", "violet", "sec-heuristics", "Estimate the distance to the goal", ["MANHATTAN", "MISPLACED"]),
}


# ---------------------------------------------------------------- pixel art
PIXELS = {
    "invader_a": ["..X.....X..", "...X...X...", "..XXXXXXX..", ".XX.XXX.XX.", "XXXXXXXXXXX",
                  "X.XXXXXXX.X", "X.X.....X.X", "...XX.XX..."],
    "invader_b": ["..X.....X..", "X..X...X..X", "X.XXXXXXX.X", "XXX.XXX.XXX", "XXXXXXXXXXX",
                  ".XXXXXXXXX.", "..X.....X..", ".X.......X."],
    "cannon": [".....X.....", "....XXX....", "....XXX....", "XXXXXXXXXXX", "XXXXXXXXXXX"],
    "heart": [".XX.XX.", "XXXXXXX", "XXXXXXX", ".XXXXX.", "..XXX..", "...X..."],
    "grid": ["XXXXXXX", "X.X.X.X", "XXXXXXX", "X.X.X.X", "XXXXXXX", "X.X.X.X", "XXXXXXX"],
    "play": ["X.....", "XX....", "XXX...", "XXXX..", "XXX...", "XX....", "X....."],
    "star": ["...X...", "..XXX..", "XXXXXXX", ".XXXXX.", "..XXX..", ".XX.XX.", "XX...XX"],
    "magnifier": ["....XX......", "..XXXXXX....", ".XX....XX...", ".X......X...", "XX......XX..", "XX......XX..",
                  ".X......X...", ".XX....XX...", "..XXXXXXXX..", "....XX..XXX.", ".........XXX", "..........XX"],
    "radar": [".....XX.....", "...XXXX...X.", "..X.....XX..", ".X......XX..", ".X.....X....", "XX...XX.....",
              "XX...XX...XX", ".X........X.", ".X........X.", "..X......X..", "...XXXXXX...", ".....XX....."],
    "bars": ["............", ".........XXX", ".........XXX", ".........XXX", ".....XXX.XXX", ".....XXX.XXX",
             ".....XXX.XXX", ".XXX.XXX.XXX", ".XXX.XXX.XXX", ".XXX.XXX.XXX", ".XXX.XXX.XXX", "XXXXXXXXXXXX"],
    "flag": ["XXXX..XX....", "XXXX..XX....", "XX..XX..XX..", "XX..XX..XX..", "XXXX..XX....", "XXXX..XX....",
             "XX..........", "XX..........", "XX..........", "XX..........", "XX..........", "XX.........."],
    "target": [".....XX.....", "...XXXXXX...", "..X......X..", ".X..XXXX..X.", ".X.X....X.X.", "XX.X.XX.X.XX",
               "XX.X.XX.X.XX", ".X.X....X.X.", ".X..XXXX..X.", "..X......X..", "...XXXXXX...", ".....XX....."],
    "ghost": ["..XXXXXX..", ".XXXXXXXX.", "XX.XXXX.XX", "XXXXXXXXXX", "XXXXXXXXXX", "XXXXXXXXXX", "XXXXXXXXXX", "X.XX.XX.XX"],
    "car": ["..XXXX....", ".XXXXXXX..", "XXXXXXXXXX", "XXXXXXXXXX", ".XX....XX."],
    "crown": ["X...X...X", "XX.XXX.XX", "XXXXXXXXX", "XXXXXXXXX", "XXXXXXXXX"],
}


def pixel_svg(name, color, css_class, scale=1):
    """An inline SVG of a pixel sprite. Stays crisp at any size."""
    art = PIXELS[name]
    width, height = max(len(r) for r in art), len(art)
    rects = "".join(f'<rect x="{x}" y="{y}" width="1" height="1"/>'
                    for y, row in enumerate(art) for x, ch in enumerate(row) if ch == "X")
    return (f'<svg class="{css_class}" viewBox="0 0 {width} {height}" width="{width * scale}" height="{height * scale}" '
            f'shape-rendering="crispEdges" fill="{color}" aria-hidden="true">{rects}</svg>')



# ---------------------------------------------------------------- styles
CSS = """<style>
@import url('https://fonts.googleapis.com/css2?family=Press+Start+2P&family=Space+Grotesk:wght@400;500;700&display=swap');
html, body, [class*="css"], .stMarkdown, p, li, label, button, input, [data-baseweb] { font-family: 'Space Grotesk', 'Segoe UI', sans-serif !important; }
.stApp { background: radial-gradient(ellipse at top, #241a66 0%, #0a0a1f 60%) fixed; color: #e8ecff; }
header[data-testid="stHeader"] { background: transparent; }
.block-container { padding-top: 5rem; padding-bottom: 3rem; max-width: 1200px; }
h1, h2, h3 { color: #e8ecff; } h2 { margin-top: 1.2rem; }
h4 { color: #00f0ff; font-weight: 700; margin-top: 1.4rem; font-size: 1.1rem; }
.topbar { display: flex; justify-content: space-between; align-items: center; gap: 16px; border: 2px solid #ff2bd6; border-radius: 10px;
  padding: 14px 20px; margin-bottom: 14px; background: rgba(20,20,51,0.85); box-shadow: 0 0 18px rgba(255,43,214,0.3); }
.logo { font-family: 'Press Start 2P', monospace !important; font-size: 1.05rem; color: #00f0ff; text-shadow: 0 0 8px #00f0ff; }
.logo span { color: #ff2bd6; text-shadow: 0 0 8px #ff2bd6; }
.coin { display: inline-block; width: 12px; height: 12px; margin-right: 12px; vertical-align: middle; background: #ffd300;
  border-radius: 50%; box-shadow: 0 0 10px #ffd300; animation: coin 2.4s steps(4) infinite; }
@keyframes coin { 0%, 100% { transform: scaleX(1); } 50% { transform: scaleX(0.2); } }
@keyframes blink { to { visibility: hidden; } }
.hud { display: flex; align-items: center; gap: 18px; }
.hearts { display: inline-flex; gap: 5px; }
.heart { width: 14px; height: 14px; filter: drop-shadow(0 0 4px #00f0ff); animation: beat 1.6s steps(2, end) infinite; }
.heart:nth-child(2) { animation-delay: 0.2s; } .heart:nth-child(3) { animation-delay: 0.4s; }
@keyframes beat { 0%, 100% { transform: scale(1); } 50% { transform: scale(1.15); } }
.hud-score { font-family: 'Press Start 2P', monospace; font-size: 0.6rem; color: #e8ecff; letter-spacing: 1px; }
.hud-label { color: #ff2bd6; text-shadow: 0 0 6px #ff2bd6; margin-right: 6px; }
.ready { font-family: 'Press Start 2P', monospace !important; font-size: 0.6rem; color: #b6ff3b; text-shadow: 0 0 8px #b6ff3b; letter-spacing: 1px; }
.ready::before { content: "\\25CF  "; animation: blink 1.2s steps(2, start) infinite; }
.marquee { position: relative; border: 1px solid #ffd300; border-radius: 6px; padding: 9px 14px; margin-bottom: 18px;
  font-size: 0.98rem; font-weight: 500; color: #ffd300; text-align: center; background: rgba(255,211,0,0.06); }
.marquee::before, .marquee::after { position: absolute; top: 50%; transform: translateY(-50%); color: #ffd300; animation: blink 1s steps(2, start) infinite; }
.marquee::before { content: "\\25B8"; left: 12px; } .marquee::after { content: "\\25C2"; right: 12px; }
.hero { position: relative; overflow: hidden; display: flex; align-items: center; justify-content: space-between; gap: 28px; flex-wrap: wrap;
  border: 3px solid #00f0ff; border-radius: 8px; padding: 26px 30px 46px; margin-bottom: 1.4rem;
  background: linear-gradient(180deg, rgba(255,43,214,0.12), rgba(0,240,255,0.06));
  box-shadow: 0 0 0 3px #0a0a1f, 0 0 0 6px #ff2bd6, 0 0 28px rgba(0,240,255,0.3); }
.hero::before { content: ""; position: absolute; inset: 0; pointer-events: none;
  background-image: linear-gradient(rgba(0,240,255,0.07) 1px, transparent 1px), linear-gradient(90deg, rgba(0,240,255,0.07) 1px, transparent 1px);
  background-size: 28px 28px; -webkit-mask-image: radial-gradient(ellipse at center, #000 40%, transparent 85%); mask-image: radial-gradient(ellipse at center, #000 40%, transparent 85%); }
.hero::after { content: ""; position: absolute; inset: 0; pointer-events: none; background: repeating-linear-gradient(0deg, rgba(0,0,0,0.12) 0 1px, transparent 1px 3px); }
.hero-main { position: relative; z-index: 1; flex: 1 1 360px; min-width: 0; }
.level-tag { display: inline-block; font-family: 'Press Start 2P', monospace; font-size: 0.6rem; color: #0a0a1f; background: #b6ff3b; padding: 6px 9px; margin-bottom: 14px; box-shadow: 0 0 10px rgba(182,255,59,0.5); }
.hero h1 { font-family: 'Press Start 2P', monospace !important; font-size: 1.7rem; line-height: 1.6; color: #00f0ff; margin: 0 0 14px; text-shadow: 3px 3px 0 #ff2bd6, 0 0 14px #00f0ff; }
.hero h1::after { content: "_"; margin-left: 6px; color: #ffd300; text-shadow: none; animation: blink 1s steps(2, start) infinite; }
.hero p { color: #e8ecff; margin: 0; font-size: 1.1rem; line-height: 1.6; }
.badge { display: inline-block; border: 1px solid #ff2bd6; color: #e8ecff; padding: 4px 12px; border-radius: 4px; font-size: 0.85rem; margin: 16px 8px 6px 0; font-weight: 600; box-shadow: 0 0 10px rgba(255,43,214,0.35); }
.corner { position: absolute; width: 18px; height: 18px; z-index: 2; border-color: #ffd300; border-style: solid; border-width: 0; }
.corner.tl { top: 8px; left: 8px; border-top-width: 4px; border-left-width: 4px; }
.corner.tr { top: 8px; right: 8px; border-top-width: 4px; border-right-width: 4px; }
.corner.bl { bottom: 8px; left: 8px; border-bottom-width: 4px; border-left-width: 4px; }
.corner.br { bottom: 8px; right: 8px; border-bottom-width: 4px; border-right-width: 4px; }
.hero-floor { position: absolute; left: 0; right: 0; bottom: 0; height: 22px; z-index: 1; pointer-events: none;
  background: repeating-linear-gradient(90deg, #2a2a66 0 16px, #141433 16px 32px); border-top: 2px solid #ff2bd6; }
.invader { position: absolute; bottom: 22px; left: 0; z-index: 2; pointer-events: none; filter: drop-shadow(0 0 4px #b6ff3b); animation: walk 9s linear infinite; }
@keyframes walk { 0% { transform: translateX(-60px); } 100% { transform: translateX(calc(100vw + 60px)); } }
.step-card { position: relative; height: 100%; background: #141433; border: 2px solid #2a2a66; border-top: 4px solid #ff2bd6; border-radius: 6px;
  padding: 22px 18px 16px; box-shadow: 0 0 14px rgba(255,43,214,0.12); transition: transform 0.15s, box-shadow 0.15s; }
.step-card:hover { transform: translateY(-3px); box-shadow: 0 0 18px rgba(0,240,255,0.25); }
.step-card.c-cyan { border-top-color: #00f0ff; } .step-card.c-lime { border-top-color: #b6ff3b; }
.step-num { position: absolute; top: -16px; left: 16px; font-family: 'Press Start 2P', monospace; font-size: 0.7rem; color: #0a0a1f; background: #ffd300; padding: 7px 9px; box-shadow: 0 0 12px rgba(255,211,0,0.5); }
.step-card.c-cyan .step-num { background: #00f0ff; } .step-card.c-lime .step-num { background: #b6ff3b; }
.step-icon { position: absolute; top: 14px; right: 16px; width: 24px; height: 24px; opacity: 0.9; }
.step-card.c-cyan .step-icon { filter: drop-shadow(0 0 4px #00f0ff); } .step-card.c-lime .step-icon { filter: drop-shadow(0 0 4px #b6ff3b); } .step-card.c-magenta .step-icon { filter: drop-shadow(0 0 4px #ff2bd6); }
.step-card-title { font-size: 1.1rem; font-weight: 700; color: #e8ecff; margin-bottom: 8px; }
.step-card-text { color: #b4bce6; font-size: 0.97rem; line-height: 1.5; }
.step-header { display: flex; align-items: center; gap: 16px; margin: 1.4rem 0 1rem 0; border: 2px solid #ff2bd6; border-radius: 8px; padding: 12px 16px; background: #141433; box-shadow: 0 0 14px rgba(255,43,214,0.2); }
.step-number { min-width: 44px; height: 44px; display: inline-flex; align-items: center; justify-content: center; font-family: 'Press Start 2P', monospace !important; font-size: 0.8rem; color: #0a0a1f; background: #ffd300; border-radius: 4px; box-shadow: 0 0 12px rgba(255,211,0,0.5); }
.step-title { font-size: 1.25rem; font-weight: 700; color: #ffd300; }
.step-sub { color: #b4bce6; font-size: 1rem; margin-top: 3px; }
[data-testid="stRadio"] div[role="radiogroup"] { gap: 8px; flex-wrap: wrap; }
[data-testid="stRadio"] label { background: #141433; border: 2px solid #2a2a66; border-radius: 4px; padding: 8px 16px; }
[data-testid="stRadio"] label:hover { border-color: #00f0ff; }
[data-testid="stRadio"] label:has(input:checked) { border-color: #b6ff3b; box-shadow: 0 0 12px rgba(182,255,59,0.35); }
[data-testid="stRadio"] label:has(input:checked) p { color: #b6ff3b; }
[data-testid="stRadio"] label > div:first-child { display: none; }
[data-testid="stRadio"] label p { font-weight: 700; color: #b4bce6; font-size: 1rem; }
[data-testid="stMetric"] { background: #141433; border: 2px solid #00f0ff; border-radius: 6px; padding: 12px 14px; box-shadow: inset 0 0 14px rgba(0,240,255,0.06), 0 0 10px rgba(0,240,255,0.15); }
[data-testid="stMetricLabel"] p { color: #b4bce6; font-weight: 700; font-size: 0.9rem; }
[data-testid="stMetricValue"] { color: #00f0ff; font-size: 1.5rem; font-weight: 700; }
[data-testid="stVerticalBlockBorderWrapper"] > div { border-color: #2a2a66 !important; border-radius: 8px !important; }
.stButton > button { border-radius: 4px; font-weight: 700; font-size: 0.95rem; background: #141433; color: #00f0ff; border: 2px solid #00f0ff; }
.stButton > button:hover { color: #ffffff; border-color: #ffffff; box-shadow: 0 0 14px rgba(0,240,255,0.6); }
.stButton > button:disabled { opacity: 0.4; }
.stButton > button[kind="primary"] { background: #ff2bd6; color: #ffffff; border: 2px solid #ff2bd6; box-shadow: 0 0 14px rgba(255,43,214,0.5); }
.stButton > button[kind="primary"]:hover { background: #ff5ce3; border-color: #ff5ce3; }
input, [data-baseweb="input"] > div, [data-baseweb="select"] > div { background: #0a0a1f !important; color: #e8ecff !important; border-color: #2a2a66 !important; }
[data-testid="stSidebar"] { background: #0d0d26; border-right: 2px solid #ff2bd6; }
[data-testid="stSidebar"] h2 { font-size: 1.1rem; font-weight: 700; color: #ffd300; }
.legend-chip { display: inline-block; padding: 4px 10px; border-radius: 3px; font-size: 0.9rem; font-weight: 700; margin: 0 8px 8px 0; color: #0a0a1f; }
.chip-current { background: #ff2bd6; box-shadow: 0 0 10px rgba(255,43,214,0.6); }
.chip-explored { background: #7a6cff; box-shadow: 0 0 10px rgba(122,108,255,0.6); }
.chip-goal { background: #b6ff3b; box-shadow: 0 0 10px rgba(182,255,59,0.6); }
.section-banner { position: relative; display: flex; align-items: center; gap: 18px; overflow: hidden; border: 2px solid var(--accent); border-radius: 8px;
  padding: 14px 18px; margin: 0.4rem 0 1.2rem 0; background: linear-gradient(90deg, rgba(20,20,51,0.96), rgba(20,20,51,0.7)); box-shadow: 0 0 18px rgba(0,0,0,0.3), 0 0 14px var(--accent); }
.sec-icon-box { position: relative; overflow: hidden; flex-shrink: 0; width: 60px; height: 60px; display: flex; align-items: center; justify-content: center;
  background: #0d0d26; border: 2px solid var(--accent); box-shadow: 0 0 12px var(--accent); }
.sec-icon { position: relative; z-index: 1; width: 40px; height: 40px; filter: drop-shadow(0 0 4px var(--accent)); }
.sec-kicker { font-family: 'Press Start 2P', monospace; font-size: 0.5rem; color: var(--accent); letter-spacing: 1px; text-shadow: 0 0 6px var(--accent); }
.sec-tag { font-size: 1.2rem; font-weight: 700; color: #e8ecff; margin-top: 8px; }
.sec-chips { display: flex; gap: 8px; flex-wrap: wrap; margin-top: 10px; }
.sec-chip { font-family: 'Press Start 2P', monospace; font-size: 0.45rem; line-height: 1.4; color: var(--accent); background: #0d0d26; border: 2px solid var(--accent); padding: 5px 7px; }
.sec-spark { position: absolute; width: 4px; height: 4px; background: var(--accent); box-shadow: 0 0 6px var(--accent); animation: sparkle 2.4s steps(2, end) infinite; }
.sp1 { top: 12px; right: 26px; } .sp2 { bottom: 14px; right: 70px; animation-delay: 0.6s; } .sp3 { top: 30px; right: 150px; animation-delay: 1.2s; } .sp4 { bottom: 22px; right: 210px; animation-delay: 1.8s; }
@keyframes sparkle { 0%, 100% { opacity: 0.2; } 50% { opacity: 1; } }
.sec-solve { --accent: #00f0ff; } .sec-live { --accent: #b6ff3b; } .sec-compare { --accent: #ffd300; } .sec-race { --accent: #ff2bd6; } .sec-heuristics { --accent: #7a6cff; }
.sec-solve .sec-icon { animation: swing 3s ease-in-out infinite; transform-origin: 50% 50%; }
@keyframes swing { 0%, 100% { transform: rotate(-8deg); } 50% { transform: rotate(8deg); } }
.sec-radar { position: absolute; inset: -30px; z-index: 0; background: conic-gradient(from 0deg, transparent 0 75%, rgba(182,255,59,0.45) 100%); animation: spin 2.4s linear infinite; }
@keyframes spin { to { transform: rotate(360deg); } }
.sec-compare .sec-icon { animation: grow 2.2s ease-in-out infinite alternate; transform-origin: 50% 100%; }
@keyframes grow { 0% { transform: scaleY(0.55); } 100% { transform: scaleY(1); } }
.sec-race::after { content: ""; position: absolute; left: 0; right: 0; bottom: 0; height: 6px; background: repeating-conic-gradient(#ffffff 0 25%, #111122 0 50%) 0 0 / 12px 12px; animation: strip 1.2s linear infinite; }
@keyframes strip { to { background-position: 12px 0; } }
.sec-race .sec-icon { animation: flutter 1.6s ease-in-out infinite; }
@keyframes flutter { 0%, 100% { transform: skewX(0deg); } 50% { transform: skewX(-6deg); } }
.sec-heuristics .sec-icon { animation: pulse 1.8s steps(2, end) infinite; }
@keyframes pulse { 0% { transform: scale(1); } 50% { transform: scale(1.12); } }
.fl { margin: -0.8rem 0 1.4rem 0; }
@keyframes hop { 0%, 100% { transform: translateY(0); } 50% { transform: translateY(-4px); } }
.fl-bubble { position: relative; display: inline-block; max-width: 100%; background: #141433; border: 2px solid #00f0ff; color: #e8ecff; padding: 10px 14px; font-size: 0.95rem; box-shadow: 0 0 12px rgba(0,240,255,0.35); animation: hop 2.4s ease-in-out infinite; }
.fl-bubble::after { content: ""; position: absolute; left: 22px; bottom: -10px; width: 0; height: 0; border-left: 8px solid transparent; border-right: 8px solid transparent; border-top: 10px solid #00f0ff; }
.fl-steps { display: flex; gap: 16px; align-items: center; margin-top: 14px; }
.fl-step { width: 14px; height: 14px; background: #2a2a66; transform: rotate(45deg); box-shadow: inset 0 0 0 2px #1b1b45; animation: step-lit 3s steps(1, end) infinite; }
@keyframes step-lit { 0% { background: #00f0ff; } 16% { background: #00f0ff; } 17%, 100% { background: #2a2a66; } }
.fl-label { font-family: 'Press Start 2P', monospace; font-size: 0.5rem; color: #b6ff3b; margin-top: 10px; letter-spacing: 1px; }
.fl-track { position: relative; display: flex; gap: 4px; padding: 10px; height: 64px; background: #0d0d26; border: 2px solid #b6ff3b; border-radius: 4px; }
.fl-cell { flex: 1; background: #141433; box-shadow: inset 0 -3px 0 #1b1b45; }
.fl-ghost-wrap { position: absolute; top: 10px; left: 10px; animation: ghost-walk 4.5s steps(9, end) infinite; }
.fl-ghost { width: 40px; height: 32px; fill: #b6ff3b; filter: drop-shadow(0 0 4px #b6ff3b); animation: hop 0.5s steps(2, end) infinite; }
@keyframes ghost-walk { 0% { left: 10px; } 100% { left: calc(100% - 50px); } }
.fl-eq { display: flex; align-items: flex-end; gap: 5px; height: 34px; margin-top: 12px; }
.fl-eq i { width: 10px; height: 100%; background: #b6ff3b; transform-origin: bottom; animation: eq 1.1s ease-in-out infinite alternate; }
@keyframes eq { 0% { transform: scaleY(0.2); } 100% { transform: scaleY(1); } }
.fl-board { margin-top: 14px; background: #0d0d26; border: 2px solid #ffd300; padding: 10px 14px; font-family: 'Press Start 2P', monospace; font-size: 0.5rem; line-height: 2.2; color: #e8ecff; }
.fl-hot { color: #ffd300; animation: hot-blink 1.2s steps(2, start) infinite; }
@keyframes hot-blink { to { visibility: hidden; } }
.fl-lights { display: flex; align-items: center; gap: 12px; margin-bottom: 12px; }
.fl-light { width: 16px; height: 16px; border-radius: 50%; background: #2a2a66; animation: light-on 3s steps(1, end) infinite; }
.fl-light.l2 { animation-delay: -1s; } .fl-light.l3 { animation-delay: -2s; }
@keyframes light-on { 0% { background: #ff3b3b; box-shadow: 0 0 10px #ff3b3b; } 33% { background: #ffd300; box-shadow: 0 0 10px #ffd300; } 66%, 100% { background: #b6ff3b; box-shadow: 0 0 10px #b6ff3b; } }
.fl-go { font-family: 'Press Start 2P', monospace; font-size: 0.6rem; color: #ff2bd6; text-shadow: 0 0 8px #ff2bd6; animation: hot-blink 1s steps(2, start) infinite; }
.fl-lane { display: flex; align-items: center; gap: 10px; margin-bottom: 8px; }
.fl-lane-name { width: 52px; font-family: 'Press Start 2P', monospace; font-size: 0.55rem; }
.fl-road { position: relative; flex: 1; height: 36px; background: #0d0d26; border-bottom: 2px dashed #2a2a66; }
.fl-car { position: absolute; top: 10px; left: 0; animation: drive 4s linear infinite; }
.fl-car svg { display: block; width: 30px; height: 15px; }
@keyframes drive { 0% { left: 0; } 100% { left: calc(100% - 34px); } }
.fl-finish { position: absolute; right: 0; top: 0; bottom: 0; width: 12px; background: repeating-conic-gradient(#ffffff 0 25%, #111122 0 50%) 0 0 / 6px 6px; }
.fl-podium { display: flex; align-items: flex-end; justify-content: center; gap: 12px; height: 150px; }
.fl-pillar { position: relative; width: 76px; display: flex; align-items: flex-end; justify-content: center; padding-bottom: 8px; font-family: 'Press Start 2P', monospace; font-size: 0.8rem; color: #0a0a1f; }
.fl-pillar.p1 { height: 130px; background: #ffd300; box-shadow: 0 0 16px rgba(255,211,0,0.5); }
.fl-pillar.p2 { height: 92px; background: #c9d3e8; } .fl-pillar.p3 { height: 62px; background: #c98a4b; }
.fl-crown { position: absolute; top: -28px; left: 50%; margin-left: -13px; animation: hop 1.4s ease-in-out infinite; }
.fl-crown svg { display: block; width: 27px; height: 15px; fill: #ffd300; filter: drop-shadow(0 0 6px #ffd300); }
.fl-ruler { position: relative; height: 40px; margin-top: 16px; background: #0d0d26; border: 2px solid #7a6cff; }
.fl-ticks { position: absolute; left: 12px; right: 90px; bottom: 6px; height: 14px; display: flex; justify-content: space-between; align-items: flex-end; }
.fl-tick { width: 2px; height: 6px; background: #7a6cff; } .fl-tick.big { height: 12px; background: #e8ecff; }
.fl-marker { position: absolute; top: 4px; left: 12px; width: 0; height: 0; margin-left: -7px; border-left: 7px solid transparent; border-right: 7px solid transparent; border-top: 10px solid #ff2bd6; animation: ruler-walk 5s steps(10, end) infinite; }
@keyframes ruler-walk { 0% { left: 12px; } 100% { left: calc(100% - 96px); } }
.fl-goal { position: absolute; right: 10px; top: 8px; width: 60px; height: 24px; border: 2px solid #ffd300; background: repeating-conic-gradient(#ffffff 0 25%, #111122 0 50%) 0 0 / 8px 8px; box-shadow: 0 0 10px #ffd300; }
.fl-ruler-label, .fl-heat-label { font-family: 'Press Start 2P', monospace; font-size: 0.5rem; color: #7a6cff; margin-top: 10px; letter-spacing: 1px; }
.fl-heat { display: grid; grid-template-columns: repeat(8, 1fr); gap: 5px; margin-top: 12px; }
.fl-heat i { height: 18px; background: #3d7bff; animation: heat 2.4s steps(2, end) infinite; }
@keyframes heat { 0% { background: #3d7bff; } 50% { background: #ff2bd6; } 100% { background: #3d7bff; } }
.fl-gauge { position: relative; height: 26px; border: 2px solid #7a6cff; background: linear-gradient(90deg, #3d7bff, #7a6cff 40%, #ff2bd6 75%, #ff5c5c); }
.fl-needle { position: absolute; top: -14px; left: 0; width: 0; height: 0; margin-left: -9px; border-left: 9px solid transparent; border-right: 9px solid transparent; border-top: 12px solid #ffffff; animation: sway 3s ease-in-out infinite; }
@keyframes sway { 0%, 100% { left: 6%; } 50% { left: 92%; } }
.fl-gauge-labels { display: flex; justify-content: space-between; align-items: center; gap: 12px; margin-top: 12px; font-family: 'Press Start 2P', monospace; font-size: 0.5rem; color: #b4bce6; }
.fl-gauge-text { font-family: 'Space Grotesk', sans-serif; font-size: 0.95rem; color: #e8ecff; text-align: center; }
.fl-range { position: relative; height: 64px; margin-top: 16px; background: #0d0d26; border: 2px solid #7a6cff; overflow: hidden; }
.fl-bullseye { position: absolute; right: 26px; top: 8px; width: 44px; height: 44px; border-radius: 50%; background: repeating-radial-gradient(#ff2bd6 0 5px, #7a6cff 5px 10px, #0d0d26 10px 14px); box-shadow: 0 0 12px #ff2bd6; }
.fl-dart { position: absolute; top: 28px; width: 46px; height: 6px; background: #e8ecff; box-shadow: 0 0 8px #7a6cff; animation: dart-fly 4s ease-in infinite; }
.fl-dart::before { content: ''; position: absolute; right: -6px; top: -4px; width: 0; height: 0; border-top: 7px solid transparent; border-bottom: 7px solid transparent; border-left: 8px solid #ffd300; }
@keyframes dart-fly { 0% { left: -60px; opacity: 1; } 55% { left: calc(100% - 92px); opacity: 1; } 90% { left: calc(100% - 92px); opacity: 1; } 100% { left: calc(100% - 92px); opacity: 0; } }
.fl-bull { position: absolute; left: 14px; top: 20px; font-family: 'Press Start 2P', monospace; font-size: 0.55rem; color: #ffd300; text-shadow: 0 0 8px #ffd300; animation: bull-pop 4s steps(1, end) infinite; }
@keyframes bull-pop { 0%, 55% { opacity: 0; } 60%, 92% { opacity: 1; } 100% { opacity: 0; } }
.fl-bubbles { position: relative; height: 0; }
.fl-bub { position: absolute; bottom: 0; width: 26px; height: 26px; border-radius: 50%; background: #141433; border: 2px solid #7a6cff; color: #e8ecff; font-family: 'Press Start 2P', monospace; font-size: 0.5rem; display: flex; align-items: center; justify-content: center; box-shadow: 0 0 10px rgba(122,108,255,0.6); animation: rise 3.6s ease-out infinite; }
@keyframes rise { 0% { transform: translateY(0); opacity: 0; } 15% { opacity: 1; } 100% { transform: translateY(-120px); opacity: 0; } }
.b1 { left: 12px; animation-delay: -0.7s; } .b2 { left: 60px; animation-delay: -1.4s; } .b3 { left: 120px; animation-delay: -2.1s; } .b4 { left: 210px; animation-delay: -2.8s; } .b5 { left: 300px; animation-delay: -3.5s; }
.fl-cars .fl-a { color: #00f0ff; } .fl-cars .fl-b { color: #ffd300; } .fl-cars .fl-c { color: #ff2bd6; }
.fl-cars .fl-car.fl-a { animation-duration: 3.2s; } .fl-cars .fl-car.fl-b { animation-duration: 5.6s; } .fl-cars .fl-car.fl-c { animation-duration: 4.4s; }
</style>"""

# Extra CSS that depends on the section colours (written out per section, so it never relies on inline styles)
SECTION_CSS = "".join(
    f".{cls} .sec-icon-box {{ border-color: {COLORS[c]}; box-shadow: 0 0 12px {COLORS[c]}; }}"
    f".{cls} .sec-kicker {{ color: {COLORS[c]}; }}"
    for _, _, c, cls, _, _ in SECTIONS.values()
)
CSS = CSS.replace("</style>", SECTION_CSS + "".join(
    [f".fl-step:nth-child({i}) {{ animation-delay: -{(i - 1) * 0.5:.1f}s; }}" for i in range(1, 7)]
    + [f".fl-eq i:nth-child({i}) {{ animation-delay: -{(i * 0.13) % 1.1:.2f}s; }}" for i in range(1, 13)]
    + [f".fl-heat i:nth-child({i}) {{ animation-delay: -{(i - 1) * 0.3:.1f}s; }}" for i in range(1, 9)]
    + ["</style>"]))


# ---------------------------------------------------------------- splash screen
SPLASH_CSS = """<style>
.splash { position: fixed; inset: 0; z-index: 999999; overflow: hidden; display: flex; flex-direction: column; align-items: center;
  justify-content: center; gap: 26px; background: radial-gradient(ellipse at top, #241a66 0%, #0a0a1f 65%); font-family: 'Press Start 2P', monospace; color: #e8ecff; }
.splash .stars i { position: absolute; width: 3px; height: 3px; background: #fff; animation: twinkle 2.8s steps(2, start) infinite; }
@keyframes twinkle { 0%, 100% { opacity: 0.2; } 50% { opacity: 1; } }
.sp-title { font-size: 26px; color: #00f0ff; text-align: center; line-height: 1.5; text-shadow: 3px 3px 0 #ff2bd6, 0 0 16px rgba(0,240,255,0.6); animation: flicker 4s infinite; }
.sp-title span { color: #ffd300; text-shadow: 3px 3px 0 #b77a10, 0 0 16px rgba(255,211,0,0.6); }
@keyframes flicker { 0%, 100% { opacity: 1; } 47% { opacity: 1; } 48% { opacity: 0.6; } 49% { opacity: 1; } }
.sp-field { position: relative; width: min(92vw, 560px); height: 230px; }
.sp-row { position: absolute; top: 10px; left: 0; right: 0; display: flex; justify-content: space-between; }
.invader { position: relative; width: 33px; height: 24px; animation: march 1.6s steps(1, end) infinite; }
.invader svg { position: absolute; left: 0; top: 0; }
.inv-a { animation: frameA 0.8s steps(1, end) infinite; } .inv-b { animation: frameB 0.8s steps(1, end) infinite; }
@keyframes frameA { 0%, 49% { visibility: visible; } 50%, 100% { visibility: hidden; } }
@keyframes frameB { 0%, 49% { visibility: hidden; } 50%, 100% { visibility: visible; } }
@keyframes march { 0%, 100% { transform: translateY(0); } 50% { transform: translateY(12px); } }
.sp-cannon { position: absolute; bottom: 0; left: 50%; width: 33px; margin-left: -16px; }
.sp-bolt { position: absolute; bottom: 42px; left: 50%; width: 3px; height: 16px; margin-left: -1px; background: #b6ff3b; box-shadow: 0 0 10px #b6ff3b; animation: shoot 1.2s steps(12, end) infinite; }
@keyframes shoot { 0% { transform: translateY(0); opacity: 1; } 85% { opacity: 1; } 100% { transform: translateY(-190px); opacity: 0; } }
.sp-bar { width: min(80vw, 380px); height: 16px; background: #141433; box-shadow: 0 0 0 3px #ff2bd6; overflow: hidden; }
.sp-bar div { height: 100%; width: 30%; background: repeating-linear-gradient(90deg, #b6ff3b 0 12px, #5a9a10 12px 16px); animation: sweep 1.6s linear infinite; }
@keyframes sweep { 0% { transform: translateX(-100%); } 100% { transform: translateX(340%); } }
.sp-tip { position: relative; height: 22px; width: min(90vw, 560px); text-align: center; font-size: 11px; color: #ffd300; }
.sp-tip span { position: absolute; left: 0; right: 0; opacity: 0; animation: tip 5.6s steps(1, end) infinite; }
.sp-tip span:nth-child(1) { animation-name: tipA; } .sp-tip span:nth-child(2) { animation-name: tipB; }
.sp-tip span:nth-child(3) { animation-name: tipC; } .sp-tip span:nth-child(4) { animation-name: tipD; }
@keyframes tipA { 0%, 24% { opacity: 1; } 25%, 100% { opacity: 0; } }
@keyframes tipB { 0%, 24% { opacity: 0; } 25%, 49% { opacity: 1; } 50%, 100% { opacity: 0; } }
@keyframes tipC { 0%, 49% { opacity: 0; } 50%, 74% { opacity: 1; } 75%, 100% { opacity: 0; } }
@keyframes tipD { 0%, 74% { opacity: 0; } 75%, 99% { opacity: 1; } 100% { opacity: 0; } }
</style>"""
SPLASH_TIPS = ["Shuffling tiles...", "Warming up A* search...", "Counting inversions...", "Teaching the AI to slide..."]


def splash_html():
    invaders = "".join(
        f'<div class="invader" style="animation-delay:{i * 0.12:.2f}s">'
        + pixel_svg("invader_a", c, "inv-a", 3) + pixel_svg("invader_b", c, "inv-b", 3) + "</div>"
        for i, c in enumerate(["#ff2bd6", "#00f0ff", "#b6ff3b", "#ffd300", "#7a6cff"]))
    stars = "".join(f'<i style="left:{(i * 37) % 100}%;top:{(i * 53) % 100}%;animation-delay:{(i % 7) * 0.4:.1f}s"></i>'
                    for i in range(40))
    tips = "".join(f"<span>{t}</span>" for t in SPLASH_TIPS)
    return (SPLASH_CSS + '<div class="splash"><div class="stars">' + stars + '</div>'
            '<div class="sp-title">8<span>&middot;</span>PUZZLE SOLVER</div><div class="sp-field">'
            f'<div class="sp-row">{invaders}</div><div class="sp-bolt"></div>'
            f'<div class="sp-cannon">{pixel_svg("cannon", "#00f0ff", "cannon", 3)}</div></div>'
            '<div class="sp-bar"><div></div></div><div class="sp-tip">' + tips + '</div></div>')



BOARD_JS = """
function board(state, kind, width, hl) {
  var cell = Math.floor((width - 20) / 3);
  var font = Math.max(Math.floor(cell / 2), 10);
  var cells = "";
  for (var i = 0; i < state.length; i++) {
    var v = state[i];
    if (v === 0) {
      cells += '<div style="height:' + cell + 'px;border-radius:8px;background:repeating-linear-gradient(45deg,#f4f7fb,#f4f7fb 6px,#ffffff 6px,#ffffff 12px);box-shadow:inset 0 2px 6px rgba(0,0,0,0.08)"></div>';
    } else {
      var border = (hl === v) ? "#ffd300" : GLOW[kind];
      cells += '<div style="height:' + cell + 'px;border-radius:' + Math.floor(cell / 5) + 'px;background:' + COLORS[kind] +
        ';border:2px solid ' + border + ';box-shadow:0 ' + Math.floor(cell / 9) + 'px 0 rgba(0,0,0,0.45), 0 0 14px ' + GLOW[kind] +
        ', inset 0 2px 0 rgba(255,255,255,0.25);display:flex;align-items:center;justify-content:center;font-family:Press Start 2P,monospace;font-size:' +
        font + 'px;color:#ffffff;text-shadow:0 0 8px ' + GLOW[kind] + '">' + v + '</div>';
    }
  }
  return '<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:6px;width:' + width +
    'px;padding:10px;margin:auto;border-radius:10px;background:#0d0d26;border:2px solid #00f0ff;box-shadow:0 0 0 3px #0a0a1f,0 0 0 5px #ff2bd6,0 0 26px rgba(0,240,255,0.35)">' +
    cells + '</div>';
}
"""

PLAYER_SHELL = """<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Press+Start+2P&family=Space+Grotesk:wght@400;500;700&display=swap" rel="stylesheet">
<style>
  html, body { margin: 0; background: transparent; color: #e8ecff; font-family: 'Space Grotesk', 'Segoe UI', sans-serif; font-size: 15px; }
  .controls { display: flex; gap: 8px; flex-wrap: wrap; align-items: center; margin-bottom: 10px; }
  button { font-family: 'Space Grotesk', sans-serif; font-weight: 700; font-size: 14px; background: #141433; color: #00f0ff; border: 2px solid #00f0ff; border-radius: 4px; padding: 7px 14px; cursor: pointer; }
  button:hover { color: #ffffff; border-color: #ffffff; }
  button.primary { background: #ff2bd6; border-color: #ff2bd6; color: #ffffff; }
  button:disabled { opacity: 0.4; cursor: default; }
  .pos { margin-left: auto; color: #b4bce6; font-size: 14px; }
  .sliders { display: flex; gap: 18px; align-items: center; flex-wrap: wrap; color: #b4bce6; font-size: 14px; margin-bottom: 12px; }
  .sliders input[type=range] { accent-color: #ff2bd6; }
  .row { display: flex; gap: 16px; flex-wrap: wrap; justify-content: center; }
  .col { flex: 1; min-width: 250px; }
  .label { text-align: center; font-size: 13px; color: #b4bce6; margin-bottom: 6px; }
  .caption { margin-top: 12px; font-size: 15px; line-height: 1.5; }
  .hist { display: flex; flex-wrap: wrap; gap: 12px; } .mini { width: 90px; }
  .grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; }
  .card { border: 2px solid #2a2a66; border-radius: 8px; background: #141433; padding: 10px; text-align: center; }
  .name { font-weight: 700; margin-bottom: 6px; }
  .bar { height: 8px; background: #2a2a66; border-radius: 4px; overflow: hidden; margin: 8px 0; }
  .bar div { height: 100%; background: #ff2bd6; }
  .small { font-size: 13px; color: #b4bce6; }
  @media (max-width: 760px) { .grid { grid-template-columns: repeat(2, 1fr); } }
</style></head><body>
<div class="controls">
  <button id="prev">◀ Previous</button><button id="play" class="primary">▶ Play</button><button id="next">Next ▶</button><button id="reset">↺ Reset</button>
  <span class="pos" id="pos"></span>
</div>
<div class="sliders">
  <label style="flex:1;min-width:180px">Frame <input id="scrub" type="range" min="0" max="__MAX__" value="0" style="width:100%"></label>
  <label>Speed <input id="speed" type="range" min="0.3" max="3" step="0.1" value="__SPEED__" style="width:140px"> <span id="sv"></span></label>
</div>
<div id="stage"></div>
<script>
var DATA = __DATA__, N = __N__, COLORS = __COLORS__, GLOW = __GLOW__;
__BOARD__
__RENDER__
var k = 0, timer = null;
function $(id) { return document.getElementById(id); }
function show() {
  render(k);
  $('scrub').value = k;
  $('pos').textContent = 'Frame ' + (k + 1) + ' of ' + N;
  $('play').textContent = timer ? '❚❚ Pause' : '▶ Play';
  $('prev').disabled = !!timer; $('next').disabled = !!timer;
}
function speedMs() { return parseFloat($('speed').value) * 1000; }
function tick() { if (k >= N - 1) { stop(); return; } k++; show(); }
function stop() { if (timer) { clearInterval(timer); timer = null; } show(); }
function start() { if (k >= N - 1) { k = 0; } timer = setInterval(tick, speedMs()); show(); }
$('play').onclick = function () { if (timer) stop(); else start(); };
$('prev').onclick = function () { if (!timer && k > 0) { k--; show(); } };
$('next').onclick = function () { if (!timer && k < N - 1) { k++; show(); } };
$('reset').onclick = function () { stop(); k = 0; show(); };
$('scrub').oninput = function () { stop(); k = parseInt(this.value, 10); show(); };
$('speed').oninput = function () { $('sv').textContent = this.value + ' s'; if (timer) { clearInterval(timer); timer = setInterval(tick, speedMs()); } };
$('sv').textContent = $('speed').value + ' s';
$('scrub').max = Math.max(N - 1, 0);
show();
</script></body></html>"""

SOLVE_RENDER = """function render(k) {
  document.getElementById('stage').innerHTML = '<div class="row">' +
    '<div class="col"><div class="label">Current state</div>' + board(DATA.states[k], 'current', 240, DATA.hl[k]) + '</div>' +
    '<div class="col"><div class="label">Goal state</div>' + board(DATA.goal, 'goal', 240, null) + '</div></div>' +
    '<p class="caption">' + DATA.text[k] + '</p>';
}"""

LIVE_RENDER = """function render(k) {
  var hist = '';
  for (var i = 0; i < DATA.history[k].length; i++) hist += '<div class="mini">' + board(DATA.history[k][i], 'explored', 90, null) + '</div>';
  document.getElementById('stage').innerHTML = '<div class="row">' +
    '<div class="col"><div class="label">' + DATA.text[k] + '</div>' + board(DATA.states[k], 'current', 240, null) + '</div>' +
    '<div class="col"><div class="label">Goal state</div>' + board(DATA.goal, 'goal', 240, null) + '</div></div>' +
    (hist ? '<div class="label" style="margin-top:14px">Recently explored (newest first)</div><div class="hist">' + hist + '</div>' : '');
}"""

RACE_RENDER = """function render(k) {
  var html = '';
  for (var a = 0; a < DATA.names.length; a++) {
    var total = DATA.total[a], shown = DATA.shown[a][k], finished = DATA.done[a][k];
    var kind = (finished && DATA.found[a]) ? 'goal' : 'current';
    var pct = Math.round(100 * shown / total);
    html += '<div class="card"><div class="name">' + DATA.names[a] + '</div>' + board(DATA.states[a][k], kind, 150, null) +
      '<div class="bar"><div style="width:' + pct + '%"></div></div><div class="small">' + shown.toLocaleString() +
      ' of ' + total.toLocaleString() + ' states &middot; ' + (finished ? 'Finished: ' + DATA.result[a] : 'Searching...') + '</div></div>';
  }
  document.getElementById('stage').innerHTML = '<div class="grid">' + html + '</div>';
}"""


BOARD_COLORS = {
    "normal": "linear-gradient(160deg, #2a2a66 0%, #1b1b45 100%)",
    "current": "linear-gradient(160deg, #ff5ce3 0%, #ff2bd6 100%)",
    "explored": "linear-gradient(160deg, #8f85ff 0%, #5b4fd6 100%)",
    "goal": "linear-gradient(160deg, #d4ff7a 0%, #b6ff3b 100%)",
}
BOARD_GLOW = {"normal": "rgba(0,240,255,0.55)", "current": "rgba(255,43,214,0.8)",
              "explored": "rgba(122,108,255,0.7)", "goal": "rgba(182,255,59,0.8)"}



def board_html(board, kind="normal", width=160, highlight=None):
    """A 3x3 board as HTML; `highlight` outlines one tile number in gold."""
    cell = (width - 20) // 3
    font = max(cell // 2, 10)
    cells = []
    for value in board:
        if value == 0:
            cells.append(f'<div style="height:{cell}px;border-radius:8px;background:repeating-linear-gradient(45deg,#f4f7fb,#f4f7fb 6px,#ffffff 6px,#ffffff 12px);box-shadow:inset 0 2px 6px rgba(0,0,0,0.08)"></div>')
        else:
            border = COLORS["amber"] if highlight == value else BOARD_GLOW[kind]
            cells.append(f'<div style="height:{cell}px;border-radius:{cell // 5}px;background:{BOARD_COLORS[kind]};border:2px solid {border};'
                         f'box-shadow:0 {cell // 9}px 0 rgba(0,0,0,0.45), 0 0 14px {BOARD_GLOW[kind]}, inset 0 2px 0 rgba(255,255,255,0.25);'
                         f'display:flex;align-items:center;justify-content:center;font-family:Press Start 2P,monospace;font-size:{font}px;'
                         f'color:#ffffff;text-shadow:0 0 8px {BOARD_GLOW[kind]}">{value}</div>')
    return (f'<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:6px;width:{width}px;padding:10px;margin:auto;border-radius:10px;'
            f'background:#0d0d26;border:2px solid #00f0ff;box-shadow:0 0 0 3px #0a0a1f, 0 0 0 5px #ff2bd6, 0 0 26px rgba(0,240,255,0.35)">'
            + "".join(cells) + "</div>")


def section(name):
    """The themed banner for a tab, with its playful element underneath."""
    num, icon, accent, anim, tagline, chips = SECTIONS[name]
    extra = '<div class="sec-radar"></div>' if anim == "sec-live" else ""
    sparks = "".join(f'<span class="sec-spark sp{i}"></span>' for i in range(1, 5))
    chip_html = "".join(f'<span class="sec-chip">{c}</span>' for c in chips)
    banner = (f'<div class="section-banner {anim}">{sparks}<div class="sec-icon-box">{extra}'
              + pixel_svg(icon, COLORS[accent], "sec-icon", 4) + '</div><div>'
              f'<div class="sec-kicker">STAGE {num} &middot; {name.upper()}</div>'
              f'<div class="sec-tag">{tagline}</div><div class="sec-chips">{chip_html}</div></div></div>')
    return banner + FLOURISH[name]()


def flourish_solve():
    steps = "".join('<span class="fl-step"></span>' for _ in range(6))
    return ('<div class="fl"><div class="fl-bubble">Tip: A* adds a guess of the distance left, so it checks fewer states than BFS.</div>'
            f'<div class="fl-steps">{steps}</div><div class="fl-label">Replay: step by step</div></div>')


def flourish_live():
    cells = "".join('<div class="fl-cell"></div>' for _ in range(10))
    bars = "".join("<i></i>" for _ in range(12))
    return (f'<div class="fl"><div class="fl-track">{cells}<div class="fl-ghost-wrap">'
            + pixel_svg("ghost", COLORS["lime"], "fl-ghost", 4) + '</div></div>'
            f'<div class="fl-label">The ghost explores one state at a time</div><div class="fl-eq">{bars}</div></div>')


def flourish_race():
    rows = "".join(
        f'<div class="fl-lane"><span class="fl-lane-name fl-{k}">{name}</span><div class="fl-road">'
        f'<div class="fl-car fl-{k}">' + pixel_svg("car", color, "", 3) + '</div><div class="fl-finish"></div></div></div>'
        for name, k, color in (("A*", "a", COLORS["cyan"]), ("BFS", "b", COLORS["amber"]), ("DFS", "c", COLORS["magenta"])))
    lights = ('<div class="fl-lights"><i class="fl-light"></i><i class="fl-light l2"></i>'
              '<i class="fl-light l3"></i><span class="fl-go">GO!</span></div>')
    return f'<div class="fl fl-cars">{lights}{rows}</div>'


def flourish_compare():
    return ('<div class="fl"><div class="fl-podium"><div class="fl-pillar p2">2</div>'
            '<div class="fl-pillar p1"><span class="fl-crown">' + pixel_svg("crown", COLORS["amber"], "", 3) + '</span>1</div>'
            '<div class="fl-pillar p3">3</div></div>'
            '<div class="fl-board"><div class="fl-hot">1 &middot; FEWEST STATES</div><div>2 &middot; SHORTEST PATH</div><div>3 &middot; SPEED</div></div></div>')


def flourish_heuristics():
    ticks = "".join(f'<span class="fl-tick{" big" if i % 5 == 0 else ""}"></span>' for i in range(11))
    heat = "".join("<i></i>" for _ in range(8))
    bubbles = "".join(f'<span class="fl-bub b{i}">h</span>' for i in range(1, 6))
    return ('<div class="fl"><div class="fl-gauge"><div class="fl-needle"></div></div>'
            '<div class="fl-gauge-labels"><span>COLD</span><span class="fl-gauge-text">Hot or cold? A heuristic guesses how close each state is.</span><span>HOT</span></div>'
            f'<div class="fl-heat-label">HOT SPOTS</div><div class="fl-heat">{heat}</div>'
            '<div class="fl-ruler-label">Walking the distance to the goal</div>'
            f'<div class="fl-ruler"><div class="fl-ticks">{ticks}</div><span class="fl-marker"></span><span class="fl-goal"></span></div>'
            '<div class="fl-range"><div class="fl-bullseye"></div><div class="fl-dart"></div><div class="fl-bull">BULLSEYE!</div></div>'
            f'<div class="fl-bubbles">{bubbles}</div></div>')


FLOURISH = {"Solve": flourish_solve, "Live search": flourish_live, "Compare": flourish_compare,
            "Race": flourish_race, "Heuristics": flourish_heuristics}


def legend_html():
    return ('<span class="legend-chip chip-current">Current state</span>'
            '<span class="legend-chip chip-explored">Previously explored</span>'
            '<span class="legend-chip chip-goal">Goal state</span>')



GAME_SHELL = """<!doctype html>
<html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Press+Start+2P&family=Space+Grotesk:wght@400;500;700&display=swap" rel="stylesheet">
<style>
  html, body { margin: 0; background: transparent; color: #f1ecff; font-family: 'Space Grotesk', 'Segoe UI', sans-serif; font-size: 15px; }
  *, *::before, *::after { box-sizing: border-box; }
  .cabinet { position: relative; overflow: hidden; margin: 14px; padding: 22px 16px 0; background-color: #1b1140;
    background-image: radial-gradient(#ffffff 1px, transparent 1.5px), radial-gradient(#cfc4ff 1px, transparent 1.5px), linear-gradient(180deg, #2a1656 0%, #1b1140 55%, #120c2e 100%);
    background-size: 90px 90px, 150px 150px, 100% 100%; background-position: 0 0, 40px 60px, 0 0;
    box-shadow: 0 -5px 0 #ff2bd6, 0 5px 0 #ff2bd6, -5px 0 0 #ff2bd6, 5px 0 0 #ff2bd6, 0 0 0 10px #0d0826, 0 0 40px rgba(255,43,214,0.35); }
  .cabinet::after { content: ""; position: absolute; inset: 0; pointer-events: none; z-index: 3; background: repeating-linear-gradient(0deg, rgba(0,0,0,0.10) 0 1px, transparent 1px 3px); }
  .bgfx { position: absolute; left: 0; top: 0; width: 100%; height: 100%; z-index: 0; pointer-events: none; }
  .content { position: relative; z-index: 1; }
  .skyline { display: block; width: calc(100% + 32px); height: auto; margin: 22px -16px 0; image-rendering: pixelated; }
  .title { text-align: center; font-family: 'Press Start 2P', monospace; font-size: 20px; line-height: 1.4; color: #ffd34d; letter-spacing: 1px; margin: 4px 0 8px; animation: flicker 5s infinite;
    text-shadow: 3px 3px 0 #ff2bd6, -2px 0 0 #3b2300, 2px 0 0 #3b2300, 0 -2px 0 #3b2300, 0 2px 0 #3b2300; }
  .title span { color: #00f0ff; text-shadow: 3px 3px 0 #0b5a66, -2px 0 0 #3b2300, 2px 0 0 #3b2300, 0 -2px 0 #3b2300, 0 2px 0 #3b2300; }
  .subtitle { text-align: center; font-family: 'Press Start 2P', monospace; font-size: 7px; line-height: 1.8; color: #00f0ff; letter-spacing: 1px; margin-bottom: 16px; }
  @keyframes flicker { 0%, 100% { opacity: 1; } 47% { opacity: 1; } 48% { opacity: 0.6; } 49% { opacity: 1; } 83% { opacity: 1; } 84% { opacity: 0.7; } 85% { opacity: 1; } }
  .bar { display: flex; gap: 12px; flex-wrap: wrap; align-items: center; justify-content: center; margin-bottom: 12px; }
  .seg { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; justify-content: center; }
  .seg-label { font-family: 'Press Start 2P', monospace; font-size: 7px; color: #ffd34d; margin-right: 4px; text-shadow: 2px 2px 0 #3b2300; }
  button { font-family: 'Press Start 2P', monospace; font-size: 9px; line-height: 1; background: #ffd34d; color: #3b2300; border: 0; border-radius: 0; padding: 11px 12px 9px; cursor: pointer;
    box-shadow: inset 0 -4px 0 #b77a10, 0 -3px 0 #3b2300, 0 3px 0 #3b2300, -3px 0 0 #3b2300, 3px 0 0 #3b2300; transition: filter 0.12s; }
  button:hover:not(:disabled) { filter: brightness(1.12); }
  button:active:not(:disabled) { transform: translateY(2px); }
  button:disabled { opacity: 0.45; cursor: default; filter: grayscale(0.4); }
  button.primary { background: #3d7bff; color: #ffffff; text-shadow: 2px 2px 0 #0b1a4a; box-shadow: inset 0 -4px 0 #1f4fbf, 0 -3px 0 #0b1a4a, 0 3px 0 #0b1a4a, -3px 0 0 #0b1a4a, 3px 0 0 #0b1a4a; }
  button.on { background: #b6ff3b; box-shadow: inset 0 -4px 0 #5a9a10, 0 -3px 0 #2d4d08, 0 3px 0 #2d4d08, -3px 0 0 #2d4d08, 3px 0 0 #2d4d08; }
  .status { text-align: center; font-family: 'Press Start 2P', monospace; font-size: 10px; line-height: 1.6; color: #ffd34d; min-height: 28px; margin: 6px 0 16px; text-shadow: 2px 2px 0 #3b2300; }
  .status.blink { animation: blink 1.1s steps(2, start) infinite; }
  @keyframes blink { to { visibility: hidden; } }
  .stage { display: flex; flex-wrap: wrap; gap: 26px; justify-content: center; position: relative; }
  .fx { position: absolute; left: 0; top: 0; width: 100%; height: 100%; pointer-events: none; z-index: 2; }
  .panel { width: min(100%, 300px); }
  .phead { display: flex; justify-content: space-between; align-items: center; gap: 8px; margin-bottom: 12px; }
  .pname { font-family: 'Press Start 2P', monospace; font-size: 8px; line-height: 1; color: #ffffff; background: #6d4cff; padding: 8px 9px 7px; text-shadow: 2px 2px 0 #2b1c63;
    box-shadow: inset 0 -3px 0 #3f2a9e, 0 0 0 2px #0d0826, 0 0 0 4px #c9b8ff; }
  .pstat { font-size: 13px; color: #d6d0ff; text-align: right; }
  .board { position: relative; width: 100%; padding: 12px; background: #120c2e; box-shadow: 0 -5px 0 #ffd34d, 0 5px 0 #ffd34d, -5px 0 0 #ffd34d, 5px 0 0 #ffd34d, 0 0 0 10px #0d0826, 0 0 30px rgba(255,211,77,0.25); }
  .board.shake { animation: shake 0.3s; }
  @keyframes shake { 0%, 100% { transform: translateX(0); } 25% { transform: translateX(-7px); } 75% { transform: translateX(7px); } }
  .board.won { animation: victory 1s ease-in-out 3; }
  @keyframes victory { 0%, 100% { box-shadow: 0 -5px 0 #b6ff3b, 0 5px 0 #b6ff3b, -5px 0 0 #b6ff3b, 5px 0 0 #b6ff3b, 0 0 0 10px #0d0826, 0 0 28px rgba(182,255,59,0.4); }
    50% { box-shadow: 0 -6px 0 #b6ff3b, 0 6px 0 #b6ff3b, -6px 0 0 #b6ff3b, 6px 0 0 #b6ff3b, 0 0 0 10px #0d0826, 0 0 48px rgba(182,255,59,0.9); } }
  .inner { position: relative; width: 100%; aspect-ratio: 1; }
  .tile { position: absolute; top: 0; left: 0; width: calc((100% - 12px) / 3); aspect-ratio: 1; display: flex; align-items: center; justify-content: center;
    font-family: 'Press Start 2P', monospace; font-size: clamp(14px, 6.5vw, 24px); color: #ffffff; cursor: pointer; user-select: none;
    transition: transform 0.2s ease-out, box-shadow 0.2s, filter 0.15s; }
  .tile.num:hover { filter: brightness(1.15); }
  .tile.blank { background-color: #070514; background-image: radial-gradient(#2a2466 1.5px, transparent 1.5px); background-size: 8px 8px; box-shadow: inset 4px 4px 0 #02010a; cursor: default; }
  .k-normal { background: #3d7bff; text-shadow: 3px 3px 0 #0b1a4a; box-shadow: inset -5px -5px 0 #1f4fbf, inset 5px 5px 0 #8fb6ff, 0 6px 0 #0b1a4a; }
  .k-current { background: #ff4fc8; text-shadow: 3px 3px 0 #5a0a40; box-shadow: inset -5px -5px 0 #b3197f, inset 5px 5px 0 #ffb3e8, 0 6px 0 #5a0a40; }
  .k-explored { background: #8b5cf6; text-shadow: 3px 3px 0 #2b1266; box-shadow: inset -5px -5px 0 #5226b8, inset 5px 5px 0 #c9b3ff, 0 6px 0 #2b1266; }
  .tile.hl { box-shadow: inset -5px -5px 0 #b77a10, inset 5px 5px 0 #fff3b0, 0 0 0 3px #ffd34d, 0 6px 0 #3b2300; }
  .tile.pop { animation: pop 0.5s ease-out; }
  @keyframes pop { 0% { filter: brightness(2.3) saturate(1.5); } 100% { filter: none; } }
  .board.won .tile.num { background: #b6ff3b; color: #1a2e05; text-shadow: 3px 3px 0 #2d4d08; box-shadow: inset -5px -5px 0 #5a9a10, inset 5px 5px 0 #eaffc0, 0 6px 0 #2d4d08; }
  .pbar { height: 12px; background: #0d0826; margin-top: 14px; box-shadow: 0 0 0 3px #ffd34d; }
  .pbar div { height: 100%; width: 0; background: repeating-linear-gradient(90deg, #b6ff3b 0 12px, #5a9a10 12px 16px); transition: width 0.2s; }
  .banner { display: none; margin: 22px auto 0; max-width: 680px; text-align: center; background: #1e1447; padding: 20px 20px 18px; color: #f1ecff; font-weight: 500; font-size: 15px; line-height: 1.6;
    box-shadow: 0 -4px 0 #ffd34d, 0 4px 0 #ffd34d, -4px 0 0 #ffd34d, 4px 0 0 #ffd34d, 0 0 0 8px #0d0826; }
  .banner.show { display: block; animation: rise 0.45s ease-out; }
  @keyframes rise { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: none; } }
  .banner .clear { font-family: 'Press Start 2P', monospace; font-size: 18px; line-height: 1.4; color: #ffd34d; text-shadow: 3px 3px 0 #ff2bd6, -2px 0 0 #3b2300, 2px 0 0 #3b2300, 0 -2px 0 #3b2300, 0 2px 0 #3b2300; margin-bottom: 10px; }
  .banner .clear.lose { color: #ff4fc8; text-shadow: 3px 3px 0 #5a0a40, -2px 0 0 #3b2300, 2px 0 0 #3b2300, 0 -2px 0 #3b2300, 0 2px 0 #3b2300; }
  .banner .stars { font-family: 'Press Start 2P', monospace; font-size: 22px; letter-spacing: 6px; color: #ffd34d; text-shadow: 3px 3px 0 #b77a10; margin: 4px 0 12px; }
  .banner .stars .dim { color: #2a2466; text-shadow: none; }
  .help { margin-top: 16px; text-align: center; color: #d6d0ff; font-size: 13px; line-height: 2; }
  kbd { font-family: 'Press Start 2P', monospace; font-size: 8px; background: #ffd34d; color: #3b2300; padding: 4px 6px 3px; box-shadow: inset 0 -3px 0 #b77a10; }
  @media (prefers-reduced-motion: reduce) { .title, .status.blink, .board.won, .banner.show, .tile.pop, .board.shake { animation: none; } }
</style></head>
<body>
<div class="cabinet" id="cab">
  <canvas class="bgfx" id="bg"></canvas>
  <div class="content">
    <div class="title">SLIDE<span>&middot;</span>ARCADE</div>
    <div class="subtitle">SLIDE THE TILES HOME &nbsp;&middot;&nbsp; BEAT THE CLOCK &nbsp;&middot;&nbsp; BEAT THE AI</div>
    <div class="bar">
      <div class="seg"><span class="seg-label">Mode</span>
        <button data-mode="solo">Solo</button><button data-mode="ai">vs AI</button><button data-mode="friend">vs Friend</button></div>
      <div class="seg" id="diffGroup"><span class="seg-label">AI speed</span>
        <button data-diff="Easy">Easy</button><button data-diff="Medium">Medium</button><button data-diff="Hard">Hard</button></div>
    </div>
    <div class="bar">
      <button id="start" class="primary">&#9654; Start</button><button id="restart">&#8634; Restart</button><button id="sound">&#9835; Sound on</button>
    </div>
    <div class="status" id="status"></div>
    <div class="stage" id="stage"></div>
    <canvas class="fx" id="fx"></canvas>
    <div class="banner" id="banner"></div>
    <div class="help" id="help"></div>
    __SKYLINE__
  </div>
</div>
<script>
var DATA = __DATA__;
var CONF = ['#00f0ff', '#ff2bd6', '#b6ff3b', '#ffd300', '#7a6cff'];
var TOTAL_TILES = DATA.goal.filter(function (v) { return v !== 0; }).length;
var $ = function (id) { return document.getElementById(id); };
var stage = $('stage'), fx = $('fx'), bg = $('bg'), cab = $('cab'), statusEl = $('status'), banner = $('banner'), helpEl = $('help'), soundBtn = $('sound');
var game = { mode: 'solo', diff: 'Medium', phase: 'ready', t0: 0, tEnd: 0, boards: [], aiStep: 0, aiTimer: null, clock: null, best: null, soundOn: true };

// Pure puzzle rules. Boards are arrays of 9 numbers in reading order; 0 is the gap.
function swapAt(s, i, j) { var t = s.slice(); t[i] = s[j]; t[j] = s[i]; return t; }
function slide(s, dir) {
  var b = s.indexOf(0), r = Math.floor(b / 3), c = b % 3, src = -1;
  if (dir === 'U' && r < 2) src = b + 3;
  else if (dir === 'D' && r > 0) src = b - 3;
  else if (dir === 'L' && c < 2) src = b + 1;
  else if (dir === 'R' && c > 0) src = b - 1;
  return src < 0 ? null : swapAt(s, b, src);
}
function clickMove(s, idx) {
  var b = s.indexOf(0);
  if (idx === b) return null;
  var dr = Math.abs(Math.floor(b / 3) - Math.floor(idx / 3)), dc = Math.abs(b % 3 - idx % 3);
  return (dr + dc === 1) ? swapAt(s, b, idx) : null;
}
function sameBoard(a, b) { for (var i = 0; i < a.length; i++) { if (a[i] !== b[i]) return false; } return true; }
function placedList(s, goal) { var out = []; for (var i = 0; i < s.length; i++) { if (s[i] !== 0 && s[i] === goal[i]) out.push(s[i]); } return out; }

// Sound: tiny synthesized blips, no audio files
var AC = null;
function tone(freq, dur, type, vol, when) {
  if (!game.soundOn) return;
  try {
    if (!AC) { var Ctor = window.AudioContext || window.webkitAudioContext; if (!Ctor) return; AC = new Ctor(); }
    var o = AC.createOscillator(), g = AC.createGain(), t0 = AC.currentTime + (when || 0);
    o.type = type || 'sine'; o.frequency.value = freq;
    g.gain.setValueAtTime(vol || 0.08, t0);
    g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
    o.connect(g); g.connect(AC.destination); o.start(t0); o.stop(t0 + dur + 0.02);
  } catch (e) { }
}
var sfx = {
  move: function () { tone(520, 0.06, 'sine', 0.06); },
  lock: function () { tone(880, 0.1, 'triangle', 0.08); tone(1320, 0.14, 'triangle', 0.05, 0.05); },
  bad: function () { tone(140, 0.12, 'square', 0.04); },
  ai: function () { tone(330, 0.06, 'triangle', 0.035); },
  win: function () { [523, 659, 784, 1047].forEach(function (f, i) { tone(f, 0.28, 'triangle', 0.09, i * 0.12); }); },
  lose: function () { tone(220, 0.45, 'sawtooth', 0.045); tone(165, 0.5, 'sawtooth', 0.04, 0.2); }
};

// Background: drifting neon motes
var motes = [];
function initBg() {
  bg.width = cab.offsetWidth; bg.height = cab.offsetHeight; motes = [];
  for (var i = 0; i < 36; i++) {
    motes.push({ x: Math.random() * bg.width, y: Math.random() * bg.height, r: 1 + Math.random() * 2.2,
                 v: 0.15 + Math.random() * 0.4, a: 0.25 + Math.random() * 0.5, c: CONF[i % CONF.length] });
  }
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (!reduce) drawBg();
}
function drawBg() {
  var ctx = bg.getContext('2d');
  ctx.clearRect(0, 0, bg.width, bg.height);
  motes.forEach(function (m) {
    m.y -= m.v;
    if (m.y < -4) { m.y = bg.height + 4; m.x = Math.random() * bg.width; }
    ctx.globalAlpha = m.a; ctx.fillStyle = m.c; ctx.beginPath(); ctx.arc(m.x, m.y, m.r, 0, Math.PI * 2); ctx.fill();
  });
  ctx.globalAlpha = 1;
  requestAnimationFrame(drawBg);
}

function stopTimers() { clearTimeout(game.aiTimer); clearInterval(game.clock); game.aiTimer = null; game.clock = null; }

// Each tile is one element that stays in the DOM. Moving it changes its transform, so it slides.
function placeTiles(b) {
  b.state.forEach(function (v, idx) {
    var r = Math.floor(idx / 3), c = idx % 3;
    b.tiles[v].style.transform = 'translate(calc(' + c + ' * (100% + 6px)), calc(' + r + ' * (100% + 6px)))';
  });
}
function pop(el) { el.classList.add('pop'); setTimeout(function () { el.classList.remove('pop'); }, 500); }

function makeBoard(name, kind, human, index) {
  var wrap = document.createElement('div');
  wrap.className = 'panel';
  var head = document.createElement('div'); head.className = 'phead';
  var nameEl = document.createElement('span'); nameEl.className = 'pname'; nameEl.textContent = name;
  var statEl = document.createElement('span'); statEl.className = 'pstat'; statEl.textContent = 'Ready';
  head.appendChild(nameEl); head.appendChild(statEl);
  var bd = document.createElement('div'); bd.className = 'board';
  var inner = document.createElement('div'); inner.className = 'inner';
  bd.appendChild(inner); wrap.appendChild(head); wrap.appendChild(bd);
  var bar = null;
  if (!human) { var pb = document.createElement('div'); pb.className = 'pbar'; bar = document.createElement('div'); pb.appendChild(bar); wrap.appendChild(pb); }
  var b = { name: name, label: name.split(' \\u00b7 ')[0], human: human, index: index, state: DATA.start.slice(), moves: 0,
            done: false, time: 0, tiles: {}, stat: statEl, bar: bar, lastHl: null, el: bd };
  b.updateStat = function () {
    var placed = placedList(b.state, DATA.goal).length + '/' + TOTAL_TILES + ' home';
    b.stat.textContent = b.human ? (b.moves + (b.moves === 1 ? ' move' : ' moves') + ' \\u00b7 ' + placed)
                                 : ('Move ' + b.moves + ' of ' + (DATA.path.length - 1) + ' \\u00b7 ' + placed);
  };
  DATA.start.forEach(function (v) {
    var t = document.createElement('div');
    if (v === 0) { t.className = 'tile blank'; }
    else { t.className = 'tile num k-' + kind; t.textContent = v; t.addEventListener('click', function () { onClick(b, v); }); }
    inner.appendChild(t);
    b.tiles[v] = t;
  });
  stage.appendChild(wrap);
  placeTiles(b);
  b.updateStat();
  return b;
}

function commit(b, next, isAi) {
  var before = placedList(b.state, DATA.goal);
  var moved = next[b.state.indexOf(0)];
  b.state = next;
  placeTiles(b);
  if (b.lastHl) b.lastHl.classList.remove('hl');
  b.lastHl = b.tiles[moved];
  b.lastHl.classList.add('hl');
  var after = placedList(next, DATA.goal);
  after.filter(function (v) { return before.indexOf(v) < 0; }).forEach(function (v) { pop(b.tiles[v]); });
  if (isAi) sfx.ai(); else if (after.length > before.length) sfx.lock(); else sfx.move();
  b.updateStat();
}
function shakeBoard(b) {
  sfx.bad();
  b.el.classList.remove('shake'); void b.el.offsetWidth; b.el.classList.add('shake');
  setTimeout(function () { b.el.classList.remove('shake'); }, 320);
}
function tryMove(b, next) {
  if (game.phase !== 'running' || b.done) return false;
  if (!next) { shakeBoard(b); return false; }
  b.moves++;
  commit(b, next, false);
  if (sameBoard(b.state, DATA.goal)) finish(b);
  return true;
}
function onClick(b, v) {
  if (!b.human) return;
  if (game.phase === 'ready') { statusEl.textContent = 'Press Start to begin.'; return; }
  tryMove(b, clickMove(b.state, b.state.indexOf(v)));
}

function scheduleAi() {
  var ai = game.boards[1], pace = DATA.pace[game.diff], total = DATA.path.length - 1;
  game.aiTimer = setTimeout(function step() {
    if (game.phase !== 'running') return;
    game.aiStep++;
    ai.moves = game.aiStep;
    commit(ai, DATA.path[game.aiStep].slice(), true);
    ai.bar.style.width = Math.round(100 * game.aiStep / total) + '%';
    if (game.aiStep >= total) finish(ai); else game.aiTimer = setTimeout(step, pace);
  }, pace);
}

function stars(moves, optimal) {
  var n = moves <= optimal ? 3 : (moves <= Math.ceil(optimal * 1.5) ? 2 : 1);
  return new Array(n + 1).join('\\u2605') + '<span class="dim">' + new Array(4 - n).join('\\u2605') + '</span>';
}
function confetti() {
  var wrap = fx.parentNode;
  fx.width = wrap.offsetWidth; fx.height = wrap.offsetHeight;
  var ctx = fx.getContext('2d'), parts = [];
  for (var i = 0; i < 140; i++) {
    parts.push({ x: Math.random() * fx.width, y: -Math.random() * 120, vx: (Math.random() - 0.5) * 5, vy: 1 + Math.random() * 3,
                 s: 5 + Math.random() * 6, rot: Math.random() * 6, vr: (Math.random() - 0.5) * 0.3, col: CONF[i % CONF.length] });
  }
  var began = Date.now();
  (function frame() {
    var t = Date.now() - began;
    ctx.clearRect(0, 0, fx.width, fx.height);
    parts.forEach(function (p) {
      p.vy += 0.09; p.x += p.vx; p.y += p.vy; p.rot += p.vr;
      ctx.save(); ctx.translate(p.x, p.y); ctx.rotate(p.rot); ctx.fillStyle = p.col;
      ctx.fillRect(-p.s / 2, -p.s / 4, p.s, p.s / 2); ctx.restore();
    });
    if (t < 3000) requestAnimationFrame(frame); else ctx.clearRect(0, 0, fx.width, fx.height);
  })();
}

function finish(b) {
  if (game.phase !== 'running') return;
  game.phase = 'done'; game.tEnd = Date.now(); b.done = true;
  b.time = (game.tEnd - game.t0) / 1000;
  stopTimers();
  b.el.classList.add('won');
  b.updateStat();
  var optimal = DATA.path.length - 1, title, detail, starHtml = '', celebrate = false;
  if (game.mode === 'solo') {
    title = 'LEVEL CLEAR';
    starHtml = '<div class="stars">' + stars(b.moves, optimal) + '</div>';
    detail = 'Solved in ' + b.moves + ' moves \\u00b7 ' + b.time.toFixed(1) + ' s. The shortest solution is ' + optimal + ' moves.';
    if (!game.best || b.moves < game.best.moves || (b.moves === game.best.moves && b.time < game.best.time)) game.best = { moves: b.moves, time: b.time };
    detail += '<br>Best this session: ' + game.best.moves + ' moves \\u00b7 ' + game.best.time.toFixed(1) + ' s.';
    celebrate = true;
  } else if (game.mode === 'ai') {
    if (b.human) {
      title = 'YOU WIN';
      starHtml = '<div class="stars">' + stars(b.moves, optimal) + '</div>';
      detail = 'You beat the AI! Solved in ' + b.moves + ' moves \\u00b7 ' + b.time.toFixed(1) + ' s. The AI needed ' + optimal + ' moves.';
      celebrate = true;
    } else {
      title = 'AI WINS';
      detail = 'The AI got there first, in ' + optimal + ' moves. You had made ' + game.boards[0].moves + '.';
    }
  } else {
    var other = game.boards[1 - b.index];
    title = b.label.toUpperCase() + ' WINS';
    detail = b.label + ' wins in ' + b.time.toFixed(1) + ' s with ' + b.moves + ' moves. ' + other.label + ' had made ' + other.moves + '.';
    celebrate = true;
  }
  banner.innerHTML = '<div class="clear' + (celebrate ? '' : ' lose') + '">' + title + '</div>' + starHtml + '<div class="detail">' + detail + '</div>';
  banner.classList.add('show');
  if (celebrate) { sfx.win(); confetti(); } else { sfx.lose(); }
  refreshControls(); refreshHelp(); updateStatus();
}

function updateStatus() {
  if (game.phase === 'ready') {
    statusEl.classList.add('blink');
    statusEl.textContent = game.mode === 'friend' ? 'Both players race on the same puzzle. Press Start!'
      : game.mode === 'ai' ? 'Race the AI on the same puzzle. Press Start!' : 'Slide the tiles home as fast as you can. Press Start!';
    return;
  }
  statusEl.classList.remove('blink');
  var end = game.phase === 'running' ? Date.now() : game.tEnd;
  statusEl.textContent = '\\u23f1 ' + ((end - game.t0) / 1000).toFixed(1) + ' s';
}

function refreshControls() {
  document.querySelectorAll('[data-mode]').forEach(function (btn) {
    btn.classList.toggle('on', btn.getAttribute('data-mode') === game.mode); btn.disabled = game.phase === 'running';
  });
  document.querySelectorAll('[data-diff]').forEach(function (btn) {
    btn.classList.toggle('on', btn.getAttribute('data-diff') === game.diff); btn.disabled = game.phase === 'running';
  });
  $('diffGroup').style.display = game.mode === 'ai' ? 'flex' : 'none';
  $('start').disabled = game.phase !== 'ready';
  soundBtn.textContent = game.soundOn ? '\\u266a Sound on' : '\\u266a Sound off';
}

function refreshHelp() {
  var text;
  if (game.mode === 'friend') {
    text = 'Player 1: <kbd>W</kbd> <kbd>A</kbd> <kbd>S</kbd> <kbd>D</kbd> &nbsp; Player 2: <kbd>\\u2191</kbd> <kbd>\\u2190</kbd> <kbd>\\u2193</kbd> <kbd>\\u2192</kbd>. Clicking a tile next to the gap works too.';
  } else {
    text = '<kbd>W</kbd> <kbd>A</kbd> <kbd>S</kbd> <kbd>D</kbd> or <kbd>\\u2191</kbd> <kbd>\\u2190</kbd> <kbd>\\u2193</kbd> <kbd>\\u2192</kbd> slide the tile next to the gap. Clicking works too.';
    if (game.mode === 'ai') text += ' The AI always takes the shortest route. The AI speed sets how fast it moves.';
  }
  helpEl.innerHTML = text;
}

function build() {
  stopTimers();
  game.phase = 'ready'; game.aiStep = 0; game.boards = [];
  stage.innerHTML = '';
  if (game.mode === 'solo') {
    game.boards.push(makeBoard('You', 'normal', true, 0));
  } else if (game.mode === 'ai') {
    game.boards.push(makeBoard('You', 'normal', true, 0));
    game.boards.push(makeBoard('AI \\u00b7 ' + game.diff, 'explored', false, 1));
  } else {
    game.boards.push(makeBoard('Player 1 \\u00b7 WASD', 'normal', true, 0));
    game.boards.push(makeBoard('Player 2 \\u00b7 Arrows', 'current', true, 1));
  }
  banner.classList.remove('show'); banner.innerHTML = '';
  refreshControls(); refreshHelp(); updateStatus();
}

function start() {
  if (game.phase !== 'ready') return;
  soundOnStart();
  game.phase = 'running';
  game.t0 = Date.now();
  game.boards.forEach(function (b) { b.updateStat(); });
  if (game.mode === 'ai') scheduleAi();
  game.clock = setInterval(updateStatus, 100);
  sfx.move();
  refreshControls(); updateStatus();
}
function soundOnStart() { AC = AC || null; }

// Keys: WASD move the first board. In vs Friend mode the arrow keys move the second.
var WASD = { w: 'U', s: 'D', a: 'L', d: 'R' };
var ARROWS = { ArrowUp: 'U', ArrowDown: 'D', ArrowLeft: 'L', ArrowRight: 'R' };
document.addEventListener('keydown', function (e) {
  var key = e.key || '';
  var arrow = ARROWS.hasOwnProperty(key);
  var dir = arrow ? ARROWS[key] : (WASD.hasOwnProperty(key.toLowerCase()) ? WASD[key.toLowerCase()] : null);
  if (!dir) return;
  e.preventDefault();
  var which = (arrow && game.mode === 'friend') ? 1 : 0;
  var b = game.boards[which];
  if (!b || game.phase !== 'running') return;
  tryMove(b, slide(b.state, dir));
});

document.querySelectorAll('[data-mode]').forEach(function (btn) {
  btn.addEventListener('click', function () { if (game.phase === 'running') return; game.mode = btn.getAttribute('data-mode'); build(); });
});
document.querySelectorAll('[data-diff]').forEach(function (btn) {
  btn.addEventListener('click', function () { if (game.phase === 'running') return; game.diff = btn.getAttribute('data-diff'); build(); });
});
$('start').addEventListener('click', start);
$('restart').addEventListener('click', build);
soundBtn.addEventListener('click', function () { game.soundOn = !game.soundOn; refreshControls(); });
build();
initBg();
</script>
</body></html>"""


def skyline_svg(seed=11):
    """A pixel night skyline with lit windows, a grass strip and dirt."""
    rng = random.Random(seed)
    width, height = 160, 30
    palette = ["#2b1c63", "#3a2a7a", "#241652", "#33246e"]
    window_colors = ["#ffd34d", "#ffd34d", "#ff4fc8", "#7ef7ff"]
    parts, x = [], 0
    while x < width:
        w, h = rng.randint(6, 13), rng.randint(10, 22)
        top = height - 8 - h
        parts.append(f'<rect x="{x}" y="{top}" width="{w}" height="{h}" fill="{rng.choice(palette)}"/>')
        parts.append(f'<rect x="{x}" y="{top}" width="{w}" height="1" fill="#4a3a94"/>')
        for wy in range(top + 2, height - 9, 3):
            for wx in range(x + 2, x + w - 2, 3):
                if rng.random() < 0.4:
                    parts.append(f'<rect x="{wx}" y="{wy}" width="1" height="1" fill="{rng.choice(window_colors)}"/>')
        x += w + rng.randint(0, 2)
    parts.append(f'<rect x="0" y="{height - 8}" width="{width}" height="6" fill="#2fb35a"/>')
    parts.append(f'<rect x="0" y="{height - 8}" width="{width}" height="1" fill="#7dff6a"/>')
    parts.append(f'<rect x="0" y="{height - 2}" width="{width}" height="2" fill="#6b3a1f"/>')
    for tx in range(0, width, 4):
        if rng.random() < 0.5:
            parts.append(f'<rect x="{tx}" y="{height - 9}" width="2" height="1" fill="#7dff6a"/>')
    return (f'<svg class="skyline" viewBox="0 0 {width} {height}" shape-rendering="crispEdges" aria-hidden="true">'
            + "".join(parts) + "</svg>")



def step_header(number, title, subtitle):
    return (f'<div class="step-header"><span class="step-number">{number:02d}</span><div>'
            f'<div class="step-title">{title}</div><div class="step-sub">{subtitle}</div></div></div>')



# ---------------------------------------------------------------- page pieces
def topbar_html():
    hearts = "".join(pixel_svg("heart", COLORS["cyan"] if i < 3 else "#2a2a66", "heart", 2) for i in range(3))
    return ('<div class="topbar"><div class="logo"><span class="coin"></span>8<span>&middot;</span>PUZZLE SOLVER</div>'
            f'<div class="hud"><span class="hearts">{hearts}</span>'
            '<span class="hud-score"><span class="hud-label">1UP</span> 000420</span></div>'
            '<span class="ready">READY</span></div>')


def marquee_html():
    return '<div class="marquee">Set a puzzle &middot; pick an algorithm &middot; watch it solve</div>'


def hero_html():
    badges = "".join(f'<span class="badge">{b}</span>' for b in ["BFS", "DFS", "DLS", "UCS", "A*", "Live visualization"])
    corners = '<span class="corner tl"></span><span class="corner tr"></span><span class="corner bl"></span><span class="corner br"></span>'
    return ('<div class="hero"><div class="hero-main"><span class="level-tag">LEVEL 01</span>'
            '<h1>8-Puzzle Solver</h1><p>Solve the sliding-tile puzzle with AI search, watch each algorithm work, '
            'and see which one performs best.</p><div>' + badges + '</div></div>'
            '<div class="hero-floor"></div>' + pixel_svg("invader_a", COLORS["lime"], "invader", 4) + corners + '</div>')


STEP_CARDS = [
    ("1", "Set up", "Type a puzzle and a goal state into the grids, or press Random for a solvable puzzle.", "magenta", "grid"),
    ("2", "Choose", "Play a game, solve the puzzle, watch a live search, or compare algorithms.", "cyan", "play"),
    ("3", "Explore", "Play the steps, read the results, and change the limits if needed.", "lime", "star"),
]


def step_cards_html():
    return [f'<div class="step-card c-{accent}"><span class="step-num">{n}</span>'
            + pixel_svg(icon, COLORS[accent], "step-icon", 2)
            + f'<div class="step-card-title">{title}</div><div class="step-card-text">{text}</div></div>'
            for n, title, text, accent, icon in STEP_CARDS]


def player_html(data, frame_count, render_js, speed):
    """The replay page for solve, live search and race, with its data filled in."""
    return (PLAYER_SHELL.replace("__DATA__", json.dumps(data)).replace("__N__", str(frame_count))
            .replace("__MAX__", str(max(frame_count - 1, 0))).replace("__SPEED__", str(speed))
            .replace("__COLORS__", json.dumps(BOARD_COLORS)).replace("__GLOW__", json.dumps(BOARD_GLOW))
            .replace("__BOARD__", BOARD_JS).replace("__RENDER__", render_js))


def game_html(data):
    """The Play tab's arcade page, with one round's puzzle and the AI's route filled in."""
    return GAME_SHELL.replace("__DATA__", json.dumps(data)).replace("__SKYLINE__", skyline_svg())
