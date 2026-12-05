"""v4 components: animated counters, route strip with a moving train."""

import re

import streamlit.components.v1 as components

from theme_v4 import LINE, MUTED, NAVY_LIGHT, ORANGE, TEXT

_NUM = re.compile(r"^\s*([^0-9]*?)([\d,]+(?:\.\d+)?)(.*)$", re.S)


def _split(text: str):
    m = _NUM.match(text)
    if not m:
        return None
    pre, num, post = m.group(1), m.group(2), m.group(3)
    decimals = len(num.split(".")[1]) if "." in num else 0
    return pre, float(num.replace(",", "")), post, decimals


def counter(text: str, label_en: str, label_ar: str, height: int = 128, size: str = "2.7rem",
            accent: bool = True) -> None:
    """A number that counts up once, then stops. Falls back to static text."""
    parts = None if "→" in text else _split(text)
    body_style = (
        f"font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,'Noto Sans Arabic',sans-serif;"
        f"color:{TEXT};"
    )
    if parts is None:
        components.html(
            f"<div style=\"{body_style}font-size:{size};font-weight:800;color:{ORANGE}\">{text}</div>",
            height=height,
        )
        return
    pre, target, post, decimals = parts
    suffix = post
    js_target = f"{target}"
    html = f"""
<html><head><meta charset="utf-8"><style>
html,body {{ margin:0; padding:0; background:transparent; }}
.wrap {{ {body_style} padding:2px 0; }}
.n {{ font-size:{size}; font-weight:800; line-height:1.05; color:{ORANGE if accent else TEXT};
      font-variant-numeric:tabular-nums; letter-spacing:-.02rem; }}
.n .u {{ font-size:.62em; font-weight:700; margin-left:2px; }}
.l {{ color:{MUTED}; font-size:.9rem; margin-top:6px; }}
.ar {{ direction:rtl; text-align:left; font-size:.86rem; line-height:1.7; margin-top:3px; }}
</style></head><body>
<div class="wrap">
  <div class="n"><span id="v">0</span><span class="u">{suffix}</span></div>
  <div class="l">{label_en}</div>
  <div class="l ar">{label_ar}</div>
</div>
<script>
const target={js_target}, dec={decimals}, pre="{pre}";
const el=document.getElementById("v"), dur=1150, t0=performance.now();
const fmt=v=>v.toLocaleString("en-US",{{minimumFractionDigits:dec,maximumFractionDigits:dec}});
function tick(now){{
  const p=Math.min(1,(now-t0)/dur), e=1-Math.pow(1-p,3);
  el.textContent=pre+fmt(target*e);
  if(p<1) requestAnimationFrame(tick);
}}
requestAnimationFrame(tick);
</script></body></html>"""
    components.html(html, height=height)


def route_strip_html(stops, current_index: int, svg_fn) -> str:
    parts = []
    for i, (key, en, _ar) in enumerate(stops):
        on = " on" if i == current_index else ""
        icon_col = "#0B172F" if i == current_index else ORANGE
        parts.append(
            f'<div class="st{on}"><div class="dot{on}">{svg_fn(key, 17, icon_col)}</div>{en}</div>'
        )
        if i < len(stops) - 1:
            parts.append('<div class="rail"></div>')
    left = (current_index + 0.5) / len(stops) * 100
    train = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" '
        f'stroke="{ORANGE}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        '<rect x="4" y="3" width="16" height="13" rx="3"/><path d="M4 10h16"/>'
        '<path d="M9 3v3"/><path d="M15 3v3"/><circle cx="8.5" cy="13" r="1"/>'
        '<circle cx="15.5" cy="13" r="1"/><path d="M7 19l-2 2"/><path d="M17 19l2 2"/></svg>'
    )
    return (
        '<div class="route-wrap"><div class="route">' + "".join(parts) +
        f'<div class="train" style="left:{left:.2f}%">{train}</div></div></div>'
    )


def style_hint() -> str:
    return f"<style>.route .st{{color:{MUTED};}} .route .st.on{{color:{TEXT};}}</style>"


def scroll_top(key: str) -> None:
    """When the station changes, start the new page at the top."""
    js = (
        "<script>(function(){try{var p=window.parent,k='" + key + "';"
        "if(p.sessionStorage.getItem('rail_station')!==k){p.sessionStorage.setItem('rail_station',k);"
        "var d=p.document;d.querySelectorAll('*').forEach(function(e){if(e.scrollTop>0)e.scrollTop=0;});"
        "p.scrollTo(0,0);}}catch(e){}})();</script>"
    )
    components.html(js, height=0)
