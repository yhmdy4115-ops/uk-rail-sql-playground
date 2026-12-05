"""v6 visual assets: per-station accents, tool marks, extra card icons.

Everything here is inline SVG, so the zip stays self-contained and works offline.
The tool marks are simplified drawings in each tool's own colours, not the official
logo files.
"""

ACCENTS = {
    "home": "#E88B1A",
    "data": "#7FB3E8",
    "tools": "#9C86F5",
    "problems": "#E8B01A",
    "handled": "#2FBF9F",
    "results": "#E88B1A",
    "close": "#7FB3E8",
}

TINTS = {
    "home": "rgba(232,139,26,.14)",
    "data": "rgba(127,179,232,.14)",
    "tools": "rgba(156,134,245,.15)",
    "problems": "rgba(232,176,26,.14)",
    "handled": "rgba(47,191,159,.14)",
    "results": "rgba(232,139,26,.16)",
    "close": "rgba(127,179,232,.12)",
}

# extra line icons for cards and chips
ICONS2 = {
    "money": '<path d="M3 7h18v10H3z"/><circle cx="12" cy="12" r="3"/><path d="M6 7v10"/><path d="M18 7v10"/>',
    "alert": '<path d="M12 3l9 16H3z"/><path d="M12 9v5"/><path d="M12 17h.01"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    "wrench": '<path d="M14.7 6.3a4 4 0 1 0 5 5L21 21l-3 .5-9-9"/><path d="M6 3l4 4-2.5 2.5L3.5 5.5z"/>',
    "db": '<ellipse cx="12" cy="5" rx="8" ry="3"/><path d="M4 5v14c0 1.7 3.6 3 8 3s8-1.3 8-3V5"/><path d="M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3"/>',
    "chart": '<path d="M4 20V4"/><path d="M4 20h16"/><path d="M8 16v-5"/><path d="M13 16V7"/><path d="M18 16v-8"/>',
    "shield": '<path d="M12 3l8 3v6c0 5-3.4 8.3-8 9-4.6-.7-8-4-8-9V6z"/><path d="M9 12l2 2 4-4"/>',
    "target": '<circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="3"/>',
    "users": '<circle cx="9" cy="8" r="3"/><path d="M3 20c0-3.3 2.7-5 6-5s6 1.7 6 5"/><path d="M16 11a3 3 0 1 0 0-6"/><path d="M17 20c0-2.6-1-4.3-3-5"/>',
    "train": '<rect x="4" y="3" width="16" height="13" rx="3"/><path d="M4 10h16"/><path d="M9 3v3"/><path d="M15 3v3"/><circle cx="8.5" cy="13" r="1"/><circle cx="15.5" cy="13" r="1"/><path d="M7 19l-2 2"/><path d="M17 19l2 2"/>',
    "cloud": '<path d="M6 18a4 4 0 0 1 .6-8A5.5 5.5 0 0 1 17 9.5a3.5 3.5 0 0 1 .4 7z"/>',
    "bolt": '<path d="M13 2L4 14h6l-1 8 9-12h-6z"/>',
    "filter": '<path d="M3 5h18l-7 8v6l-4 2v-8z"/>',
    "layers": '<path d="M12 3l9 5-9 5-9-5z"/><path d="M3 13l9 5 9-5"/><path d="M3 17l9 5 9-5"/>',
    "map": '<path d="M9 4l6 2 6-2v14l-6 2-6-2-6 2V6z"/><path d="M9 4v14"/><path d="M15 6v14"/>',
    "check": '<path d="M4 12l5 5L20 6"/>',
    "spark": '<path d="M12 3l1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8z"/>',
}

KEYWORD_ICONS = [
    ("money", "money"), ("revenue", "money"), ("price", "money"), ("refund", "money"),
    ("storm", "cloud"), ("weather", "cloud"),
    ("signal", "bolt"), ("equipment", "wrench"), ("crew", "users"), ("staff", "users"),
    ("cancel", "alert"), ("outlier", "filter"), ("name", "map"), ("midnight", "clock"),
    ("dimension", "layers"), ("schema", "layers"), ("raw file", "db"), ("why this data", "chart"),
    ("decision", "check"), ("control", "target"), ("cause", "alert"), ("delay", "clock"),
]


def icon_for(title: str) -> str:
    low = title.lower()
    for kw, key in KEYWORD_ICONS:
        if kw in low:
            return key
    return "spark"


def _tile(mark: str, colour: str, size: int = 44) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 48 48">'
        f'<rect x="1" y="1" width="46" height="46" rx="12" fill="{colour}" fill-opacity="0.14" '
        f'stroke="{colour}" stroke-opacity="0.55"/>'
        f'<g transform="translate(8,8)">{mark}</g></svg>'
    )


PY_MARK = (
    '<path d="M14 4c-4 0-6 1.6-6 4.4V12h8v1.6H6.6C4 13.6 3 15.6 3 19.4s1 5.8 3.6 5.8H9v-3.4'
    'c0-2.8 1.9-4.6 4.7-4.6h5.2c2.4 0 4.1-1.7 4.1-4.1V8.4C23 5.6 21 4 17 4z" fill="#4B9BD8"/>'
    '<circle cx="11.4" cy="8.2" r="1.3" fill="#0B172F"/>'
    '<path d="M18 8.8c4 0 6 1.6 6 4.4V17h-8v1.6h9.4c2.6 0 3.6 2 3.6 5.8s-1 5.8-3.6 5.8H23v-3.4'
    'c0-2.8-1.9-4.6-4.7-4.6h-5.2c-2.4 0-4.1-1.7-4.1-4.1v-5.3C9 10.4 11 8.8 15 8.8z" fill="#FFD43B" '
    'transform="translate(4,4) scale(.86)"/>'
    '<circle cx="30.6" cy="30.4" r="1.2" fill="#0B172F"/>'
)

SQL_MARK = (
    '<ellipse cx="16" cy="8" rx="10" ry="4" fill="#E0483F"/>'
    '<path d="M6 8v20c0 2.2 4.5 4 10 4s10-1.8 10-4V8" fill="#E0483F" fill-opacity=".85"/>'
    '<ellipse cx="16" cy="8" rx="10" ry="4" fill="none" stroke="#0B172F" stroke-opacity=".25"/>'
    '<path d="M6 16c0 2.2 4.5 4 10 4s10-1.8 10-4" fill="none" stroke="#0B172F" stroke-opacity=".35" stroke-width="1.6"/>'
)

XL_MARK = (
    '<rect x="3" y="3" width="26" height="26" rx="5" fill="#217346"/>'
    '<path d="M8 9l6 7-6 7" stroke="#fff" stroke-width="3" fill="none" stroke-linecap="round"/>'
    '<path d="M24 9l-6 7 6 7" stroke="#fff" stroke-width="3" fill="none" stroke-linecap="round"/>'
)

PBI_MARK = (
    '<rect x="5" y="16" width="5" height="11" rx="1.5" fill="#F2C811"/>'
    '<rect x="13" y="10" width="5" height="17" rx="1.5" fill="#F2C811" fill-opacity=".85"/>'
    '<rect x="21" y="4" width="5" height="23" rx="1.5" fill="#F2C811" fill-opacity=".7"/>'
)

TBL_MARK = (
    '<path d="M16 4v24M4 16h24" stroke="#4E79A7" stroke-width="3" stroke-linecap="round"/>'
    '<path d="M8 8v16M24 8v16M8 8h16M8 24h16" stroke="#4E79A7" stroke-width="2" stroke-opacity=".55"/>'
    '<circle cx="16" cy="16" r="3" fill="#E8762C"/>'
)


def logo(key: str, size: int = 44) -> str:
    marks = {
        "python": (PY_MARK, "#3776AB"),
        "sql": (SQL_MARK, "#CC2927"),
        "excel": (XL_MARK, "#217346"),
        "powerbi": (PBI_MARK, "#F2C811"),
        "tableau": (TBL_MARK, "#4E79A7"),
    }
    mark, colour = marks[key]
    return _tile(mark, colour, size)


def tool_strip(active: str = "Python", logos=None) -> str:
    items = [
        ("python", "Python", "cleaning"),
        ("sql", "SQL Server", "warehouse"),
        ("excel", "Excel", "quick look"),
        ("powerbi", "Power BI", "Habiba & Ahmed Fattouh"),
        ("tableau", "Tableau", "Hassan & Ahmed"),
    ]
    cells = []
    for key, name, role in items:
        on = " on" if name == active else ""
        if logos and key in logos:
            mime, data = logos[key]
            mark = (f'<img src="data:{mime};base64,{data}" alt="{name}" loading="lazy" '
                    f'decoding="async" '
                    f'style="height:46px;max-width:110px;object-fit:contain;object-position:left center">')
        else:
            mark = logo(key, 56)
        cells.append(
            f'<div class="tool{on}">{mark}<div class="tn">{name}</div>'
            f'<div class="tr">{role}</div></div>'
        )
    return '<div class="tools-row">' + "".join(cells) + "</div>"
