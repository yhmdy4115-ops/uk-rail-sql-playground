"""Bidi isolation for the Arabic lines on the site.

Arabic captions here mix Arabic with numbers and English tool names ("59.6%",
"Power BI", "2,486 من 4,172"). In a right-to-left line the browser reorders those
runs: a number jumps to the wrong end, a percent sign lands before its digits, and
two numbers swap places. Wrapping each Latin/number run in <bdi dir="ltr"> pins it
where it was written, whatever the paragraph direction.

The transform only touches text nodes: script, style, pre and code bodies, JSON
payloads and tag attributes are left exactly as they are. Code blocks in particular
must not be split, because an isolating tag dropped inside an HTML entity such as
&#x27; or -&gt; makes the browser print the entity literally.
"""
import re

ARABIC = re.compile(r'[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF\uFB50-\uFDFF\uFE70-\uFEFF]')
# a run of Latin letters and/or digits, allowing the inner punctuation that belongs
# to it: 59.6%  2,486  96,753  Power BI  star schema  154 + 178
RUN = re.compile(r'[A-Za-z0-9][A-Za-z0-9 .,:%+_\-/]*[A-Za-z0-9%]|[A-Za-z0-9]')
SKIP = re.compile(r'<(script|style|pre|code)\b[^>]*>.*?</\1\s*>', re.S | re.I)
TAG = re.compile(r'<[^>]*>')
OPEN = '<bdi dir="ltr">'


def _wrap_runs(text: str) -> str:
    if not ARABIC.search(text):
        return text
    return RUN.sub(lambda m: OPEN + m.group(0) + '</bdi>', text)


def _text_nodes(html: str) -> str:
    out, pos = [], 0
    for m in TAG.finditer(html):
        out.append(_wrap_runs(html[pos:m.start()]))
        out.append(m.group(0))
        pos = m.end()
    out.append(_wrap_runs(html[pos:]))
    return ''.join(out)


def isolate_html(html: str) -> str:
    """Return the same HTML with every Latin/number run in Arabic text isolated."""
    if not isinstance(html, str) or not ARABIC.search(html):
        return html
    # idempotent: a second pass must not nest the tags this function adds
    if OPEN in html:
        html = html.replace(OPEN, '').replace('</bdi>', '')
    out, pos = [], 0
    for m in SKIP.finditer(html):
        out.append(_text_nodes(html[pos:m.start()]))
        out.append(m.group(0))
        pos = m.end()
    out.append(_text_nodes(html[pos:]))
    return ''.join(out)


def isolate_markdown(markdown_call):
    """Wrap st.markdown so every block it renders is isolated first."""
    def wrapper(body, *a, **kw):
        return markdown_call(isolate_html(body) if isinstance(body, str) else body, *a, **kw)
    return wrapper
