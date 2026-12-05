"""v5 motion layer: staggered entrances, sliding stations, charts that draw in."""

NAVY = "#0B172F"
NAVY_LIGHT = "#12233F"
ORANGE = "#E88B1A"
LIGHT_BLUE = "#7FB3E8"
TEXT = "#E8EDF5"
MUTED = "#A7BAD3"
LINE = "#2A4A73"


def css(direction: str = "fwd") -> str:
    enter = "slideInR" if direction == "fwd" else "slideInL"
    stagger = "\n".join(
        f'[data-testid="stVerticalBlock"] > div:nth-child({i}) {{ animation-delay:{0.035 * (i - 1):.3f}s; }}'
        for i in range(1, 21)
    )
    return f"""
<style>
/* ---------- keyframes ---------- */
@keyframes slideInR {{ from {{opacity:0; transform:translate3d(34px,10px,0);}} to {{opacity:1; transform:none;}} }}
@keyframes slideInL {{ from {{opacity:0; transform:translate3d(-34px,10px,0);}} to {{opacity:1; transform:none;}} }}
@keyframes riseIn {{ from {{opacity:0; transform:translate3d(0,18px,0);}} to {{opacity:1; transform:none;}} }}
@keyframes chartDraw {{ from {{opacity:.15; clip-path:inset(0 100% 0 0);}} to {{opacity:1; clip-path:inset(0 0 0 0);}} }}
@keyframes popIn {{ 0% {{opacity:0; transform:scale(.86);}} 60% {{opacity:1; transform:scale(1.03);}} 100% {{transform:scale(1);}} }}
@keyframes sweep {{ 0% {{transform:translateX(-120%) skewX(-12deg);}} 100% {{transform:translateX(240%) skewX(-12deg);}} }}
@keyframes bgdrift {{ from {{background-position:12% 8%, 88% 92%;}} to {{background-position:26% 18%, 74% 82%;}} }}
@keyframes floaty {{ 0%,100% {{transform:translateY(0);}} 50% {{transform:translateY(-4px);}} }}
@keyframes shine {{ 0% {{background-position:-220% 0;}} 100% {{background-position:220% 0;}} }}

/* ---------- station transition (whole page slides in from the travel direction) ---------- */
.block-container > div > div {{ animation:{enter} .52s cubic-bezier(.22,.61,.36,1) both; }}

/* ---------- staggered element entrances ---------- */
[data-testid="stVerticalBlock"] > div {{ animation:riseIn .55s cubic-bezier(.22,.61,.36,1) both; }}
{stagger}

/* ---------- charts draw themselves in ---------- */
.stPlotlyChart {{ animation:chartDraw .9s cubic-bezier(.2,.7,.3,1) both !important; }}
.stPlotlyChart:hover {{ filter:brightness(1.06); transition:filter .25s ease; }}

/* ---------- living background ---------- */
.stApp {{
  background-color:{NAVY};
  background-image:
    radial-gradient(46% 38% at 18% 12%, rgba(232,139,26,.13) 0%, rgba(11,23,47,0) 62%),
    radial-gradient(44% 36% at 86% 78%, rgba(127,179,232,.12) 0%, rgba(11,23,47,0) 64%);
  background-repeat:no-repeat; background-size:160% 160%, 150% 150%;
  animation:bgdrift 34s ease-in-out infinite alternate;
}}

/* ---------- cards and chips come alive ---------- */
.card, .rec {{ position:relative; overflow:hidden; animation:riseIn .5s cubic-bezier(.22,.61,.36,1) both; }}
.card::after, .rec::after {{
  content:""; position:absolute; top:0; left:0; width:45%; height:100%;
  background:linear-gradient(90deg, rgba(255,255,255,0) 0%, rgba(255,255,255,.055) 50%, rgba(255,255,255,0) 100%);
  transform:translateX(-120%) skewX(-12deg); pointer-events:none;
}}
.card:hover::after, .rec:hover::after {{ animation:sweep .85s ease; }}
.card:hover, .rec:hover {{ transform:translateY(-4px); border-color:rgba(232,139,26,.55); box-shadow:0 10px 26px rgba(0,0,0,.28); }}
.chip {{ animation:popIn .45s cubic-bezier(.22,.61,.36,1) both; }}
.chip:hover {{ transform:translateY(-2px); border-color:{ORANGE}; color:{ORANGE}; }}
.chip:hover b {{ color:{TEXT}; }}

/* ---------- buttons ---------- */
.stButton > button {{ transition:transform .18s ease, border-color .18s ease, color .18s ease, box-shadow .18s ease; }}
.stButton > button:hover {{ transform:translateY(-2px); box-shadow:0 8px 20px rgba(0,0,0,.3); }}
.stButton > button:active {{ transform:translateY(0) scale(.99); }}

/* ---------- hero and quote life ---------- */
.hero h1 {{ animation:riseIn .7s .05s cubic-bezier(.22,.61,.36,1) both; }}
.hero p {{ animation:riseIn .7s .18s cubic-bezier(.22,.61,.36,1) both; }}
.hero .tag {{ animation:riseIn .6s both; }}
.hero .rule {{ animation:fadeIn .8s .35s both; }}
.quote .big {{ animation:riseIn .8s .1s both; }}
.quote .en-line {{ animation:riseIn .8s .3s both; }}

/* ---------- the train and the line ---------- */
.route .train {{ animation:chug 1.6s ease-in-out infinite; }}
.route .dot.on {{ animation:glow 2.6s ease-out infinite; }}
.route .rail {{ animation:dash 1.4s linear infinite; }}
.route .st {{ transition:color .3s ease, transform .3s ease; }}
.route .st:hover {{ transform:translateY(-2px); }}

/* ---------- tables and inputs ---------- */
[data-testid="stDataFrame"] {{ animation:riseIn .6s .1s both; border-radius:12px; overflow:hidden; }}
.stTextArea textarea {{ transition:border-color .2s ease, box-shadow .2s ease; }}
.stTextArea textarea:focus {{ border-color:{ORANGE} !important; box-shadow:0 0 0 3px rgba(232,139,26,.18); }}

@media (max-width: 760px) {{
  .card:hover, .rec:hover {{ transform:none; }}
  .block-container > div > div {{ animation-duration:.42s; }}
}}
@media (prefers-reduced-motion: reduce) {{
  *, *::before, *::after {{ animation:none !important; transition:none !important; }}
}}
</style>
"""
