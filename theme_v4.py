"""v4 visual layer: motion, hierarchy, phone layout. Pure CSS, works offline."""

NAVY = "#0B172F"
NAVY_LIGHT = "#12233F"
ORANGE = "#E88B1A"
LIGHT_BLUE = "#7FB3E8"
TEXT = "#E8EDF5"
MUTED = "#A7BAD3"
LINE = "#2A4A73"


def css(hero_b64: str) -> str:
    return f"""
<style>
:root {{
  --navy:{NAVY}; --panel:{NAVY_LIGHT}; --orange:{ORANGE}; --blue:{LIGHT_BLUE};
  --text:{TEXT}; --muted:{MUTED}; --line:{LINE};
  --r-lg:18px; --r-md:14px; --r-sm:10px;
}}

/* ---------- motion ---------- */
@keyframes riseIn {{ from {{opacity:0; transform:translateY(16px);}} to {{opacity:1; transform:none;}} }}
@keyframes fadeIn {{ from {{opacity:0;}} to {{opacity:1;}} }}
@keyframes kenburns {{ from {{transform:scale(1.02) translateX(0);}} to {{transform:scale(1.12) translateX(-1.5%);}} }}
@keyframes sheen {{ 0% {{transform:translateX(-60%);}} 100% {{transform:translateX(160%);}} }}
@keyframes chug {{ 0%,100% {{transform:translateY(0);}} 50% {{transform:translateY(-2px);}} }}
@keyframes glow {{ 0%,100% {{box-shadow:0 0 0 0 rgba(232,139,26,.55);}} 70% {{box-shadow:0 0 0 12px rgba(232,139,26,0);}} }}
@keyframes dash {{ to {{background-position-x:26px;}} }}

.block-container {{ padding-top:1.4rem; padding-bottom:3rem; max-width:1180px; }}
.block-container > div > div {{ animation:riseIn .5s cubic-bezier(.22,.61,.36,1) both; }}
.stPlotlyChart {{ animation:riseIn .55s .08s cubic-bezier(.22,.61,.36,1) both; }}

/* ---------- hero ---------- */
.hero {{ position:relative; overflow:hidden; border-radius:var(--r-lg); min-height:360px;
  padding:52px 46px; border:1px solid var(--line); display:flex; flex-direction:column; justify-content:center;
  background-image:linear-gradient(95deg, rgba(11,23,47,.97) 0%, rgba(11,23,47,.88) 42%, rgba(11,23,47,.35) 72%, rgba(11,23,47,.05) 100%); }}
.hero::before {{ content:""; position:absolute; inset:-6%; z-index:0;
  background-image:url(data:image/jpeg;base64,{hero_b64}); background-size:cover; background-position:right center;
  animation:kenburns 26s ease-in-out infinite alternate; }}
.hero::after {{ content:""; position:absolute; inset:0; z-index:1; pointer-events:none;
  background:linear-gradient(100deg, rgba(11,23,47,.96) 0%, rgba(11,23,47,.82) 45%, rgba(11,23,47,.15) 80%);
  border-radius:var(--r-lg); }}
.hero > * {{ position:relative; z-index:2; }}
.hero .tag {{ color:var(--orange); font-weight:800; letter-spacing:.22rem; font-size:.78rem; text-transform:uppercase; }}
.hero h1 {{ font-size:clamp(2.1rem, 4.4vw, 3.5rem); line-height:1.08; margin:.55rem 0 .8rem 0; letter-spacing:-.02rem; }}
.hero p {{ color:#C6D5E8; font-size:1.12rem; max-width:540px; margin:0; line-height:1.6; }}
.hero .rule {{ width:86px; height:4px; border-radius:4px; background:var(--orange); margin:.2rem 0 1rem 0;
  animation:fadeIn 1s .2s both; }}

/* ---------- stage header ---------- */
.stage-hdr {{ position:relative; overflow:hidden; border-radius:var(--r-md); padding:26px 30px; margin:2px 0 16px 0;
  border:1px solid var(--line);
  background-image:linear-gradient(95deg, rgba(11,23,47,.98) 0%, rgba(11,23,47,.94) 46%, rgba(18,35,63,.72) 74%, rgba(18,35,63,.35) 100%),
  url(data:image/jpeg;base64,{hero_b64});
  background-size:cover; background-position:right 62%; }}
.stage-hdr::after {{ content:""; position:absolute; left:0; top:0; height:100%; width:5px; background:var(--orange); }}
.stage-hdr .no {{ color:var(--orange); font-weight:800; letter-spacing:.24rem; font-size:.74rem; }}
.stage-hdr h2 {{ margin:.15rem 0 .35rem 0; font-size:clamp(1.5rem, 2.6vw, 2rem); letter-spacing:-.01rem; }}
.stage-hdr p {{ color:#C6D5E8; margin:0; }}
.stage-hdr .ar {{ color:var(--muted); }}

/* ---------- surfaces ---------- */
.card, .kpi, .rec, .bignum, .explain-box {{ transition:transform .22s ease, border-color .22s ease, background .22s ease; }}
.card {{ border-radius:var(--r-md); padding:16px 18px; position:relative; }}
.card:hover, .rec:hover {{ transform:translateY(-3px); border-color:rgba(232,139,26,.45); }}
.card h4 {{ font-size:1.02rem; margin:0 0 .35rem 0; letter-spacing:.01rem; }}
.kpi {{ border-radius:var(--r-md); padding:16px 14px; }}
.kpi:hover {{ border-color:rgba(232,139,26,.45); }}
.rec {{ border-radius:var(--r-md); padding:18px 20px; }}
.rec .n {{ font-size:1.5rem; }}
.chip {{ padding:7px 15px; font-size:.92rem; transition:border-color .2s ease, color .2s ease; }}
.chip:hover {{ border-color:var(--orange); }}
.bignum {{ border-radius:var(--r-md); border-left:5px solid var(--orange); padding:22px 26px;
  background:linear-gradient(120deg, rgba(232,139,26,.10) 0%, rgba(18,35,63,.9) 42%); }}
.bignum .n {{ font-size:clamp(2.4rem, 4vw, 3.2rem); }}

/* ---------- route strip with a moving train ---------- */
.route-wrap {{ position:relative; margin:10px 0 2px 0; padding:0 4px; }}
.route {{ position:relative; display:flex; align-items:flex-start; justify-content:space-between; gap:2px; }}
.route .st {{ flex:0 0 auto; text-align:center; font-size:.78rem; color:var(--muted); width:74px; }}
.route .dot {{ width:36px; height:36px; border-radius:50%; background:var(--panel); border:2px solid var(--line);
  display:flex; align-items:center; justify-content:center; margin:0 auto 5px auto; transition:all .3s ease; }}
.route .dot.on {{ background:var(--orange); border-color:var(--orange); animation:glow 2.6s ease-out 1; }}
.route .st.on {{ color:var(--text); font-weight:700; }}
.route .rail {{ flex:1 1 auto; height:3px; margin-top:17px; border-radius:3px;
  background-image:repeating-linear-gradient(90deg,var(--line) 0 10px,transparent 10px 16px);
  animation:dash 1.6s linear infinite; }}
.route .train {{ position:absolute; top:-15px; left:0; transform:translateX(-50%);
  transition:left .55s cubic-bezier(.34,1.2,.4,1); animation:chug 1.6s ease-in-out infinite;
  background:{NAVY}; border:1px solid {LINE}; border-radius:999px; padding:2px 5px; line-height:0; }}

/* ---------- charts & text ---------- */
.js-plotly-plot .plotly .gridlayer path {{ stroke:rgba(42,74,115,.55) !important; }}
.en {{ direction:ltr; text-align:left; }}
.ta-l, .ar.ta-l {{ text-align:left !important; }}
.ta-c, .ar.ta-c {{ text-align:center !important; }}
.ar {{ direction:rtl; }}
.rtl-block .ar, .explain-box .ar, .leave .ar, .quote .ar {{ text-align:right; }}
.sub {{ color:var(--muted); font-size:.9rem; line-height:1.75; margin-top:3px; }}
.small-note {{ color:var(--muted); font-size:.86rem; line-height:1.7; }}
.explain-box .ar {{ line-height:1.85; }}

/* ---------- phone ---------- */
@media (max-width: 760px) {{
  .block-container {{ padding-top:.7rem; padding-left:.75rem; padding-right:.75rem; }}
  .hero {{ min-height:300px; padding:30px 22px; }}
  .hero p {{ font-size:1rem; }}
  .stage-hdr {{ padding:18px 18px; background-position:right 70%; }}
  .route .st {{ width:44px; font-size:.62rem; }}
  .route .dot {{ width:28px; height:28px; }}
  .route .rail {{ margin-top:13px; }}
  .route .train {{ top:-19px; transform:translateX(-50%) scale(.86); }}
  .card, .kpi, .rec {{ padding:14px 15px; }}
  .bignum {{ padding:16px 18px; }}
}}
@media (prefers-reduced-motion: reduce) {{
  *, *::before, *::after {{ animation:none !important; transition:none !important; }}
}}
</style>
"""
