"""v6 styles: per-station accents, tool tiles, icon-led cards."""

NAVY = "#0B172F"
NAVY_LIGHT = "#12233F"
ORANGE = "#E88B1A"
TEXT = "#E8EDF5"
MUTED = "#A7BAD3"
LINE = "#2A4A73"


def css() -> str:
    return f"""
<style>
/* station accent, set per page with --acc */
.stage-hdr::after {{ background:var(--acc,{ORANGE}); }}
.stage-hdr .no {{ color:var(--acc,{ORANGE}); }}
.stage-hdr {{ border-color:rgba(255,255,255,.06); }}
.stage-hdr h2 {{ text-shadow:0 2px 18px rgba(0,0,0,.55); }}

/* icon-led cards */
.card .ci {{ display:flex; align-items:center; gap:10px; margin:0 0 7px 0; }}
.card .ci svg {{ flex:0 0 auto; }}
.card .ci h4 {{ margin:0; }}
.card .ic {{ width:34px; height:34px; border-radius:10px; display:flex; align-items:center; justify-content:center;
  background:var(--acc-soft,rgba(232,139,26,.14)); border:1px solid var(--acc-line,rgba(232,139,26,.4)); }}

/* tool tiles */
.tools-row {{ display:flex; gap:12px; flex-wrap:wrap; margin:2px 0 16px 0; }}
.tool {{ background:{NAVY_LIGHT}; border:1px solid {LINE}; border-radius:14px; padding:13px 16px 12px 16px;
  min-width:138px; display:flex; flex-direction:column; gap:5px; transition:transform .22s ease, border-color .22s ease, box-shadow .22s ease;
  animation:riseIn .5s cubic-bezier(.22,.61,.36,1) both; }}
.tool:hover {{ transform:translateY(-3px); border-color:rgba(232,139,26,.5); box-shadow:0 10px 24px rgba(0,0,0,.28); }}
.tool.on {{ border-color:{ORANGE}; box-shadow:0 8px 22px rgba(232,139,26,.16); background:linear-gradient(160deg, rgba(232,139,26,.10), {NAVY_LIGHT} 55%); }}
.tool .tn {{ font-weight:700; font-size:.95rem; color:{TEXT}; }}
.tool .tr {{ color:{MUTED}; font-size:.78rem; }}

/* chips a touch richer */
.chip {{ background:linear-gradient(150deg, rgba(232,139,26,.10), {NAVY_LIGHT} 60%); }}
.chip b {{ color:{ORANGE}; }}

/* KPI cards: in-page, no iframes, number and labels side by side on phones */
.kpi .n {{ font-size:2.05rem; font-weight:800; letter-spacing:-.02rem; line-height:1.05; }}
.kpi .kl {{ margin-top:5px; }}
.kpi .l {{ font-size:.86rem; }}
.kpi .ar {{ font-size:.84rem; margin-top:2px; }}
/* KPI panel gets the station accent */
.kpi {{ background:linear-gradient(160deg, rgba(232,139,26,.06), {NAVY_LIGHT} 55%); }}


/* recommendation cards get the station accent edge and a soft glow */
.rec {{ border-left:4px solid var(--acc,{ORANGE}); background:linear-gradient(150deg, rgba(232,139,26,.07), {NAVY_LIGHT} 60%); }}
.rec .n {{ color:{ORANGE}; }}
.card {{ border-top:2px solid rgba(232,139,26,.35); }}
.stage-hdr {{ box-shadow:0 14px 40px rgba(0,0,0,.35); }}
.quote {{ box-shadow:0 18px 50px rgba(0,0,0,.4); }}


/* phone: keep the header clear of the sidebar toggle and readable over photos */
.stage-hdr > * {{ position:relative; z-index:1; }}
@media (max-width: 760px) {{
  .block-container {{ padding-top:0.6rem; }}
  header[data-testid="stHeader"] {{ background:#0B172F; }}
  .stage-hdr::before {{ content:""; position:absolute; inset:0; border-radius:inherit;
    background:linear-gradient(180deg, rgba(11,23,47,.55) 0%, rgba(11,23,47,.72) 100%); }}
  .stage-hdr h2 {{ font-size:1.55rem; }}
  .stage-hdr {{ padding:46px 18px 18px 18px; }}
  .stage-hdr .no {{ margin-left:2.3rem; }}
  .kpi {{ display:flex; align-items:center; gap:14px; text-align:left; padding:12px 14px; }}
  .kpi .n {{ font-size:1.8rem; flex:0 0 auto; }}
  .kpi .kl {{ margin-top:0; }}
  .kpi .ar {{ text-align:left; }}
}}

@media (max-width: 760px) {{
  .tool {{ min-width:104px; padding:10px 12px; }}
  .tool .tn {{ font-size:.86rem; }}
  .tool .tr {{ font-size:.7rem; }}
  .tools-row {{ gap:8px; }}
}}

/* overview block, dataset source, limitations (review round) */
.ovw {{ border:1px solid rgba(127,179,232,.26); border-radius:16px; padding:16px 20px 14px;
  background:linear-gradient(180deg, rgba(18,35,63,.72) 0%, rgba(11,23,47,.5) 100%); margin:2px 0 16px; }}
.ovw h4 {{ margin:0 0 8px; font-size:.82rem; letter-spacing:.14em; color:#E88B1A; text-transform:uppercase; }}
.ovw p {{ margin:0 0 8px; color:#E8EDF5; line-height:1.55; max-width:80ch; }}
.ovw .ar {{ color:#A7BAD3; }}
.ovw .facts {{ display:flex; flex-wrap:wrap; gap:8px; margin:10px 0 10px; }}
.ovw .fact {{ border:1px solid rgba(120,150,190,.35); border-radius:999px; padding:4px 12px;
  font-size:.78rem; color:#C6D5E8; background:rgba(18,35,63,.85); white-space:nowrap; }}
.ovw .fact b {{ color:#E88B1A; font-weight:600; }}
.ovw a, a.dlink {{ color:#7FB3E8; text-decoration:none; border-bottom:1px dashed rgba(127,179,232,.55); }}
.ovw a:hover, a.dlink:hover {{ color:#E88B1A; border-bottom-color:rgba(232,139,26,.6); }}
.lims {{ border:1px solid rgba(120,150,190,.22); border-radius:16px; padding:14px 20px 6px;
  background:rgba(18,35,63,.5); margin:14px 0 10px; }}
.lims h4 {{ margin:0 0 10px; font-size:.82rem; letter-spacing:.14em; color:#7FB3E8; text-transform:uppercase; }}
.lims ul {{ margin:0; padding-left:18px; }}
.lims li {{ margin:0 0 9px; color:#E8EDF5; line-height:1.5; max-width:80ch; }}
.lims li .ar {{ display:block; color:#A7BAD3; margin-top:2px; }}
.close-links {{ display:flex; flex-wrap:wrap; gap:10px; }}
a.pill.link {{ text-decoration:none; display:inline-flex; align-items:center; gap:6px; }}
.ovw-links {{ margin-top:10px; display:flex; flex-wrap:wrap; gap:10px; }}
.ovw-links a.pill {{ border-bottom:0; }}

/* overview block, calmer pass */
.ovw {{ border:0; border-left:2px solid rgba(232,139,26,.38); border-radius:0; background:none;
  padding:6px 0 4px 22px; margin:8px 0 24px; }}
.ovw p {{ margin:0 0 10px; color:#E8EDF5; line-height:1.75; font-size:1.02rem; max-width:74ch; }}
.ovw .ar {{ color:#A7BAD3; line-height:1.7; max-width:74ch; margin:0 0 14px; }}
.ovw .facts, .ovw .fact {{ display:none; }}
.ovw-links {{ display:flex; flex-wrap:wrap; gap:24px; margin-top:2px; }}
.ovw-links a, .ovw a {{ color:#7FB3E8; font-size:.82rem; text-decoration:none; border-bottom:0; letter-spacing:.01em; }}
.ovw-links a:hover {{ color:#E88B1A; }}

/* overview block: links sit in the empty space on the right */
.ovw {{ display:flex; align-items:center; justify-content:space-between; gap:34px; }}
.ovw-text {{ flex:1 1 auto; min-width:0; }}
.ovw .ar {{ margin:0; }}
.ovw-links {{ flex:0 0 auto; display:flex; flex-direction:column; align-items:flex-end; gap:10px; margin:0; text-align:right; }}
.ovw-links a {{ white-space:nowrap; }}
@media (max-width: 760px) {{
  .ovw {{ display:block; }}
  .ovw-links {{ flex-direction:row; align-items:center; gap:24px; margin-top:12px; text-align:left; }}
/* the two links are small secondary buttons, not stray text */
.ovw-links {{ gap:8px; }}
.ovw-btn.pill.link {{ color:#C6D5E8; background:rgba(18,35,63,.7);
  border:1px solid rgba(120,150,190,.28); border-radius:999px; padding:7px 13px;
  font-size:.8rem; letter-spacing:.01em; gap:8px; line-height:1; text-decoration:none; }}
.ovw-btn.pill.link .ovw-ic {{ color:#7FB3E8; flex:0 0 auto; }}
.ovw-btn.pill.link:hover {{ color:#fff; border-color:rgba(232,139,26,.75);
  background:rgba(232,139,26,.14); box-shadow:0 0 0 3px rgba(232,139,26,.08); }}
.ovw-btn.pill.link:hover .ovw-ic {{ color:#E88B1A; }}
.ovw-btn.pill.link:focus-visible {{ outline:2px solid #E88B1A; outline-offset:2px; }}
/* Arabic lines read right to left, so numbers and English words keep their place */
.ar {{ direction: rtl; unicode-bidi: isolate; }}
/* the repository is the link that matters: bigger, and first in the empty space */
.ovw {{ align-items:flex-start; }}
.ovw-links {{ justify-content:flex-start; padding-top:2px; }}
.ovw-btn.pill.link.ovw-btn-main {{ font-size:.94rem; padding:9px 16px; gap:9px; }}
.ovw-btn.pill.link.ovw-btn-main .ovw-ic {{ width:17px; height:17px; }}
.ovw-btn.pill.link.ovw-btn-sub {{ font-size:.76rem; padding:5px 11px; gap:6px; }}
.ovw-btn.pill.link.ovw-btn-sub .ovw-ic {{ width:13px; height:13px; }}
@media (max-width: 760px) {{
  .ovw {{ display:block; }}
  .ovw-links {{ flex-direction:column; align-items:flex-start; gap:8px; margin-top:14px; }}
}}
/* one link colour across the site: the accent orange says "this is a link" */
a:not(.pill):not(.navbtn):not(.tabbtn) {{ color:#E88B1A; text-decoration:none;
  border-bottom:1px solid rgba(232,139,26,.5);
  transition:color .15s ease, border-bottom-color .15s ease; }}
a:not(.pill):not(.navbtn):not(.tabbtn):hover {{ color:#FFB454; border-bottom-color:#FFB454; }}
a.dlink, .dlink {{ color:#E88B1A; border-bottom:1px solid rgba(232,139,26,.5); }}
a.dlink:hover, .dlink:hover {{ color:#FFB454; border-bottom-color:#FFB454; }}
.ovw a:not(.pill) {{ font-size:inherit; letter-spacing:inherit; }}

/* pills carry the same link language */
.pill.link {{ color:#E88B1A; border-color:rgba(232,139,26,.42); }}
.pill.link:hover {{ color:#fff; border-color:#E88B1A; background:rgba(232,139,26,.16);
  box-shadow:0 0 0 3px rgba(232,139,26,.08); }}
.pill.link .ovw-ic, .ovw-btn.pill.link .ovw-ic {{ color:#E88B1A; }}
.pill.link:hover .ovw-ic {{ color:#FFB454; }}

/* the repository button is the one main link in the overview block */
.ovw-btn.pill.link {{ color:#E88B1A; }}
.ovw-btn.pill.link.ovw-btn-main {{ font-size:1.06rem; padding:11px 20px; gap:10px; }}
.ovw-btn.pill.link.ovw-btn-main .ovw-ic {{ width:19px; height:19px; }}
.ovw-btn.pill.link:hover {{ color:#fff; }}

}}
</style>
"""
