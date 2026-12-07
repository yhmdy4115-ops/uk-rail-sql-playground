"""
UK National Rail - the project as a guided journey (presentation site).
Local DuckDB + Streamlit. Runs fully offline after `pip install`.

Run:  streamlit run app.py
"""

import base64
import time
from pathlib import Path

import duckdb
import pandas as pd
import plotly.express as px
import streamlit as st

import arfix
import load_data
from presets import PRESETS

# Arabic captions mix in numbers and English tool names; isolate those runs so the
# browser cannot reorder them inside a right-to-left line.
st.markdown = arfix.isolate_markdown(st.markdown)

HERE = Path(__file__).resolve().parent
DB_PATH = HERE / "railway_warehouse.duckdb"

NAVY, NAVY_LIGHT = "#0B172F", "#12233F"
ORANGE, LIGHT_BLUE = "#E88B1A", "#7FB3E8"
GREEN, RED, TEXT, MUTED, LINE = "#1F9D55", "#B23B3B", "#E8EDF5", "#9FB3CC", "#2A4A73"

st.set_page_config(page_title="UK National Rail", page_icon="🚆", layout="wide",
                   initial_sidebar_state="auto")


def b64(path: str) -> str:
    return base64.b64encode((HERE / path).read_bytes()).decode()


HERO, BANNER = b64("assets/hero.jpg"), b64("assets/banner.jpg")

st.markdown(
    f"""
<style>
.stApp {{ background-color:{NAVY}; color:{TEXT}; }}
header[data-testid="stHeader"] {{ background: transparent; }}
section[data-testid="stSidebar"] {{ background-color:{NAVY_LIGHT}; }}
.block-container {{ padding-top: 1.2rem; max-width: 1250px; }}
.stButton > button {{
  background-color:{NAVY_LIGHT}; color:{TEXT}; border:1px solid {LINE};
  border-radius:10px; width:100%;
}}
.stButton > button:hover {{ border-color:{ORANGE}; color:{ORANGE}; }}
.hero {{
  border-radius:16px; border:1px solid {LINE}; min-height:300px; padding:46px 40px;
  background-image: linear-gradient(90deg, rgba(11,23,47,.95) 0%, rgba(11,23,47,.7) 38%, rgba(11,23,47,0) 70%), url(data:image/jpeg;base64,{HERO});
  background-size:cover; background-position:right center;
}}
.hero h1 {{ font-size:2.6rem; margin:0 0 .4rem 0; color:{TEXT}; }}
.hero p {{ color:{MUTED}; font-size:1.1rem; max-width:520px; margin:0; direction:ltr; text-align:left; }}
.hero .tag {{ color:{ORANGE}; font-weight:700; letter-spacing:.15rem; font-size:.85rem; }}
.stage-hdr {{
  border-radius:14px; border:1px solid {LINE}; padding:26px 30px; margin-bottom:14px;
  background-image: linear-gradient(90deg, rgba(11,23,47,.97) 0%, rgba(11,23,47,.9) 42%, rgba(11,23,47,.5) 72%, rgba(11,23,47,.12) 100%), url(data:image/jpeg;base64,{HERO});
  background-size:cover; background-position:right center;
}}
.stage-hdr .no {{ color:{ORANGE}; font-weight:700; letter-spacing:.2rem; font-size:.8rem; }}
.stage-hdr h2 {{ margin:.1rem 0 .2rem 0; font-size:1.9rem; }}
.stage-hdr p {{ color:{MUTED}; margin:0; }}
.card {{ background:{NAVY_LIGHT}; border:1px solid {LINE}; border-radius:12px; padding:14px 18px; }}
.card h4 {{ margin:0 0 .4rem 0; color:{ORANGE}; font-size:1rem; }}
.kpi {{ background:{NAVY_LIGHT}; border:1px solid {LINE}; border-radius:12px; padding:14px 18px; text-align:center; }}
.kpi .n {{ font-size:1.6rem; font-weight:700; color:{ORANGE}; }}
.kpi .l {{ color:{MUTED}; font-size:.9rem; }}
.rtl {{ direction:rtl; text-align:right; }}
.rtl ul {{ padding-right:1.2rem; padding-left:0; }}
.leave {{
  border:2px dashed {ORANGE}; border-radius:14px; padding:16px 22px; direction:rtl; text-align:right;
  background:rgba(232,139,26,.08); margin:10px 0 14px 0;
}}
.leave b {{ color:{ORANGE}; }}
.explain-box {{ background:{NAVY_LIGHT}; border:1px solid {LINE}; border-radius:12px;
  padding:14px 18px; direction:rtl; text-align:right; }}
.explain-box b {{ color:{ORANGE}; }}
.route {{ display:flex; align-items:center; justify-content:space-between; gap:4px; margin:6px 0 4px 0; }}
.route .st {{ text-align:center; font-size:.8rem; color:{MUTED}; flex:0 0 auto; }}
.route .dot {{ width:34px; height:34px; border-radius:50%; background:{NAVY_LIGHT}; border:2px solid {ORANGE};
  display:flex; align-items:center; justify-content:center; margin:0 auto 4px auto; font-size:1rem; }}
.route .dot.on {{ background:{ORANGE}; }}
.route .rail {{ flex:1; height:3px; background:repeating-linear-gradient(90deg,{LINE} 0 10px,transparent 10px 16px); }}
div[role="radiogroup"] label {{ padding:4px 2px; }}
</style>
""",
    unsafe_allow_html=True,
)

PLOT_LAYOUT = dict(template="plotly_dark", paper_bgcolor=NAVY, plot_bgcolor=NAVY, font=dict(color=TEXT))
STATUS_COLORS = {"On Time": LIGHT_BLUE, "Delayed": ORANGE, "Cancelled": RED}

# --------------------------------------------------------------------------
# Charts
# --------------------------------------------------------------------------
def styled_bar(df, x, y, horizontal=False, keep_order=False):
    """Single-colour bars, the biggest bar highlighted (his style)."""
    if not keep_order:
        df = df.sort_values(y, ascending=horizontal)  # horizontal: biggest ends on top
    top = df[y].idxmax()
    colors = [ORANGE if i == top else LIGHT_BLUE for i in df.index]
    fig = px.bar(df, x=y, y=x, orientation="h") if horizontal else px.bar(df, x=x, y=y)
    fig.update_traces(marker_color=colors)
    fig.update_layout(**PLOT_LAYOUT, showlegend=False)
    return fig


def preset_chart(preset, df):
    kind, cols = preset["chart"], list(df.columns)
    y = preset.get("y", cols[-1])
    if kind == "donut":
        fig = px.pie(df, names=cols[0], values=cols[1], hole=0.55, color=cols[0],
                     color_discrete_map=preset.get("colors", STATUS_COLORS))
        fig.update_traces(textinfo="label+percent", textposition="outside")
        fig.update_layout(**PLOT_LAYOUT, showlegend=False)
    elif kind == "barh":
        fig = styled_bar(df, cols[0], y, horizontal=True)
        fig.update_layout(yaxis_title="", xaxis_title=y)
    elif kind == "bar":
        fig = styled_bar(df, cols[0], y, keep_order=preset.get("keep_order", False))
        fig.update_layout(xaxis_title="", yaxis_title=y)
    else:
        fig = px.line(df, x=cols[0], y=y, markers=True)
        fig.update_traces(line_color=ORANGE, marker_color=ORANGE)
        fig.update_layout(**PLOT_LAYOUT, xaxis_title=cols[0], yaxis_title=y)
    fig.update_layout(margin=dict(l=10, r=10, t=20, b=10), height=380)
    return fig


def auto_chart(df):
    if df is None or len(df.columns) != 2 or df.empty:
        return None
    a, b = df.columns
    if pd.api.types.is_numeric_dtype(df[b]) and not pd.api.types.is_numeric_dtype(df[a]):
        return styled_bar(df.head(20), a, b)
    return None



def explain_box(e):
    """Question, pivot, insight, why this chart: English labels, Arabic explanation."""
    st.markdown(
        f"""<div class="explain-box">
        <div class="en"><b>Question</b></div><div class="ar">{e["q"]}</div>
        <div class="en"><b>Pivot</b></div><div class="ar">{e["pivot"]}</div>
        <div class="en"><b>Insight</b></div><div class="ar">{e["insight"]}</div>
        <div class="en"><b>Why this chart</b></div><div class="ar">{e["why"]}</div>
        </div>""",
        unsafe_allow_html=True,
    )


# --------------------------------------------------------------------------
# Pipeline + playground (bilingual labels)
# --------------------------------------------------------------------------
def pipeline_tab():
    st.markdown(
        '<div class="en">The same pipeline that was built in SQL Server, in order: '
        "staging, cleaning, star schema, analytics. The T-SQL as it was written, and every statement "
        "runs on this page, on a throwaway copy of the warehouse.</div>"
        '<div class="ar sub">نفس الـ pipeline اللي اتبنى في SQL Server، بالترتيب. الـ T-SQL زي ما اتكتب، وكل جملة بتشتغل هنا على نسخة مؤقتة.</div>'
        f'<div class="en small-note">The four T-SQL scripts in the team repository: '
        f'<a class="dlink" href="{SQL_DIR_URL}" target="_blank" rel="noopener">SQL_Pipeline &#8599;</a></div>',
        unsafe_allow_html=True,
    )
    files = [
        ("01_schema_staging.sql", "Staging", "Raw CSV into stg_railway_raw, no cleaning."),
        ("02_data_cleaning.sql", "Cleaning", "Cleaning rules, duration, delay, quality checks."),
        ("03_star_schema_dwh.sql", "Star schema", "4 dimensions, 1 fact table, integrity checks."),
        ("04_analytics_queries.sql", "Analytics", "12 analytical queries, each answers a question."),
    ]
    tabs = st.tabs([f[1] for f in files])
    for tab, (fname, _, desc) in zip(tabs, files):
        with tab:
            st.markdown(
                f'<div class="en"><b>{fname}</b> · {desc} · '
                f'<a class="dlink" href="{repo_url("SQL_Pipeline/" + fname)}" target="_blank" '
                f'rel="noopener">open in the repo &#8599;</a></div>',
                unsafe_allow_html=True,
            )
            st.code((HERE / "pipeline" / fname).read_text(encoding="utf-8"), language="sql", line_numbers=True)
    st.markdown('<div class="en"><b>Star schema</b></div>'
                '<div class="ar sub">نجم واحد و4 أبعاد: كل سؤال بقى استعلام واحد.</div>',
                unsafe_allow_html=True)
    st.graphviz_chart(
        """digraph G { rankdir=LR; bgcolor="transparent";
        node [shape=box, style="rounded,filled", fillcolor="#12233F", color="#2A4A73", fontcolor="#E8EDF5"];
        edge [color="#E88B1A"];
        fact_journeys [fillcolor="#E88B1A", fontcolor="#0B172F"];
        dim_date -> fact_journeys [label=" purchase / journey date"];
        dim_station -> fact_journeys [label=" departure / arrival"];
        dim_ticket_payment -> fact_journeys;
        dim_journey_status -> fact_journeys; }""",
        width="stretch",
    )


def playground_tab():
    left, right = st.columns([2, 5])
    with left:
        st.markdown('<div class="en"><b>Ready questions</b></div>'
                    '<div class="ar sub">أسئلة جاهزة، دوسة واحدة.</div>', unsafe_allow_html=True)
        for i, p in enumerate(PRESETS):
            if st.button(p["label"], key=f"preset_{i}"):
                st.session_state["sql_box"] = p["sql"]
                st.session_state["preset"] = i
                st.session_state["run"] = True
        with st.expander("Warehouse tables"):
            for t in [r[0] for r in con.execute("SELECT table_name FROM information_schema.tables WHERE table_schema='main' ORDER BY 1").fetchall()]:
                n = con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
                st.markdown(f"**{t}** ({n:,})")
                st.caption(", ".join(con.execute(f"DESCRIBE {t}").df()["column_name"]))
    with right:
        if "sql_box" not in st.session_state:
            st.session_state["sql_box"] = "SELECT * FROM fact_journeys LIMIT 50;"
        sql = st.text_area("Write your SQL (DuckDB)", height=170, key="sql_box")
        run = st.button("▶ Run", type="primary", key="run_btn") or st.session_state.pop("run", False)
        if run and sql.strip():
            try:
                t0 = time.perf_counter()
                res = con.execute(sql).df()
                st.markdown(
                    f'<div dir="ltr" style="direction:ltr; unicode-bidi:isolate; text-align:right; '
                    f'color:{MUTED}; font-size:.9rem">{len(res):,} rows · {(time.perf_counter()-t0)*1000:.0f} ms</div>',
                    unsafe_allow_html=True)
                idx = st.session_state.get("preset")
                preset = PRESETS[idx] if idx is not None and sql.strip() == PRESETS[idx]["sql"].strip() else None
                if preset:
                    c1, c2 = st.columns([3, 2])
                    c1.plotly_chart(preset_chart(preset, res), width="stretch")
                    c2.dataframe(res, hide_index=True, width="stretch", height=380)
                    explain_box(preset["explain"])
                else:
                    fig = auto_chart(res)
                    if fig is not None:
                        st.plotly_chart(fig, width="stretch")
                    st.dataframe(res, width="stretch", height=380)
            except Exception as exc:
                st.error(f"SQL error: {exc}")


# --------------------------------------------------------------------------
# Styling for the bilingual journey
# --------------------------------------------------------------------------
st.markdown(
    f"""
<style>
.en {{ direction:ltr; text-align:left; }}
.ar {{ direction:rtl; text-align:right; }}
.sub {{ color:{MUTED}; font-size:.9rem; line-height:1.7; margin-top:2px; }}
.ta-l {{ text-align:left; }}
.ta-c {{ text-align:center; }}
.chips {{ display:flex; gap:10px; flex-wrap:wrap; margin:6px 0 2px 0; }}
.chip {{ background:{NAVY_LIGHT}; border:1px solid {LINE}; border-radius:999px; padding:6px 15px; font-size:.95rem; }}
.chip b {{ color:{ORANGE}; }}
.bignum {{ background:{NAVY_LIGHT}; border:1px solid {LINE}; border-left:5px solid {ORANGE};
  border-radius:14px; padding:20px 26px; }}
.bignum .n {{ font-size:3.1rem; font-weight:800; color:{ORANGE}; line-height:1; }}
.bignum .s {{ color:{MUTED}; margin-top:8px; font-size:1rem; }}
.quote {{ border-radius:16px; border:1px solid {LINE}; padding:56px 44px;
  background-image: linear-gradient(270deg, rgba(11,23,47,.95) 0%, rgba(11,23,47,.82) 45%, rgba(11,23,47,.42) 78%, rgba(11,23,47,.2) 100%),
  url(data:image/jpeg;base64,{HERO}); background-size:cover; background-position:left center; }}
.quote .big {{ font-size:2.1rem; font-weight:800; line-height:1.5; color:{TEXT}; }}
.quote .en-line {{ color:{ORANGE}; font-size:1.15rem; font-weight:700; margin-top:14px; }}
.rec {{ background:{NAVY_LIGHT}; border:1px solid {LINE}; border-radius:12px; padding:16px 18px; height:100%; }}
.rec .n {{ font-size:1.4rem; font-weight:800; color:{ORANGE}; }}
.rec .t {{ font-weight:700; margin:.25rem 0; }}
.rec .d {{ color:{MUTED}; font-size:.92rem; line-height:1.7; }}
.small-note {{ color:{MUTED}; font-size:.9rem; }}
.explain-box {{ background:{NAVY_LIGHT}; border:1px solid {LINE}; border-radius:12px; padding:14px 18px; }}
.explain-box b {{ color:{ORANGE}; font-size:.85rem; letter-spacing:.05rem; text-transform:uppercase; }}
.explain-box .ar {{ margin:2px 0 10px 0; font-size:.95rem; line-height:1.8; }}
.stage-hdr .en {{ color:{MUTED}; }}
</style>
""",
    unsafe_allow_html=True,
)


# --------------------------------------------------------------------------
# Icons, stations, helpers
# --------------------------------------------------------------------------
ICONS = {
    "home": '<path d="M3 11l9-8 9 8"/><path d="M5 10v10h14V10"/>',
    "data": '<ellipse cx="12" cy="5" rx="8" ry="3"/><path d="M4 5v14c0 1.7 3.6 3 8 3s8-1.3 8-3V5"/><path d="M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3"/>',
    "tools": '<path d="M14.7 6.3a4 4 0 0 0 5 5L21 21l-3 .5-9-9"/><path d="M6 3l4 4-2.5 2.5L3.5 5.5z"/>',
    "problems": '<path d="M12 3l9 16H3z"/><path d="M12 9v5"/><path d="M12 17h.01"/>',
    "handled": '<path d="M12 3l8 3v6c0 5-3.4 8.3-8 9-4.6-.7-8-4-8-9V6z"/><path d="M9 12l2 2 4-4"/>',
    "results": '<path d="M5 21V4"/><path d="M5 4h13l-2 4 2 4H5"/>',
    "close": '<path d="M6 21V4"/><path d="M6 4h11l-1.5 4L17 12H6"/>',
    "docs": '<path d="M4 5a2 2 0 0 1 2-2h11a2 2 0 0 1 2 2v16H6a2 2 0 0 1-2-2z"/>'
            '<path d="M8 7h7"/><path d="M8 11h7"/><path d="M8 15h4"/>',
}


def svg(key, size=18, color=ORANGE):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
            f'stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{ICONS[key]}</svg>')


STOPS = [
    ("home", "Start", "البداية"),
    ("data", "Data", "الداتا"),
    ("tools", "Tools", "الأدوات"),
    ("problems", "Problems", "المشاكل"),
    ("handled", "Handling", "إزاي اتعاملنا"),
    ("results", "Results", "النتايج"),
    ("close", "Close", "الختام"),
    ("docs", "Docs", "الوثيقة"),
]
KEYS = [s[0] for s in STOPS]
TITLES = {s[0]: s[1] for s in STOPS}


@st.cache_resource
def get_connection() -> duckdb.DuckDBPyConnection:
    if not DB_PATH.exists():
        load_data.build(DB_PATH)
    return duckdb.connect(str(DB_PATH), read_only=True)


con = get_connection()


def go(key: str):
    st.session_state["nav"] = key


def nav_buttons(current: str):
    i = KEYS.index(current)
    c1, c2, c3 = st.columns([1, 2, 1])
    if i > 0:
        c1.button(f"◀ {STOPS[i-1][1]}", key=f"prev_{current}", on_click=go, args=(KEYS[i - 1],))
    if i < len(KEYS) - 1 and KEYS[i + 1] != "docs":
        c3.button(f"{STOPS[i+1][1]} ▶", key=f"next_{current}", on_click=go, args=(KEYS[i + 1],))


def route_strip(current: str):
    parts = []
    chain = [s for s in STOPS if s[0] != "docs"]
    for i, (k, en, _) in enumerate(chain):
        col = NAVY if k == current else ORANGE
        parts.append(f'<div class="st"><div class="dot {"on" if k == current else ""}">{svg(k, 18, col)}</div>{en}</div>')
        if i < len(chain) - 1:
            parts.append('<div class="rail"></div>')
    st.markdown(f'<div class="route">{"".join(parts)}</div>', unsafe_allow_html=True)


def stage_header(no: str, title: str, sub_en: str, sub_ar: str):
    st.markdown(
        f'<div class="stage-hdr"><div class="no">STOP {no}</div><h2>{title}</h2>'
        f'<p class="en">{sub_en}</p><p class="ar sub ta-l">{sub_ar}</p></div>',
        unsafe_allow_html=True,
    )


def card(title_en: str, body_ar: str):
    st.markdown(
        f'<div class="card"><h4 class="en">{title_en}</h4><div class="ar sub ta-l">{body_ar}</div></div>',
        unsafe_allow_html=True,
    )


def kpi(col, num, label_en, label_ar):
    col.markdown(
        f'<div class="kpi"><div class="n">{num}</div><div class="l en">{label_en}</div>'
        f'<div class="ar sub ta-c">{label_ar}</div></div>',
        unsafe_allow_html=True,
    )


def stat_row(items):
    for c, (n, en, ar) in zip(st.columns(len(items)), items):
        kpi(c, n, en, ar)


def chips(items):
    st.markdown('<div class="chips">' + "".join(f'<div class="chip">{i}</div>' for i in items) + "</div>",
                unsafe_allow_html=True)


def big_number(num, line_en, line_ar):
    st.markdown(
        f'<div class="bignum"><div class="n">{num}</div><div class="s en">{line_en}</div>'
        f'<div class="ar sub ta-l">{line_ar}</div></div>',
        unsafe_allow_html=True,
    )


def chart_title(en: str, ar: str):
    st.markdown(f'<div class="en"><b>{en}</b></div><div class="ar sub ta-l">{ar}</div>', unsafe_allow_html=True)


def leave_box(tool: str, file_name: str, who: str, ar: str = "", url: str = ""):
    two = (" and " in who) or ("&" in who)
    v = ("open", "walk", "come", "press") if two else ("opens", "walks", "comes", "presses")
    link = (f'<br><a class="dlink" href="{url}" target="_blank" rel="noopener">Open the file &#8599;</a>'
            if url else "")
    st.markdown(
        f'<div class="leave"><div class="en"><b>Shown outside the site</b><br>{who} {v[0]} '
        f'<b>{file_name}</b> in {tool} and {v[1]} through it, then {v[2]} back here and {v[3]} <b>Next</b>.'
        f'{link}</div></div>',
        unsafe_allow_html=True,
    )


def note(text_en: str, text_ar: str = ""):
    st.markdown(f'<div class="en small-note">{text_en}</div>' +
                (f'<div class="ar small-note ta-l">{text_ar}</div>' if text_ar else ""), unsafe_allow_html=True)


def show_preset(i: int, height: int = 380):
    p = PRESETS[i]
    df = con.execute(p["sql"]).df()
    st.plotly_chart(preset_chart(p, df), width="stretch")
    with st.expander("Detail: question, pivot, why this chart"):
        explain_box(p["explain"])
    return df


# --------------------------------------------------------------------------
# Stop 0 - the storm hook
# --------------------------------------------------------------------------
def page_home():
    st.markdown(
        '<div class="hero"><div class="tag">DEPI ROUND 5 · JUNIOR DATA ANALYST · EL FAYOUM</div>'
        "<h1>UK National Rail Rides</h1><div class=\"rule\"></div>"
        "<p>UK train tickets, January to April 2024.<br>From a raw file to a decision.</p></div>",
        unsafe_allow_html=True,
    )
    st.markdown('<div class="ar sub ta-l">تذاكر القطر البريطاني، من يناير لأبريل 2024. من ملف خام لحد قرار.</div>', unsafe_allow_html=True)
    st.markdown("")
    overview_block()
    chips(["<b>Henk</b> · January", "<b>Isha</b> · January", "<b>Jocelyn</b> · January", "<b>Kathleen</b> · April"])
    st.markdown("")
    big_number("59.6%", "of all incidents were inside the company's control",
               "من 4,172 حادثة، 2,486 كانت في إيد الشركة مش في إيد العاصفة.")
    st.markdown("")
    route_strip("home")
    st.markdown("")
    a, b, c = st.columns(3)
    with a:
        card("Where the money comes from", "الفئة الأولى 9.7% من التذاكر و20.1% من الإيراد. الإجمالي 741,921 جنيه إسترليني.")
    with b:
        card("Where service breaks", "86.8% في المعاد. الإشارات والطواقم والأعطال = 59.6% من الحوادث.")
    with c:
        card("Where the time goes", "96,753 دقيقة تأخير. الطقس أكبر مستهلك، ومش في إيدنا.")
    st.markdown("")
    st.markdown("##### Team")
    st.dataframe(
        pd.DataFrame(
            [
                ("Youssef Hamdy", "SQL · Excel · presentation"),
                ("Bilal Ahmed", "Python"),
                ("Habiba Eazzat / Ahmed Fattouh", "Power BI"),
                ("Hassan Salem / Ahmed Al Omari", "Tableau"),
            ],
            columns=["Member", "Focus"],
        ),
        hide_index=True, width="stretch",
    )
    nav_buttons("home")


# --------------------------------------------------------------------------
# Stop 1 - the data
# --------------------------------------------------------------------------
def page_data():
    stage_header("01", "The data", "One raw file, and more problems than you would guess.",
                 "ملف واحد خام، وفيه مشاكل أكتر ما تتخيل.", "data")
    stat_row([("31,653", "journeys", "رحلة"), ("18 → 27", "columns", "عمود"),
              ("4", "months, Jan to Apr", "يناير - أبريل"), ("121", "days", "يوم")])
    st.markdown("")
    left, right = st.columns([1, 1])
    with left:
        chart_title("Journey status", "حالة الرحلات: 86.8% في المعاد.")
        show_preset(2, height=300)
    with right:
        card("The raw file", "12 محطة قيام، 64 خط، 5 أسباب تأخير. سبب واحد لكل صف.")
        st.markdown("")
        card("Why this data", "كل صف رحلة كاملة: السعر، الحجز، التأخير، الإلغاء، الاسترداد. "
                              "يعني التشغيل والفلوس من نفس الجدول.")
    with st.expander("5 rows of the clean table"):
        st.dataframe(con.execute("SELECT * FROM clean_railway_journeys LIMIT 5").df(),
                     hide_index=True, width="stretch")
    note("A training dataset shaped like ticket data. Not official National Rail figures.",
         "الداتا تدريبية بنفس شكل تذاكر القطار، مش أرقام National Rail الرسمية.")
    st.markdown(
        f'<div class="en small-note">Dataset source: <a class="dlink" href="{DATASET_URL}" '
        'target="_blank" rel="noopener">railway.csv in the team repository</a> · cleaned output: '
        f'<a class="dlink" href="{repo_url("railway_clean.csv")}" target="_blank" rel="noopener">'
        'railway_clean.csv</a> · column list: '
        f'<a class="dlink" href="{repo_url("UK Train Rides/railway_data_dictionary.csv")}" '
        'target="_blank" rel="noopener">railway_data_dictionary.csv</a>.</div>'
        '<div class="ar small-note ta-l">مصدر الداتا: ملف railway.csv في ريبو الفريق، والمخرج بعد '
        'التنضيف railway_clean.csv، وشرح الأعمدة في railway_data_dictionary.csv.</div>',
        unsafe_allow_html=True,
    )
    nav_buttons("data")


# --------------------------------------------------------------------------
# Stop 2 - tools
# --------------------------------------------------------------------------
def page_python():
    st.markdown('<div class="en">The cleaning was written in <b>Python</b>. The point is what it found.</div>'
                '<div class="ar sub">التنضيف كله بـ Python. الأهم هو المشاكل اللي لقيناها في الداتا.</div>',
                unsafe_allow_html=True)
    st.markdown("")
    a, b = st.columns(2)
    with a:
        card("9 spellings, 5 causes", "9 أشكال لنفس السبب اتوحدوا لـ 5 أسباب.")
        st.markdown("")
        card("1,880 cancelled trips", "وصولها فاضي (NULL). سيبناها NULL، مش صفر.")
    with b:
        card("Edinburgh, twice", "154 + 178 صف اندمجوا في محطة واحدة.")
        st.markdown("")
        card("Trains after midnight", "المدة طلعت سالبة، اتصلحت +1440 دقيقة.")
    st.markdown("")
    chips(["961 after-midnight durations fixed", "date split to date + time", "27 final columns"])
    st.markdown(
        f'<div class="en small-note">The cleaning notebook in the team repository: '
        f'<a class="dlink" href="{NBPY_URL}" target="_blank" rel="noopener">clean_data.ipynb &#8599;</a></div>',
        unsafe_allow_html=True,
    )


def page_sql():
    opts = ["Playground (live)", "Pipeline (T-SQL)"]
    if st.session_state.get("sql_view") not in opts:
        st.session_state["sql_view"] = opts[0]
    view = st.radio("sql_view", opts, key="sql_view", horizontal=True, label_visibility="collapsed")
    if view == opts[0]:
        playground_tab()
    else:
        pipeline_tab()


def dash_viewer(app_name, file_name, pages, tabs_at="bottom", lead_en="", lead_ar="", extra=None):
    """A frame shaped like the tool's own window: title bar, page tabs, one page."""
    first = pages[0]
    extra = extra or []
    tabs = ''.join(
        f'<button class="dview-tab{" on" if k == 0 else ""}" type="button" data-i="{k}" '
        f'data-img="assets/dash/{img}" data-name="{name}" '
        f'data-cap="{app_name} \u00b7 {name} \u00b7 {fig}">{name}</button>'
        for k, (img, name, fig) in enumerate(pages))
    caps = {"live": "this site's own live version of the same data",
            "model": "read from the file", "measures": "read from the file"}
    tabs += ''.join(
        f'<button class="dview-tab" type="button" data-kind="{kind}" data-name="{label}" '
        f'data-cap="{app_name} \u00b7 {label} \u00b7 {caps.get(kind, "read from the file")}">{label}</button>'
        for label, kind in extra)
    strip = f'<div class="dview-tabs">{tabs}</div>'
    head = (
        f'<div class="dview-bar"><span class="dview-app">{app_name}</span>'
        f'<span class="dview-file">{file_name}</span>'
        '<span class="dview-tools">'
        '<button class="dview-btn" type="button" data-act="out" title="Zoom out">\u2212</button>'
        '<button class="dview-btn" type="button" data-act="fit" title="Fit the page">Fit</button>'
        '<button class="dview-btn" type="button" data-act="in" title="Zoom in">+</button>'
        '<button class="dview-btn" type="button" data-act="full" title="Fullscreen">\u26f6</button>'
        f'<span class="dview-count"><b>1</b> / {len(pages) + len(extra)}</span></span></div>')
    lead = ''
    if lead_en:
        lead = f'<div class="en"><b>{lead_en}</b></div><div class="ar sub ta-l">{lead_ar}</div>'
    st.markdown(
        lead +
        f'<div class="dview" data-pos="{tabs_at}" tabindex="0" aria-label="{app_name} pages">'
        + head
        + (strip if tabs_at == 'top' else '')
        + f'<div class="dview-stage"><img class="dview-img" src="assets/dash/{first[0]}" '
          f'alt="{app_name} {first[1]}" loading="lazy" decoding="async">'
        + ''.join(f'<div class="dview-panel" data-panel="{kind}" hidden></div>' for _, kind in extra)
        + '</div>'
        + (strip if tabs_at == 'bottom' else '')
        + f'<div class="dview-cap">{app_name} \u00b7 {first[1]} \u00b7 {first[2]}</div></div>',
        unsafe_allow_html=True)


def page_tools():
    stage_header("02", "Tools", "Four tools, and each one did a different job.",
                 "أربع أدوات، وكل واحدة عملت حاجة مختلفة.", "tools")
    opts = ["Python", "SQL Server", "Excel", "Power BI", "Tableau"]
    if st.session_state.get("tools_tab") not in opts:
        st.session_state["tools_tab"] = "Python"
    pick = st.radio("tools_tab", opts, key="tools_tab", horizontal=True, label_visibility="collapsed")
    st.markdown(v6_assets.tool_strip(pick, LOGOS), unsafe_allow_html=True)
    if pick == "Python":
        page_python()
    elif pick == "SQL Server":
        page_sql()
    elif pick == "Excel":
        leave_box("Excel", "the project Excel file", "Youssef",
                  "يوسف يفتح ملف Excel بتاع المشروع ويشرح منه، وبعدين يرجع هنا ويدوس Next.",
                  url=XLSX_URL)
        chips(["9 sheets, 7 pivots", "15 charts", "7 KPIs on top"])
        note("Excel is for the quick look. Same numbers as the site.")
        dash_viewer(
            "Excel", "1-UK_Train_Rides_Excel_Dashboard.xlsx",
            [("excel-dashboard.jpg", "01_Dashboard",
              "Figure 1, page 15 of the project documentation")],
            tabs_at="bottom",
            lead_en="The dashboard, as it is in the file",
            lead_ar="\u0627\u0644\u062f\u0627\u0634\u0628\u0648\u0631\u062f \u0632\u064a \u0645\u0627 \u0647\u0648 \u0641\u064a \u0627\u0644\u0645\u0644\u0641.",
            extra=[("Live", "xllive")])
    elif pick == "Power BI":
        st.markdown(
            '<div class="leave"><div class="en"><b>Shown outside the site</b><br>'
            'Habiba &amp; Ahmed Fattouh open <b>the project Power BI file</b> in Power BI Desktop: '
            'Habiba on the visualizations, Ahmed Fattouh on the model. Then they come back here and '
            'press <b>Next</b>.'
            f'<br><a class="dlink" href="{PBIX_URL}" target="_blank" rel="noopener">Open the file &#8599;</a>'
            '</div></div>',
            unsafe_allow_html=True,
        )
        chips(["5 pages", "15 KPI cards, 4 slicers", "Fact_Rides + Dim_Station, Dim_Date"])
        dash_viewer(
            "Power BI", "2-UK_Train_Rides_PowerBI_Dashboard.pbix",
            [("pbi-overview.jpg", "Overview", "Figure B1, page 33 of the project documentation"),
             ("pbi-revenue-routes.jpg", "Revenue & Routes", "Figure B2, page 33"),
             ("pbi-tickets-customers.jpg", "Tickets & Customers", "Figure B3, page 34"),
             ("pbi-performance-refunds.jpg", "Performance & Refunds", "Figure B4, page 34")],
            tabs_at="bottom",
            lead_en="The report pages, as they are in the file",
            lead_ar="\u0635\u0641\u062d\u0627\u062a \u0627\u0644\u062a\u0642\u0631\u064a\u0631 \u0632\u064a \u0645\u0627 \u0647\u064a \u0641\u064a \u0627\u0644\u0645\u0644\u0641.",
            extra=[("Live", "live"), ("Model", "model"), ("Measures", "measures")])
    else:
        leave_box("Tableau", "the project Tableau file", "Hassan and Ahmed",
                  "حسن وأحمد بيفتحوا ملف Tableau بتاع المشروع ويشرحوا منه، وبعدين يرجعوا هنا ويدوسوا Next.",
                  url=TWBX_URL)
        chips(["Top 10 stations ranked", "Delay causes ranked", "4 dashboards + a story"])
        dash_viewer(
            "Tableau", "3-UK_Train_Rides_Tableau_Dashboard.twbx",
            [("tableau-revenue-overview.jpg", "Revenue Overview", "Figure 3, page 16 of the project documentation"),
             ("tableau-passenger-ticketing.jpg", "Passenger & Ticketing Analysis", "Figure B5, page 35"),
             ("tableau-routes-stations.jpg", "Routes & Stations Analysis", "Figure B6, page 35")],
            tabs_at="top",
            lead_en="The dashboards, as they are in the file",
            lead_ar="\u0627\u0644\u062f\u0627\u0634\u0628\u0648\u0631\u062f\u0627\u062a \u0632\u064a \u0645\u0627 \u0647\u064a \u0641\u064a \u0627\u0644\u0645\u0644\u0641.",
            extra=[("Live", "tblive")])
    st.markdown("")
    nav_buttons("tools")


# --------------------------------------------------------------------------
# Stop 3 - problems
# --------------------------------------------------------------------------
def page_problems():
    stage_header("03", "The problems", "Numbers that hurt, all from the same table.",
                 "أرقام بتوجع، وكلها من نفس الجدول.", "problems")
    stat_row([("4,172", "incidents", "حادثة"), ("2,486", "controllable", "داخل إيدنا"),
              ("96,753", "minutes lost", "دقيقة ضايعة"), ("42.2", "avg delay, min", "متوسط المتأخرة")])
    st.markdown("")
    left, right = st.columns(2)
    with left:
        chart_title("Incidents by cause", "مين بيعمل الحوادث؟ الطقس الأول، بس الداخلي أكتر.")
        show_preset(4, height=360)
    with right:
        chart_title("Delay minutes by cause", "الوقت بيروح فين؟ الطقس 40,642 دقيقة.")
        show_preset(6, height=360)
    st.markdown("")
    a, b = st.columns(2)
    with a:
        chart_title("Inside our control vs outside", "داخل إيدنا مقابل خارج إيدنا.")
        show_preset(5, height=320)
    with b:
        st.markdown("")
        big_number("59.6%", "2,486 of 4,172 incidents were ours to control",
                   "الإشارات والطواقم والأعطال 2,486 حادثة. الطقس أكبر مستهلك للوقت بس أقل من نص الحوادث.")
        st.markdown("")
        note("Traffic is last: 2,814 minutes.", "الازدحام آخر حاجة بـ 2,814 دقيقة.")
    nav_buttons("problems")


# --------------------------------------------------------------------------
# Stop 4 - how we handled it
# --------------------------------------------------------------------------
def page_handled():
    stage_header("04", "How we handled it", "The cleaning decisions, and the shape decisions.",
                 "قرارات التنضيف، وقرارات الشكل.", "handled")
    a, b, c = st.columns(3)
    with a:
        card("One cause per incident", "9 أشكال كتابة اتحولوا لـ 5 أسباب. من غير كده كل تجميعة غلط.")
        st.markdown("")
        card("Cancelled is not delayed", "1,880 إلغاء في عمود لوحده، عشان ميكسرش متوسط التأخير.")
    with b:
        card("Names merged", "Edinburgh: 154 + 178 صف اندمجوا. المحطات بقت 31 بدل 32.")
        st.markdown("")
        card("After midnight", "الوصول قبل القيام = مدة سالبة. +1440 دقيقة وصلّحت الحساب.")
    with c:
        card("No rows dropped", "31,653 صف دخلوا و31,653 طلعوا. القيم اتصلحت، مفيش صف اتشال.")
        st.markdown("")
        card("One fact, four dimensions", "fact_journeys + 4 جداول dimension. كل سؤال بقى استعلام واحد.")
    st.markdown("")
    chart_title("The decisions that changed the numbers", "القرارات اللي غيّرت الأرقام.")
    chips(["One cause per incident", "Delay in minutes, not percentages", "Cancelled kept out of the delay average",
           "Refunds as their own flag (1,118)"])
    st.markdown("")
    nav_buttons("handled")


# --------------------------------------------------------------------------
# Stop 5 - results
# --------------------------------------------------------------------------
def page_results():
    stage_header("05", "Results", "One number, three recommendations.",
                 "رقم واحد، وثلاث توصيات.", "results")
    a, b = st.columns([2, 3])
    with a:
        big_number("59.6%", "of incidents are ours to control", "من الحوادث في إيدنا.")
    with b:
        st.markdown("")
        note("2,486 inside our control against 1,686 outside.",
             "يعني أغلب اللي بيوقف القطر مش عاصفة، هو صيانة وإشارات وطواقم.")
    st.markdown("")
    r1, r2, r3 = st.columns(3)
    with r1:
        st.markdown('<div class="rec"><div class="n">970</div><div class="t en">Preventive signal maintenance</div>'
                    '<div class="d en">23,367 delay minutes. Biggest internal cause, repeats on the same routes.</div>'
                    '<div class="ar sub">صيانة وقائية للإشارات: 23,367 دقيقة تأخير.</div></div>',
                    unsafe_allow_html=True)
    with r2:
        st.markdown('<div class="rec"><div class="n">809</div><div class="t en">Reserve crews</div>'
                    '<div class="d en">18,169 delay minutes. A missing crew stops a whole train.</div>'
                    '<div class="ar sub">طواقم احتياطية: 18,169 دقيقة تأخير.</div></div>',
                    unsafe_allow_html=True)
    with r3:
        st.markdown('<div class="rec"><div class="n">707</div><div class="t en">Scheduled equipment checks</div>'
                    '<div class="d en">11,761 delay minutes. Smallest internal cause, easiest to fix.</div>'
                    '<div class="ar sub">فحص دوري للأعطال: 11,761 دقيقة تأخير.</div></div>',
                    unsafe_allow_html=True)
    st.markdown("")
    x, y = st.columns(2)
    with x:
        card("Where the money sits",
             "الفئة الأولى 9.7% من التذاكر و20.1% من الإيراد. خط Kings Cross - York لوحده 24.7%.")
    with y:
        card("Weather is not ours", "40,642 دقيقة من 96,753. مش بنقدر نمنعه، بس نقدر نستعد له.")
    nav_buttons("results")


# --------------------------------------------------------------------------
# Stop 6 - close
# --------------------------------------------------------------------------
def page_close():
    st.markdown(
        '<div class="quote"><div class="ar big">العاصفة جت من بره، بس أكتر من نص الحكاية كان مكتوب جوه.</div>'
        '<div class="en-line">The storm came from outside. More than half the story was written inside.</div></div>',
        unsafe_allow_html=True,
    )
    st.markdown("")
    a, b = st.columns(2)
    a.button("Open the playground", type="primary",
             on_click=lambda: st.session_state.update({"tools_tab": "SQL Server", "nav": "tools"}))
    b.button("Back to the start", on_click=go, args=("home",))
    st.markdown("")
    st.markdown(
        f'<div class="close-links"><a class="pill link" href="{REPO_URL}" target="_blank" rel="noopener">'
        'GitHub · project repository</a> '
        f'<a class="pill link" href="{DATASET_URL}" target="_blank" rel="noopener">'
        'Dataset · railway.csv</a></div>',
        unsafe_allow_html=True,
    )
    st.markdown("")
    note("A training dataset, not official National Rail figures. No number is tied to a named storm.",
         "ومفيش رقم مربوط بعاصفة بعينها.")
    limits_block()
    with st.expander("Photo credits"):
        credits_file = HERE / "assets" / "PHOTO_CREDITS.txt"
        if credits_file.exists():
            st.markdown(credits_file.read_text(encoding="utf-8"))
    nav_buttons("close")


# --------------------------------------------------------------------------
# v4 layer: motion, polish, phone layout (overrides the helpers above)
# --------------------------------------------------------------------------
import theme_v4
import ui_v4

st.markdown(theme_v4.css(HERO), unsafe_allow_html=True)


def route_strip(current: str):
    chain = [s for s in STOPS if s[0] != "docs"]
    keys = [s[0] for s in chain]
    st.markdown(ui_v4.route_strip_html(chain, keys.index(current) if current in keys else -1, svg),
                unsafe_allow_html=True)


def big_number(num, line_en, line_ar):
    ui_v4.counter(num, line_en, line_ar, height=150, size="2.9rem")


def kpi(col, num, label_en, label_ar):
    col.markdown(
        f'<div class="kpi"><div class="n">{num}</div>'
        f'<div class="kl"><div class="l en">{label_en}</div>'
        f'<div class="ar sub">{label_ar}</div></div></div>',
        unsafe_allow_html=True,
    )


def stage_header(no: str, title: str, sub_en: str, sub_ar: str):
    st.markdown(
        f'<div class="stage-hdr"><div class="no">STOP {no}</div><h2>{title}</h2>'
        f'<p class="en">{sub_en}</p><p class="ar sub ta-l">{sub_ar}</p></div>',
        unsafe_allow_html=True,
    )


def styled_bar(df, x, y, horizontal=False, keep_order=False):
    if not keep_order:
        df = df.sort_values(y, ascending=horizontal)
    top = df[y].idxmax()
    colors = [ORANGE if i == top else LIGHT_BLUE for i in df.index]
    fig = px.bar(df, x=y, y=x, orientation="h") if horizontal else px.bar(df, x=x, y=y)
    fig.update_traces(marker_color=colors, marker_cornerradius=7,
                      hovertemplate="%{x}<br>%{y:,}<extra></extra>" if not horizontal
                      else "%{y}<br>%{x:,}<extra></extra>")
    fig.update_layout(**PLOT_LAYOUT, showlegend=False, bargap=0.42)
    return fig


def preset_chart(preset, df):
    kind, cols = preset["chart"], list(df.columns)
    y = preset.get("y", cols[-1])
    if kind == "donut":
        fig = px.pie(df, names=cols[0], values=cols[1], hole=0.6, color=cols[0],
                     color_discrete_map=preset.get("colors", STATUS_COLORS))
        fig.update_traces(textinfo="label+percent", textposition="outside",
                          marker=dict(line=dict(color=NAVY, width=3)))
        fig.update_layout(**PLOT_LAYOUT, showlegend=False)
    elif kind == "barh":
        fig = styled_bar(df, cols[0], y, horizontal=True)
        fig.update_layout(yaxis_title="", xaxis_title=y)
    elif kind == "bar":
        fig = styled_bar(df, cols[0], y, keep_order=preset.get("keep_order", False))
        fig.update_layout(xaxis_title="", yaxis_title=y)
    else:
        fig = px.line(df, x=cols[0], y=y, markers=True)
        fig.update_traces(line_color=ORANGE, marker_color=ORANGE, line_width=3,
                          marker=dict(size=8, line=dict(color=NAVY, width=2)))
        fig.update_layout(**PLOT_LAYOUT, xaxis_title=cols[0], yaxis_title=y)
    fig.update_layout(
        margin=dict(l=12, r=14, t=26, b=12), height=380,
        hoverlabel=dict(bgcolor=NAVY_LIGHT, bordercolor=LINE, font=dict(color=TEXT, size=12)),
        font=dict(color=TEXT, size=12),
    )
    fig.update_xaxes(showline=False, zeroline=False, ticks="", tickcolor=MUTED)
    fig.update_yaxes(showline=False, zeroline=False, ticks="", tickcolor=MUTED)
    return fig


# --------------------------------------------------------------------------
# Sidebar nav + dispatch
# --------------------------------------------------------------------------
from urllib.parse import quote as _quote

REPO_BLOB = "https://github.com/hassanmhsalem-dot/UK-Train-Rides/blob/main/"


def repo_url(path: str) -> str:
    return REPO_BLOB + _quote(path)


# every project file the site talks about, with the link the reader can open
PROJECT_FILES = [
    ("UK_National_Rail_Project_Documentation.pdf", "Project documentation, the 35 pages above."),
    ("UK_National_Rail_Project_Presentation.pptx", "Backup deck, if the site cannot be opened."),
    ("1-UK_Train_Rides_Excel_Dashboard.xlsx", "Excel dashboard: 9 sheets, 7 pivots, 15 charts."),
    ("2-UK_Train_Rides_PowerBI_Dashboard.pbix", "Power BI file: the model and its 5 pages."),
    ("3-UK_Train_Rides_Tableau_Dashboard.twbx", "Tableau workbook: 4 dashboards and a story."),
    ("clean_data.ipynb", "The cleaning notebook, the one that runs on this site."),
    ("UK Train Rides/railway.csv", "The raw data: 31,653 rows, 18 columns."),
    ("railway_clean.csv", "The cleaned data: 31,653 rows, 27 columns."),
    ("UK Train Rides/railway_data_dictionary.csv", "Column dictionary for the raw file."),
    ("SQL_Pipeline/01_schema_staging.sql", "T-SQL 1: staging table and the CSV import."),
    ("SQL_Pipeline/02_data_cleaning.sql", "T-SQL 2: the cleaning rules and checks."),
    ("SQL_Pipeline/03_star_schema_dwh.sql", "T-SQL 3: 4 dimensions and the fact table."),
    ("SQL_Pipeline/04_analytics_queries.sql", "T-SQL 4: 12 queries, one question each."),
]


def files_block():
    rows = "".join(
        f'<div class="frow"><span class="fname">{n}</span>'
        f'<span class="fdesc">{d}</span>'
        f'<a class="dlink" href="{repo_url(n)}" target="_blank" rel="noopener">open &#8599;</a></div>'
        for n, d in PROJECT_FILES
    )
    return (
        '<div class="files"><div class="en"><b>Every project file</b> \u00b7 in the team repository</div>'
        '<div class="ar sub ta-l">كل ملفات المشروع، وكل واحد بلينكه على GitHub.</div>'
        f'{rows}</div>'
    )


BOOK_HTML = (
    '<div class="book" id="book" data-src="assets/docs/UK_National_Rail_Project_Documentation.pdf">'
    '<div class="bookbar">'
    '<button class="pill" id="bkprev" type="button" title="Previous page \u00b7 \u0627\u0644\u0635\u0641\u062d\u0629 \u0627\u0644\u0644\u064a \u0641\u0627\u062a\u062a">\u25c0 Prev</button>'
    '<span class="bkcount"><span id="bkpage">\u2013</span> / <span id="bkpages">\u2013</span></span>'
    '<button class="pill" id="bknext" type="button" title="Next page \u00b7 \u0627\u0644\u0635\u0641\u062d\u0629 \u0627\u0644\u0644\u064a \u062c\u0627\u064a\u0629">Next \u25b6</button>'
    '<button class="pill on" id="bkfitw" type="button" title="Fit width \u00b7 \u0639\u0631\u0636 \u0628\u0639\u0631\u0636 \u0627\u0644\u0635\u0641\u062d\u0629">Fit width</button>'
    '<button class="pill" id="bkfitp" type="button" title="Fit the whole page">Fit page</button>'
    '<span class="bkstat" id="bkstat">the document loads when you open this page</span>'
    '</div>'
    '<div class="bookframe" id="bookframe"><canvas id="bkcanvas"></canvas></div>'
    '</div>'
)


def page_docs():
    stage_header("", "Documentation",
                 "The project document, page by page.",
                 "الوثيقة، صفحة بصفحة.", "docs")
    st.markdown(
        '<div class="en">One document holds the whole project: the raw data, the cleaning decisions, '
        'the star schema, the tests, and the dashboards. Turn its pages here, nothing to download.</div>'
        '<div class="ar sub ta-l">وثيقة واحدة فيها المشروع كله: الداتا الخام، قرارات التنضيف، '
        'الـ <bdi dir="ltr">star schema</bdi>، الاختبارات، والداشبوردات. اقلب صفحاتها من هنا، '
        'من غير أي تحميل.</div>',
        unsafe_allow_html=True,
    )
    st.markdown("")
    st.markdown(BOOK_HTML, unsafe_allow_html=True)
    st.markdown("")
    st.markdown(
        f'<div class="en small-note">If the site itself cannot be opened, the same project as a deck: '
        f'<a class="dlink" href="{PPTX_URL}" target="_blank" rel="noopener">'
        f'UK_National_Rail_Project_Presentation.pptx &#8599;</a></div>'
        f'<div class="ar small-note ta-l">لو الموقع نفسه مفتحش، نفس المشروع في ملف عرض: '
        f'<a class="dlink" href="{PPTX_URL}" target="_blank" rel="noopener">الباوربوينت</a></div>',
        unsafe_allow_html=True,
    )
    st.markdown("")
    st.markdown(files_block(), unsafe_allow_html=True)
    st.markdown("")
    nav_buttons("docs")


PAGES = {
    "home": page_home, "data": page_data, "tools": page_tools, "problems": page_problems,
    "handled": page_handled, "results": page_results, "close": page_close,
    "docs": page_docs,
}

if "nav" not in st.session_state:
    st.session_state["nav"] = "home"
st.sidebar.markdown("## Stations")
st.sidebar.radio(
    "nav", KEYS, key="nav", label_visibility="collapsed",
    format_func=lambda k: f"{KEYS.index(k)} · {TITLES[k]}",
)
st.sidebar.caption("Each station: show, explain, press Next. Data and SQL run locally, no internet.")

if st.session_state["nav"] != "home":
    route_strip(st.session_state["nav"])

# --------------------------------------------------------------------------
# v6 layer: per-station imagery and accents, tool marks, icon-led cards
# --------------------------------------------------------------------------
import theme_v6
import v6_assets

st.markdown(theme_v6.css(), unsafe_allow_html=True)

_STATION_IMG = {k: b64(f"assets/stations/{k}.jpg") for k in
                ["home", "data", "tools", "problems", "handled", "results", "close"]}
_STATION_IMG["docs"] = _STATION_IMG["close"]


def stage_header(no: str, title: str, sub_en: str, sub_ar: str, key: str = "home"):
    ui_v4.scroll_top(key)
    acc = v6_assets.ACCENTS.get(key, ORANGE)
    img = _STATION_IMG.get(key, _STATION_IMG["home"])
    _eyebrow = '<div class="no">STOP ' + no + '</div>' if no else ''
    st.markdown(
        f'<div class="stage-hdr" style="--acc:{acc};background-image:'
        f'linear-gradient(96deg, rgba(11,23,47,.98) 0%, rgba(11,23,47,.93) 44%, rgba(18,35,63,.55) 72%, rgba(18,35,63,.18) 100%),'
        f'url(data:image/jpeg;base64,{img});">'
        f'{_eyebrow}<h2>{title}</h2>'
        f'<p class="en">{sub_en}</p><p class="ar sub ta-l">{sub_ar}</p></div>',
        unsafe_allow_html=True,
    )


def card(title_en: str, body_ar: str):
    key = v6_assets.icon_for(title_en)
    glyph = (f'<svg xmlns="http://www.w3.org/2000/svg" width="19" height="19" viewBox="0 0 24 24" fill="none" '
             f'stroke="{ORANGE}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">'
             f'{v6_assets.ICONS2.get(key, "")}</svg>')
    st.markdown(
        f'<div class="card"><div class="ci"><div class="ic">{glyph}</div>'
        f'<h4 class="en">{title_en}</h4></div>'
        f'<div class="ar sub ta-l">{body_ar}</div></div>',
        unsafe_allow_html=True,
    )


def _logo_map():
    found = {}
    for key, fname in [("python", "python.svg"), ("sql", "sql.svg"), ("excel", "excel.svg"),
                       ("powerbi", "powerbi.svg"), ("tableau", "tableau_mark.png")]:
        path = HERE / "assets" / "logos" / fname
        if path.exists():
            mime = "image/svg+xml" if fname.endswith(".svg") else "image/png"
            found[key] = (mime, base64.b64encode(path.read_bytes()).decode())
    return found


LOGOS = _logo_map()


def page_tint(key: str):
    st.markdown(
        f'<style>.stApp{{background-image:radial-gradient(52% 42% at 16% 10%, {v6_assets.TINTS.get(key, "rgba(232,139,26,.13)")} 0%, rgba(11,23,47,0) 62%),'
        f'radial-gradient(46% 38% at 88% 82%, rgba(127,179,232,.11) 0%, rgba(11,23,47,0) 66%);}}</style>',
        unsafe_allow_html=True,
    )



# --------------------------------------------------------------------------
# project overview, dataset source and limitations (added after review)
# --------------------------------------------------------------------------
DATASET_URL = ("https://github.com/hassanmhsalem-dot/UK-Train-Rides/blob/main/"
               "UK%20Train%20Rides/railway.csv")
REPO_URL = "https://github.com/hassanmhsalem-dot/UK-Train-Rides"

XLSX_URL = "https://github.com/hassanmhsalem-dot/UK-Train-Rides/blob/main/1-UK_Train_Rides_Excel_Dashboard.xlsx"
PBIX_URL = "https://github.com/hassanmhsalem-dot/UK-Train-Rides/blob/main/2-UK_Train_Rides_PowerBI_Dashboard.pbix"
TWBX_URL = "https://github.com/hassanmhsalem-dot/UK-Train-Rides/blob/main/3-UK_Train_Rides_Tableau_Dashboard.twbx"
NBPY_URL = "https://github.com/hassanmhsalem-dot/UK-Train-Rides/blob/main/clean_data.ipynb"
PPTX_URL = "https://github.com/hassanmhsalem-dot/UK-Train-Rides/blob/main/UK_National_Rail_Project_Presentation.pptx"
SQL_DIR_URL = "https://github.com/hassanmhsalem-dot/UK-Train-Rides/tree/main/SQL_Pipeline"


def overview_block():
    st.markdown(
        '<div class="ovw">'
        '<div class="ovw-text">'
        '<p class="en">Four months of UK rail ticket sales, one row per ticket: '
        '<b>31,653 rows and 18 columns</b> in '
        f'<a class="dlink" href="{DATASET_URL}" target="_blank" rel="noopener">railway.csv</a>, '
        'January to April 2024. The team cleaned it, modelled a '
        'star schema in SQL Server, and rebuilt the same numbers in Excel, Power BI and Tableau. '
        'Training data, not official figures.</p>'
        '<div class="ar ta-l">أربع شهور من تذاكر القطر، كل صف تذكرة: 31,653 صف و18 عمود في ملف '
        f'<a class="dlink" href="{DATASET_URL}" target="_blank" rel="noopener">railway.csv</a>، '
        'من يناير لأبريل 2024. نضّفنا الملف، بنينا star schema في SQL Server، وطلعنا نفس الأرقام في Excel '
        'وPower BI وTableau. داتا تدريبية مش أرقام رسمية.</div>'
        '</div>'
        '<div class="ovw-links">'
        f'<a class="pill link ovw-btn ovw-btn-main" href="{REPO_URL}" target="_blank" rel="noopener">'
        '<svg class="ovw-ic" viewBox="0 0 16 16" width="15" height="15" aria-hidden="true" '
        'fill="currentColor">'
        '<path d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49'
        '-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 '
        '1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59'
        '.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27s1.36.09 2 .27c1.53-1.04 '
        '2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25'
        '.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.01 8.01 0 0 0 16 8c0-4.42-3.58-8-8-8Z"/>'
        '</svg>'
        '<span>GitHub \u00b7 team repository</span></a>'
'</div>'
        '</div>',
        unsafe_allow_html=True,
    )


def limits_block():
    st.markdown(
        '<div class="lims"><h4>Limitations &amp; assumptions</h4><ul>'
        '<li>Training data shaped like ticket data. Not official National Rail figures.'
        '<span class="ar ta-l">داتا تدريبية بشكل تذاكر القطار، مش أرقام National Rail الرسمية.</span></li>'
        '<li>The incident cause is a category in the file, so no storm is named in the data. '
        'The storm names on the start page come from outside the file.'
        '<span class="ar ta-l">سبب الحادثة مسجل كفئة في الملف، فمفيش عاصفة بالاسم في الداتا. '
        'أسماء العواصف في صفحة البداية من برّه الملف.</span></li>'
        '<li>Cancelled journeys carry no arrival time, so they are kept out of the delay average.'
        '<span class="ar ta-l">الرحلات الملغاة ملهاش وقت وصول، فمش داخلة في متوسط التأخير.</span></li>'
        '<li>42.2 minutes is the average over delayed journeys only: 96,753 delay minutes over '
        '2,292 delayed trains.'
        '<span class="ar ta-l">الـ 42.2 دقيقة متوسط على الرحلات المتأخرة بس: 96,753 دقيقة على '
        '2,292 قطر متأخر.</span></li>'
        '<li>A refund request is its own flag on the ticket, not a record of money paid back.'
        '<span class="ar ta-l">طلب الاسترداد علامة على التذكرة، مش سجل بصرف فلوس.</span></li>'
        '<li>One row is one ticket, so passengers per ticket are not in the file.'
        '<span class="ar ta-l">كل صف تذكرة واحدة، فعدد الركاب في التذكرة مش موجود في الملف.</span></li>'
        '<li>Four months only, January to April 2024: nothing here says what the rest of the year did.'
        '<span class="ar ta-l">أربع شهور بس، يناير - أبريل 2024: مفيش كلام عن باقي السنة.</span></li>'
        '</ul></div>',
        unsafe_allow_html=True,
    )


# v5: pick the slide direction from where he came from, then arm the motion layer
import motion_v5

_cur = KEYS.index(st.session_state["nav"])
_prev = st.session_state.get("_prev_idx", _cur)
st.markdown(motion_v5.css("fwd" if _cur >= _prev else "back"), unsafe_allow_html=True)
st.session_state["_prev_idx"] = _cur

page_tint(st.session_state["nav"])
PAGES[st.session_state["nav"]]()
