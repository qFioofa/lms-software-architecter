"""Minimal Markdown -> print-ready HTML (A4/landscape, page numbers via CSS @page margin boxes).

Used by docs/_src/build_pdfs.py to rebuild the КТ-1 PDF artifacts with a real text layer
(Chromium --headless --print-to-pdf).  No third-party deps.
"""
import html
import re

CSS_BASE = r"""
@page {
  size: __PAGESIZE__;
  margin: 16mm 14mm 15mm 14mm;
  @top-left { content: "__HDR_LEFT__"; font-size: 7.5pt; color: #8a8a8a; }
  @top-right { content: "__HDR_RIGHT__"; font-size: 7.5pt; color: #8a8a8a; }
  @bottom-center { content: "стр. " counter(page) " из " counter(pages); font-size: 7.5pt; color: #8a8a8a; }
}
* { box-sizing: border-box; }
html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body {
  font-family: "DejaVu Sans", "Liberation Sans", Arial, sans-serif;
  font-size: 9.1pt; line-height: 1.36; color: #1d1d1f; margin: 0;
}
h1.section { font-size: 14.6pt; margin: 12pt 0 7pt 0; padding: 0 0 5pt 0;
  border-bottom: 2px solid #FFBE89; break-before: auto; break-after: avoid; }
h1.section.first { margin-top: 0; }
h2 { font-size: 11.4pt; margin: 13pt 0 5pt 0; color: #111; break-after: avoid; }
h3 { font-size: 10pt; margin: 10pt 0 4pt 0; color: #222; break-after: avoid; }
h4 { font-size: 9.3pt; margin: 8pt 0 3pt 0; color: #333; break-after: avoid; }
p { margin: 0 0 5pt 0; text-align: justify; orphans: 2; widows: 2; }
em { color: #555; }
code { font-family: "DejaVu Sans Mono", monospace; font-size: 8.1pt;
  background: #f4f2f0; padding: 0 1.5pt; border-radius: 2pt; }
hr { border: 0; border-top: 1px solid #e2e2e2; margin: 9pt 0; }
ul, ol { margin: 0 0 5pt 0; padding-left: 14pt; orphans: 2; widows: 2; }
li { margin: 0 0 2.6pt 0; text-align: justify; }
blockquote { margin: 5pt 0; padding: 4pt 8pt; border-left: 3px solid #d9c3ae;
  background: #fbf8f5; font-size: 8.6pt; }

table { width: 100%; border-collapse: collapse; margin: 4pt 0 9pt 0;
  font-size: 7.35pt; line-height: 1.28; table-layout: auto; }
thead { display: table-header-group; }
th { background: #2f2a26; color: #fff; text-align: left; font-weight: 600;
  padding: 2.6pt 3pt; border: 0.4pt solid #2f2a26; vertical-align: bottom;
  overflow-wrap: anywhere; }
td { padding: 2.4pt 3pt; border: 0.4pt solid #cfcfcf; vertical-align: top;
  overflow-wrap: anywhere; hyphens: auto; }
tbody tr:nth-child(even) td { background: #f7f6f5; }
tr { break-inside: avoid; }

.titlepage { padding-top: 22mm; text-align: left; break-after: page; }
.titlepage .eyebrow { font-size: 10pt; letter-spacing: 0.12em; text-transform: uppercase;
  color: #b07a4a; margin-bottom: 6mm; }
.titlepage h1 { font-size: 26pt; line-height: 1.16; margin: 0 0 6mm 0; color: #14110f; }
.titlepage .sub { font-size: 11.6pt; color: #3d3832; margin-bottom: 9mm; line-height: 1.4; }
.titlepage .meta { font-size: 8.8pt; color: #4a4a4a; border-top: 1px solid #e0dcd6;
  padding-top: 4mm; }
.titlepage .meta div { margin-bottom: 2.2mm; }
.titlepage .meta b { color: #1d1d1f; }
.kpis { display: flex; gap: 4mm; margin: 4mm 0 8mm 0; }
.kpi { flex: 1; border: 1px solid #e0d6cc; border-left: 3px solid #FFBE89;
  padding: 3mm 3.5mm; background: #fcfaf8; }
.kpi .v { font-size: 15pt; font-weight: 700; color: #14110f; }
.kpi .l { font-size: 7.6pt; color: #5a544d; margin-top: 1mm; line-height: 1.3; }
.note { font-size: 8pt; color: #5c5550; background: #faf7f4; border: 1px solid #eee5dc;
  padding: 2.5mm 3mm; margin: 0 0 6pt 0; }
"""


def css_base(pagesize: str = "A4", hdr_left: str = "", hdr_right: str = "") -> str:
    return (
        CSS_BASE.replace("__PAGESIZE__", pagesize)
        .replace("__HDR_LEFT__", hdr_left)
        .replace("__HDR_RIGHT__", hdr_right)
    )

CANVAS_CSS = r"""
@page {
  size: 297mm 210mm;
  margin: 7mm 7mm 8mm 7mm;
  @bottom-left { content: "КТ-1 · Канва Остервальдера · LMS университета · все суммы — 04_Бюджет / 08_Допущения";
    font-size: 6pt; color: #8a8a8a; }
  @bottom-right { content: "стр. " counter(page) " из " counter(pages); font-size: 6pt; color: #8a8a8a; }
}
* { box-sizing: border-box; }
html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { font-family: "DejaVu Sans", "Liberation Sans", Arial, sans-serif;
  font-size: 6.1pt; line-height: 1.27; color: #1d1d1f; margin: 0; }
.head { display: flex; align-items: baseline; gap: 4mm; border-bottom: 1.4pt solid #FFBE89;
  padding-bottom: 1.4mm; margin-bottom: 2.2mm; }
.head .t { font-size: 13pt; font-weight: 700; color: #14110f; white-space: nowrap; }
.head .s { font-size: 8pt; color: #7a5b3e; font-weight: 600; white-space: nowrap; }
.head .r { font-size: 6.2pt; color: #6b645d; margin-left: auto; text-align: right; }
.grid { display: grid; grid-template-columns: 1fr 1fr 1.03fr 1.12fr 1fr; grid-template-rows: 1fr 1fr;
  gap: 1.4mm; height: 176mm; }
.b { border: 0.5pt solid #cdc6be; border-top: 1.6pt solid #FFBE89; padding: 1.5mm 1.8mm;
  background: #fdfcfb; overflow: hidden; }
.b > h3 { font-size: 6.9pt; margin: 0 0 1mm 0; color: #14110f; line-height: 1.2;
  letter-spacing: 0.01em; }
.b > ul { margin: 0; padding-left: 3mm; }
.b > li, .b ul > li { margin: 0 0 0.7mm 0; }
.b .num { display: inline-block; font-size: 5.6pt; color: #b07a4a; font-weight: 700;
  border: 0.4pt solid #e3d3c2; border-radius: 1.2pt; padding: 0 0.8mm; margin-right: 0.8mm; }
#b1 { grid-column: 1; grid-row: 1 / span 2; }
#b2 { grid-column: 2; grid-row: 1; }
#b3 { grid-column: 2; grid-row: 2; }
#b4 { grid-column: 3; grid-row: 1 / span 2; border-top-color: #d98c4a; background: #fef9f4; }
#b5 { grid-column: 4; grid-row: 1; }
#b6 { grid-column: 4; grid-row: 2; }
#b7 { grid-column: 5; grid-row: 1 / span 2; }
#b8 { grid-column: 1 / span 2; grid-row: 3; }
#b9 { grid-column: 3 / span 3; grid-row: 3; }
.grid { grid-template-rows: 1fr 1fr 0.86fr; }
.money { font-weight: 700; color: #8a4b12; white-space: nowrap; }
.sum { margin-top: 0.8mm; font-size: 5.9pt; color: #4a3a2a; border-top: 0.4pt dashed #d8c7b4;
  padding-top: 0.8mm; }
"""


def _inline(s: str) -> str:
    s = html.escape(s, quote=False)
    parts = re.split(r"`([^`]+)`", s)
    out = []
    for i, p in enumerate(parts):
        if i % 2:
            out.append("<code>" + p + "</code>")
        else:
            p = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", p)
            p = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", p)
            out.append(p)
    return "".join(out).replace("  ", " ")


def _split_row(line: str):
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|"):
        line = line[:-1]
    return [c.strip() for c in line.split("|")]


def _is_sep(line: str) -> bool:
    if "-" not in line:
        return False
    cells = _split_row(line)
    return bool(cells) and all(re.fullmatch(r":?-{1,}:?", c or "") for c in cells)


def _table_html(rows):
    head, body = rows[0], rows[1:]
    out = ["<table>", "<thead><tr>"]
    out += ["<th>" + _inline(c) + "</th>" for c in head]
    out.append("</tr></thead><tbody>")
    for r in body:
        cells = list(r) + [""] * (len(head) - len(r))
        out.append(
            "<tr>" + "".join("<td>" + _inline(c) + "</td>" for c in cells[: len(head)]) + "</tr>"
        )
    out.append("</tbody></table>")
    return "\n".join(out)


def md_to_html(md: str, *, h1_class: str = "section", first_h1_plain: bool = False) -> str:
    lines = md.split("\n")
    out = []
    para = []
    li_buf = []
    seen_h1 = False

    def flush_para():
        nonlocal para
        if para:
            out.append("<p>" + _inline(" ".join(x.strip() for x in para)) + "</p>")
            para = []

    def flush_list():
        nonlocal li_buf
        if li_buf:
            out.append("<ul>" + "".join("<li>" + _inline(x) + "</li>" for x in li_buf) + "</ul>")
            li_buf = []

    i = 0
    n = len(lines)
    while i < n:
        line = lines[i].rstrip()
        m = re.match(r"^(#{1,4})\s+(.*)$", line)
        if m:
            flush_para()
            flush_list()
            lvl, txt = len(m.group(1)), m.group(2).strip()
            if lvl == 1:
                cls = h1_class + (" first" if not seen_h1 else "")
                seen_h1 = True
                out.append('<h1 class="%s">%s</h1>' % (cls, _inline(txt)))
            else:
                out.append("<h%d>%s</h%d>" % (lvl, _inline(txt), lvl))
            i += 1
            continue
        if line.startswith("|") and i + 1 < n and _is_sep(lines[i + 1]):
            flush_para()
            flush_list()
            rows = [_split_row(line)]
            i += 2
            while i < n and lines[i].strip().startswith("|"):
                rows.append(_split_row(lines[i]))
                i += 1
            out.append(_table_html(rows))
            continue
        if re.fullmatch(r"-{3,}", line.strip()):
            flush_para()
            flush_list()
            out.append("<hr>")
            i += 1
            continue
        if line.startswith("- ") or line.startswith("* "):
            flush_para()
            li_buf.append(line[2:].strip())
            i += 1
            continue
        if line.startswith("> "):
            flush_para()
            flush_list()
            q = []
            while i < n and lines[i].startswith("> "):
                q.append(lines[i][2:].strip())
                i += 1
            out.append("<blockquote>" + _inline(" ".join(q)) + "</blockquote>")
            continue
        if not line.strip():
            flush_para()
            flush_list()
            i += 1
            continue
        if re.match(r"^\d+\.\s+", line):
            flush_para()
            flush_list()
            ol = []
            while i < n and re.match(r"^\d+\.\s+", lines[i]):
                ol.append(re.sub(r"^\d+\.\s+", "", lines[i]).strip())
                i += 1
            out.append("<ol>" + "".join("<li>" + _inline(x) + "</li>" for x in ol) + "</ol>")
            continue
        para.append(line)
        i += 1
    flush_para()
    flush_list()
    return "\n".join(out)


def document(body_html: str, *, title: str, css: str) -> str:
    return (
        "<!doctype html>\n<html lang=\"ru\"><head><meta charset=\"utf-8\">"
        "<title>" + html.escape(title) + "</title><style>" + css + "</style></head><body>\n"
        + body_html + "\n</body></html>\n"
    )
