#!/usr/bin/env python3
"""Rebuild the КТ-1 PDF artifacts from docs/_src/*.md via Chromium --headless --print-to-pdf.

Output PDFs are vector (real text layer, no raster images) with page numbers from CSS @page
margin boxes.  Usage:  python3 docs/_src/build_pdfs.py
"""
import re
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import md2html  # noqa: E402

SRC = Path(__file__).resolve().parent
DOCS = SRC.parent
WORK = Path("/tmp/pi/ea-upgrade/artifacts/html")
DATE = "17.12.2026"

TITLE_BLOCK = """
<div class="titlepage">
  <div class="eyebrow">КТ-1 · Бизнес-архитектура · ТЗ v1</div>
  <h1>КТ-1 · Бизнес-архитектура LMS · __DATE__</h1>
  <div class="sub">Стейкхолдеры и KPI · Методика расчёта показателей ·
  Карта бизнес-способностей · SWOT и PESTEL</div>
  <div class="kpis">
    <div class="kpi"><div class="v">99,9&nbsp;%</div>
      <div class="l">Доступность LMS в месяц — цель; 99&nbsp;% — нижняя граница кейса и порог эскалации</div></div>
    <div class="kpi"><div class="v">80&nbsp;%</div>
      <div class="l">MAU к M18; ≥&nbsp;60&nbsp;% на конец пилота (M16)</div></div>
    <div class="kpi"><div class="v">85&nbsp;%</div>
      <div class="l">курсов активно ведутся в LMS к M18 (≥&nbsp;60&nbsp;% к M16)</div></div>
    <div class="kpi"><div class="v">99&nbsp;%</div>
      <div class="l">корректно сверенных академических записей; критичные поля 100&nbsp;%</div></div>
    <div class="kpi"><div class="v">50 млн ₽</div>
      <div class="l">TCO 36 мес ≤ 50&nbsp;000&nbsp;000&nbsp;₽ = 33,6 + 11,7 + 4,7; порог 48&nbsp;млн ₽</div></div>
  </div>
  <div class="meta">
    <div><b>Дата:</b> __DATE__ · <b>Горизонт:</b> 36 мес (M1–M36) ·
      <b>Рамка бюджета:</b> ≤ 50 млн ₽ · <b>Состав:</b> 4 раздела,
      стейкхолдеры 12 групп + строка «вне охвата», способности 9 доменов,
      SWOT S7/W8/O6/T8, PESTEL 29 факторов.</div>
    <div><b>Синхронизировано с:</b> <code>reports/kt2-gap-roadmap-budget.xlsx</code>
      (01_Целевая_архитектура, 02_Gap-анализ, 03_Roadmap_TOGAF, 04_Бюджет, 05_Риски,
      06_Требования_СБ, 07_Источники, 08_Допущения);
      <code>models/as-is/LMS_AsIs.archimate</code>;
      <code>models/to-be/LMS_ToBe_Technology.archimate</code>;
      <code>docs/osterwalder-canvas.pdf</code>; <code>docs/adr/</code>;
      <code>docs/traceability.md</code>; <code>docs/qa-bank.md</code>;
      <code>docs/threat-model.md</code></div>
    <div><b>Статус:</b> КТ-1 v2 — синхронизирована с ТЗ v1 и книгой КТ-2; заменяет прежнюю
      редакцию этого PDF. Устаревшая книга КТ-1 (12 мес, 49,1 млн ₽) перенесена в
      <code>docs/archive/gap-roadmap-budget-risks.KT1-archive.xlsx</code>.</div>
    <div><b>Сборка:</b> <code>docs/_src/stakeholders-capabilities-swot.md</code> →
      <code>docs/_src/build_pdfs.py</code> (Chromium print-to-pdf: векторный PDF с текстовым слоем).</div>
  </div>
</div>
""".replace("__DATE__", DATE)

CANVAS_HEAD = """
<div class="head">
  <span class="t">Канва Остервальдера · LMS университета</span>
  <span class="s">To-Be · 36 мес · ≤ 50 млн ₽</span>
  <span class="r">КТ-1 · Бизнес-архитектура · ТЗ v1 · __DATE__ · 9 блоков, ≤ 7 пунктов в каждом<br>
  Все суммы — <code>reports/kt2-gap-roadmap-budget.xlsx</code> (04_Бюджет, 08_Допущения); источники — <code>docs/_src/osterwalder-canvas.md</code></span>
</div>
""".replace("__DATE__", DATE)

CANVAS_SUM = {
    8: "<div class=\"sum\"><b>Итого ≤ 50,0 млн ₽ (50 000 000 ₽)</b> = "
    "33,6 создание (CAPEX) + 11,7 эксплуатация (OPEX, 36 мес) + 4,7 резерв (9,4 %)</div>",
    9: "<div class=\"sum\"><b>50 000 000 ₽ / 36 мес</b> = 33,6 создание + 11,7 эксплуатация + "
    "4,7 резерв · 667 ₽ на студента в год (16,67 млн ₽/год ÷ 25 000)</div>",
}


def chromepdf(html_path: Path, pdf_path: Path) -> None:
    cmd = [
        "chromium", "--headless", "--disable-gpu", "--no-sandbox", "--no-pdf-header-footer",
        "--run-all-compositor-stages-before-draw", "--virtual-time-budget=3000",
        f"--print-to-pdf={pdf_path}", str(html_path),
    ]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0 or not pdf_path.exists():
        raise SystemExit("chromium failed:\n" + r.stderr[-2000:])
    print("  pdf:", pdf_path, pdf_path.stat().st_size, "bytes")


def build_stakeholders() -> None:
    md = (SRC / "stakeholders-capabilities-swot.md").read_text(encoding="utf-8")
    body = TITLE_BLOCK + md2html.md_to_html(md, h1_class="section")
    css = md2html.css_base(
        "A4",
        "КТ-1 · Бизнес-архитектура LMS · ТЗ v1",
        DATE + " · горизонт 36 мес · ≤ 50 млн ₽",
    )
    html = md2html.document(body, title="КТ-1 · Бизнес-архитектура LMS · " + DATE, css=css)
    WORK.mkdir(parents=True, exist_ok=True)
    hp = WORK / "stakeholders-capabilities-swot.html"
    hp.write_text(html, encoding="utf-8")
    print("building stakeholders-capabilities-swot.pdf ...")
    chromepdf(hp, DOCS / "stakeholders-capabilities-swot.pdf")


def money(html_text: str) -> str:
    return re.sub(
        r"(?<![\d,.])(\d+(?:,\d+)?\s?млн\s?₽)",
        r'<span class="money">\1</span>',
        html_text,
    )


def build_canvas() -> None:
    md = (SRC / "osterwalder-canvas.md").read_text(encoding="utf-8")
    blocks = {}
    cur = None
    for line in md.split("\n"):
        m = re.match(r"^## (\d+)\.\s*(.*)$", line)
        if m:
            cur = int(m.group(1))
            blocks[cur] = {"title": m.group(2).strip(), "items": []}
        elif cur and line.startswith("- "):
            blocks[cur]["items"].append(line[2:].strip())
    assert sorted(blocks) == list(range(1, 10)), sorted(blocks)

    parts = [CANVAS_HEAD, '<div class="grid">']
    for k in range(1, 10):
        b = blocks[k]
        assert 1 <= len(b["items"]) <= 7, (k, len(b["items"]))
        lis = "".join("<li>" + md2html._inline(it) + "</li>" for it in b["items"])
        parts.append(
            f'<div class="b" id="b{k}"><h3><span class="num">{k}</span>{md2html._inline(b["title"])}</h3>'
            f"<ul>{lis}</ul>{CANVAS_SUM.get(k, '')}</div>"
        )
    parts.append("</div>")
    body = money("\n".join(parts)).replace(
        "<code>reports/kt2-gap-roadmap-budget.xlsx</code>",
        "<strong>reports/kt2-gap-roadmap-budget.xlsx</strong>",
    )
    html = md2html.document(
        body, title="Канва Остервальдера — LMS университета (To-Be) · " + DATE, css=md2html.CANVAS_CSS
    )
    WORK.mkdir(parents=True, exist_ok=True)
    hp = WORK / "osterwalder-canvas.html"
    hp.write_text(html, encoding="utf-8")
    print("building osterwalder-canvas.pdf ...")
    chromepdf(hp, DOCS / "osterwalder-canvas.pdf")


if __name__ == "__main__":
    build_stakeholders()
    build_canvas()
