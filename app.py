"""Timeline Tangle - Streamlit edition. Run: streamlit run app.py"""
import math
from datetime import datetime, timezone, timedelta
from urllib.parse import quote

import streamlit as st

import game

st.set_page_config(page_title="Timeline Tangle", page_icon="⚙️", layout="centered")

# ---------- theme: gears + blue/gold styling (CSS injected from Python) ----------
def gear_uri(n, R):
    s, ri, pts = 2 * math.pi / n, R * 0.82, []
    for i in range(n):
        for r, k in ((ri, 0), (R, .15), (R, .45), (ri, .6)):
            a = i * s + k * s
            pts.append("%.1f %.1f" % (R + r * math.cos(a), R + r * math.sin(a)))
    h = R * 0.28
    d = "M" + "L".join(pts) + "Z" + f"M{R-h} {R}a{h} {h} 0 1 0 {2*h} 0a{h} {h} 0 1 0 {-2*h} 0Z"
    svg = (f"<svg xmlns='http://www.w3.org/2000/svg' width='{2*R}' height='{2*R}' viewBox='0 0 {2*R} {2*R}'>"
           "<defs><linearGradient id='m' x1='0' y1='0' x2='1' y2='1'><stop offset='0' stop-color='#f0c24b'/>"
           "<stop offset='.5' stop-color='#c4733a'/><stop offset='1' stop-color='#6e3a17'/></linearGradient></defs>"
           f"<path d='{d}' fill='url(#m)' fill-rule='evenodd'/>"
           f"<circle cx='{R}' cy='{R}' r='{R*.6}' fill='none' stroke='#27e0ff' stroke-opacity='.35' stroke-width='2'/></svg>")
    return "data:image/svg+xml;utf8," + quote(svg)


GEARS = [(14, 150, "top:-60px;left:-40px", 60), (10, 100, "bottom:90px;right:-30px", -45),
         (18, 190, "bottom:-70px;left:-60px", 90), (8, 70, "top:55%;right:8%", -35), (12, 110, "top:12%;right:-50px", 50)]
gear_css = "".join(
    f".tt-gear{i}{{width:{2*R}px;height:{2*R}px;{pos};background-image:url(\"{gear_uri(n, R)}\");"
    f"animation-duration:{abs(dur)}s;animation-direction:{'reverse' if dur < 0 else 'normal'}}}"
    for i, (n, R, pos, dur) in enumerate(GEARS))
gear_divs = "".join(f"<div class='tt-gear tt-gear{i}'></div>" for i in range(len(GEARS)))

CSS = """
@import url('https://fonts.googleapis.com/css2?family=Cinzel+Decorative:wght@700&family=Rajdhani:wght@500;600&display=swap');
.stApp{background:radial-gradient(ellipse at 50% 0,#12307a 0,#0a1a3f 40%,#030818 100%) fixed}
.stApp, .stApp p, .stApp label, .stApp li, .stApp button, .stApp input{font-family:Rajdhani,sans-serif !important;font-weight:600}
header[data-testid="stHeader"]{background:transparent}
.block-container{position:relative;z-index:1;max-width:700px}
.tt-gear{position:fixed;z-index:0;pointer-events:none;opacity:.4;background-size:contain;background-repeat:no-repeat;
 filter:drop-shadow(0 0 8px rgba(240,194,75,.35));animation:tt-spin linear infinite}
@keyframes tt-spin{to{transform:rotate(360deg)}}
@media (prefers-reduced-motion:reduce){.tt-gear{animation:none}}
.tt-title{font:700 clamp(30px,7vw,48px)/1.1 'Cinzel Decorative',serif !important;text-align:center;color:#f0c24b;
 text-shadow:0 0 18px rgba(240,194,75,.45),0 2px 0 #7a4520;margin:0;padding:0}
.tt-sub{text-align:center;color:#27e0ff;text-shadow:0 0 10px #27e0ff;margin:8px 0 14px;font-size:20px}
.tt-axis{display:flex;justify-content:space-between;color:#27e0ff;font-size:15px;margin:0 4px 4px}
[class*="st-key-card"]{background:linear-gradient(180deg,#0d2150,#091744);border:2px solid #c4733a;border-radius:8px;
 padding:10px 14px;box-shadow:0 0 14px rgba(39,224,255,.18)}
[class*="st-key-card_ok"]{border-color:#27e0ff;box-shadow:0 0 16px #27e0ff}
[class*="st-key-card_no"]{border-color:#ff5d7a}
.tt-num{width:34px;height:34px;border-radius:50%;display:grid;place-items:center;color:#1b0f02;font-weight:700;
 background:radial-gradient(circle at 35% 30%,#ffe9a6,#f0c24b 45%,#c4733a)}
.tt-title-ev{font-size:19px;color:#d8ecff}
.tt-res b{color:#f0c24b}.tt-jack{color:#f0c24b;text-shadow:0 0 10px #f0c24b}
.stButton>button{background:#06123a;color:#27e0ff;border:1px solid #4d8dff;border-radius:6px}
.stButton>button:hover:not(:disabled){background:#27e0ff;color:#030818;border-color:#27e0ff}
.stButton>button[kind="primary"]{color:#1b0f02;border:0;border-radius:40px;font-size:20px;padding:6px 34px;
 background:linear-gradient(180deg,#ffe28a,#f0c24b 50%,#c4733a);box-shadow:0 0 22px rgba(240,194,75,.5)}
.stTextInput input{background:#030a24;color:#27e0ff;border:1px solid #4d8dff}
.tt-score{font:700 54px 'Cinzel Decorative',serif;color:#27e0ff;text-shadow:0 0 22px #27e0ff;text-align:center;margin-top:16px}
.tt-next{text-align:center;color:#9fc4ff;margin-top:14px}
"""
st.markdown(f"<style>{CSS}{gear_css}</style><div aria-hidden='true'>{gear_divs}</div>", unsafe_allow_html=True)

# ---------- state ----------
day = game.today_utc()
iso = day.isoformat()
if st.session_state.get("day") != iso:
    ids = game.daily_ids(day)
    st.session_state.update(day=iso, order=game.display_order(day, ids), result=None)
    qp = st.query_params  # a finished day is restored from the URL, so a refresh keeps your result
    try:
        if qp.get("d") == iso:
            order = [int(x) for x in qp["o"].split(",")]
            raw = (qp.get("g", "") + ",,,,").split(",")[:5]
            if sorted(order) == sorted(ids):
                for i, g in zip(order, raw):
                    st.session_state[f"guess_{i}"] = g
                st.session_state.order = order
                st.session_state.result = game.score(day, order, dict(zip(order, raw)))
    except (KeyError, ValueError):
        pass


def move(pos, step):
    o = st.session_state.order
    if 0 <= pos + step < len(o):
        o[pos], o[pos + step] = o[pos + step], o[pos]


def submit():
    order = list(st.session_state.order)
    guesses = {i: st.session_state.get(f"guess_{i}", "") for i in order}
    st.session_state.result = game.score(day, order, guesses)
    clean = [str(g) if (g := game.parse_guess(guesses[i])) is not None else "" for i in order]
    st.query_params.update(d=iso, o=",".join(map(str, order)), g=",".join(clean))


res = st.session_state.result
byid = {r["id"]: r for r in res["results"]} if res else {}

# ---------- page ----------
st.markdown("<h1 class='tt-title'>Timeline Tangle</h1>", unsafe_allow_html=True)
st.markdown(f"<div class='tt-sub'>Puzzle #{game.puzzle_number(day)} · {iso}</div>", unsafe_allow_html=True)
with st.expander("How to play", expanded=not res):
    st.markdown(
        "- Arrange the five events from **oldest (top)** to **newest (bottom)** with the ▲ ▼ buttons.\n"
        "- Correct spot: **+100** each. Perfect order: **+250** bonus.\n"
        "- Optional: guess each year. Exact: **+500 jackpot**. Within 5: +150. Within 10: +75. Further off: −50.\n"
        "- Use negative years for BCE. Everyone gets the same events each day (UTC).")
st.markdown("<div class='tt-axis'><span>◀ Oldest</span><span>Newest ▶</span></div>", unsafe_allow_html=True)

for pos, i in enumerate(st.session_state.order):
    title = game.EVENTS[i][0]
    kind = "card" if not res else ("card_ok" if byid[i]["in_place"] else "card_no")
    with st.container(key=f"{kind}_{i}"):
        a, b, c, d = st.columns([1, 8, 1, 1], vertical_alignment="center")
        a.markdown(f"<div class='tt-num'>{pos + 1}</div>", unsafe_allow_html=True)
        b.markdown(f"<span class='tt-title-ev'>{title}</span>", unsafe_allow_html=True)
        if not res:
            c.button("▲", key=f"up_{i}", on_click=move, args=(pos, -1), disabled=pos == 0)
            d.button("▼", key=f"dn_{i}", on_click=move, args=(pos, 1), disabled=pos == 4)
        if res:
            r = byid[i]
            txt = f"{r['date']} — **{r['points']:+d}**"
            if r["guess"] is not None:
                cls = "tt-jack" if r["guess_label"] == "JACKPOT" else ""
                txt += f" · guessed {r['guess']}: <span class='{cls}'>{r['guess_label']} ({r['guess_points']:+d})</span>"
            st.markdown(f"<div class='tt-res'>{txt}</div>", unsafe_allow_html=True)
        else:
            raw = st.session_state.get(f"guess_{i}", "")
            st.text_input("Year (optional; negative for BCE)", key=f"guess_{i}", placeholder="e.g. 1969")
            if raw.strip() and game.parse_guess(raw) is None:
                st.caption("⚠️ Not a valid year (use whole numbers from -5000 to 3000); it will be ignored.")

if not res:
    st.button("Lock in timeline", type="primary", on_click=submit, use_container_width=True)
else:
    st.markdown(f"<div class='tt-score'>{res['score']} pts</div>", unsafe_allow_html=True)
    st.markdown("<div style='text-align:center'>" + ("Perfect timeline! The gears align." if res["perfect"]
                else f"{res['correct']} of 5 in the right place.") + "</div>", unsafe_allow_html=True)
    st.markdown("**True order**\n\n" + "\n".join(f"1. {t['title']} — {t['date']}" for t in res["timeline"]))
    st.caption("Share your result:")
    st.code(f"Timeline Tangle #{res['number']}\n"
            + "".join("🟦" if r["in_place"] else "🟥" for r in res["results"]) + f" {res['score']} pts", language=None)

left = datetime.combine(day + timedelta(days=1), datetime.min.time(), timezone.utc) - datetime.now(timezone.utc)
h, m = divmod(int(left.total_seconds()) // 60, 60)
st.markdown(f"<div class='tt-next'>Next timeline in {h}h {m:02d}m (00:00 UTC)</div>", unsafe_allow_html=True)
