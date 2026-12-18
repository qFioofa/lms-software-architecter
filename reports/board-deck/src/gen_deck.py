# -*- coding: utf-8 -*-
"""Генератор финальной презентации для Совета директоров (и разрезов КТ-1 / КТ-2).

Пишет HTML в reports/board-deck/src/, затем конвертирует в PDF через chromium --headless.
Запуск:  python3 reports/board-deck/src/gen_deck.py [--check]

Все цифры — из артефактов репозитория:
  reports/kt2-gap-roadmap-budget.xlsx  (01..08)
  docs/stakeholders-capabilities-swot.pdf, docs/osterwalder-canvas.pdf
  models/as-is/LMS_AsIs.archimate, models/to-be/LMS_ToBe_Technology.archimate
  reports/renders/*.png
"""
import os, subprocess, sys, json

HERE = os.path.dirname(os.path.abspath(__file__))
DECK_DIR = os.path.dirname(HERE)                     # reports/board-deck
REPO = os.path.dirname(os.path.dirname(DECK_DIR))    # repo root
OUT = HERE

CHROME_CANDIDATES = ["chromium", "chromium-browser", "google-chrome"]

CSS = r"""
@page { size: 960pt 540pt; margin: 0; }
*{box-sizing:border-box}
html,body{margin:0;padding:0;background:#fff}
body{font-family:"DejaVu Sans",sans-serif;color:#1A1A1A;-webkit-print-color-adjust:exact;print-color-adjust:exact;font-size:11.5pt}
.slide{position:relative;width:960pt;height:540pt;overflow:hidden;page-break-after:always;break-after:page;background:#fff;display:flex;flex-direction:column}
.slide:last-child{page-break-after:auto;break-after:auto}
.bar{height:5pt;background:#2E75B6;flex:none}
.head{padding:11pt 36pt 0 36pt;flex:none}
h1.title{font-size:21.5pt;line-height:1.14;font-weight:700;color:#1F3864;margin:0}
.key{font-size:10.8pt;line-height:1.3;color:#3C3C3C;margin-top:4pt}
.content{flex:1;min-height:0;padding:8pt 36pt 0 36pt}
.foot{flex:none;height:23pt;padding:0 36pt;display:flex;justify-content:space-between;align-items:center;font-size:7.4pt;color:#6B7280;border-top:0.5pt solid #D9E2F3}
.foot.light{border-top:0.5pt solid #2E75B6;color:#9DB7DA;padding:0 48pt;height:26pt}
.pnum{font-weight:700;color:#1F3864}
.ph{color:#BF8F00;font-weight:700}

/* ---------- титул ---------- */
.slide.title-slide{background:#1F3864;color:#fff;padding:0}
.tlabel{padding:30pt 48pt 0;font-size:11pt;color:#9DB7DA}
.ttitle{padding:12pt 48pt 0;font-size:34pt;line-height:1.1;font-weight:700;color:#fff;margin:0}
.tsub{padding:12pt 48pt 0;font-size:12.5pt;line-height:1.38;color:#D9E2F3}
.chips{display:flex;gap:14pt;padding:18pt 48pt 0}
.chip{flex:1;background:#2E75B6;padding:9pt 8pt;text-align:center}
.chip b{display:block;font-size:22pt;line-height:1.1;color:#fff}
.chip span{display:block;font-size:8.8pt;color:#D9E2F3;margin-top:2pt}
.ask{margin:16pt 48pt 0;background:rgba(255,255,255,0.09);border-left:3pt solid #FFBE89;padding:8pt 12pt;font-size:10.8pt;line-height:1.35;color:#fff}
.team{display:flex;gap:10pt;margin:14pt 48pt 0}
.team div{flex:1;background:rgba(255,255,255,0.07);border-top:2pt solid #2E75B6;padding:7pt 8pt}
.team span{display:block;font-size:8pt;color:#9DB7DA;line-height:1.2}
.team b{display:block;font-size:10pt;color:#fff;margin-top:2pt}

/* ---------- общие блоки ---------- */
.split{display:flex;gap:16pt;height:100%}
.col-l{flex:1;min-width:0}
.col-r{width:428pt;flex:none}
.fig{display:flex;align-items:center;justify-content:center;min-height:0}
.fig img{max-width:100%;max-height:100%;width:auto;height:auto}
ul.bl{margin:0;padding-left:13pt;font-size:11.3pt;line-height:1.33}
ul.bl li{margin-bottom:7pt}
ul.bl li b{color:#1F3864}
ul.bl li::marker{color:#2E75B6}

table.tbl{width:100%;border-collapse:collapse;font-size:10.6pt}
.tbl th{background:#1F3864;color:#fff;font-weight:700;font-size:9.2pt;text-align:left;padding:5pt 7pt;line-height:1.15}
.tbl td{padding:4.8pt 7pt;border-bottom:0.5pt solid #D9E2F3;vertical-align:top;line-height:1.22}
.tbl tr:nth-child(even) td{background:#F4F7FC}
.tbl td.b{font-weight:700;color:#1F3864;white-space:nowrap}
.tbl td.c{text-align:center}
.tbl.rt{font-size:9.6pt}
.tbl.rt th{font-size:8.4pt;padding:4pt 6pt}
.tbl.rt td{padding:4pt 6pt;line-height:1.2}
.tbl.small{font-size:8.2pt}
.tbl.small th{font-size:7.4pt;padding:2.6pt 4pt}
.tbl.small td{padding:2.4pt 4pt;line-height:1.15}

.badge{display:inline-block;background:#D9E2F3;color:#1F3864;font-size:8.6pt;font-weight:700;padding:2pt 6pt}

/* ---------- слайд 2: As-Is ---------- */
.vis{border:0.8pt solid #2E75B6;background:#F4F7FC;padding:10pt 12pt;height:100%;display:flex;flex-direction:column}
.vis-h{font-size:9.6pt;font-weight:700;color:#1F3864;text-transform:uppercase;letter-spacing:0.2pt;margin-bottom:8pt}
.levels{display:flex;flex-direction:column;gap:3pt}
.lvl{display:flex;gap:8pt;align-items:flex-start}
.lvl-h{width:92pt;flex:none;font-size:9.4pt;font-weight:700;color:#1F3864;line-height:1.15;padding-top:2pt;white-space:nowrap}
.lvl-h b{font-size:11.5pt;color:#2E75B6;margin-left:2pt}
.lvl-b{flex:1;display:flex;flex-wrap:wrap;gap:4pt;min-width:0}
.lvl-chip{background:#fff;border:0.5pt solid #8FAADC;color:#1F3864;font-size:9pt;font-weight:700;padding:3pt 6pt;line-height:1.15}
.lvl-chip.act{background:#D9E2F3;border-color:#2E75B6}
.lvl-chip.app{background:#1F3864;border-color:#1F3864;color:#fff}
.lvl-arrow{width:92pt;text-align:center;color:#2E75B6;font-size:9pt;font-weight:700;line-height:1;margin:-1pt 0}
.no-row{display:flex;flex-wrap:wrap;gap:5pt;margin-top:10pt}
.no{background:#fff;border:0.7pt solid #C00000;color:#C00000;font-size:9pt;font-weight:700;padding:3.5pt 6pt}
.gap-h{font-size:9.4pt;font-weight:700;color:#1F3864;margin-top:10pt}

/* ---------- полоса gap ---------- */
.gapbar{display:flex;height:22pt;margin-top:4pt;font-size:9.2pt;font-weight:700;color:#fff;overflow:hidden}
.gapbar span{display:flex;align-items:center;justify-content:center}
.gapbar .crit{background:#C00000;flex:12}
.gapbar .high{background:#BF8F00;flex:9}
.gapbar .mid{background:#548235;flex:3}
.gapbar.vert{flex-direction:column;height:auto;width:100%}
.gapbar.vert span{height:34pt}

/* ---------- слайд 3: цели и KPI ---------- */
.goals{display:flex;gap:12pt}
.goal{flex:1;border-top:3pt solid #1F3864;background:#F4F7FC;padding:11pt 13pt}
.goal .gv{font-size:30pt;font-weight:700;color:#1F3864;line-height:1.08}
.goal .gl{font-size:10.4pt;color:#3C3C3C;margin-top:4pt;line-height:1.28}
.kpis{display:flex;gap:11pt;margin-top:16pt}
.kpi{flex:1;border:0.6pt solid #2E75B6;background:#fff;padding:11pt 11pt;min-width:0}
.kpi .kv{font-size:28pt;font-weight:700;color:#2E75B6;line-height:1.05}
.kpi .kt{font-size:11pt;color:#1A1A1A;margin-top:4pt;line-height:1.25}

/* ---------- шапки/чипы ---------- */
.chips2{display:flex;flex-wrap:wrap;gap:8pt;margin-bottom:10pt}
.chip2{flex:1 1 44%;background:#1F3864;color:#fff;padding:7pt 8pt;text-align:center;font-size:15pt;font-weight:700;line-height:1.1}
.chip2 small{display:block;font-size:8.6pt;font-weight:400;color:#D9E2F3;margin-top:1pt}
.smallchips{display:flex;flex-wrap:wrap;gap:5pt;margin-bottom:8pt}
.smallchip{background:#EDE7F6;border:0.6pt solid #2E75B6;color:#1F3864;font-size:8.6pt;font-weight:700;padding:3pt 6pt}
.smallchip.a{background:#D9E2F3}
.smallchip.g{background:#E2EFDA;border-color:#548235;color:#3B5C26}

/* ---------- компоненты приложений ---------- */
.grp{font-size:9.4pt;font-weight:700;color:#1F3864;text-transform:uppercase;letter-spacing:.3pt;margin:7pt 0 4pt}
.grp.first{margin-top:0}
.comp{display:flex;gap:8pt;align-items:baseline;background:#F4F7FC;border-left:3pt solid #2E75B6;padding:6pt 9pt;margin-bottom:6pt}
.comp.ext{border-left-color:#BF8F00}
.comp b{font-size:11pt;color:#1F3864;min-width:52pt}
.comp span{font-size:9.8pt;line-height:1.25}
.proto{font-size:9.2pt;color:#1A1A1A;margin-top:6pt;line-height:1.3}
.acc{font-size:10pt;font-weight:700;color:#3B5C26;background:#E2EFDA;border-left:3pt solid #548235;padding:6pt 9pt;margin-top:8pt;line-height:1.25}

/* ---------- слайд 5: способности ---------- */
.caps{display:flex;gap:9pt}
.cap{flex:1;border-top:3pt solid #1F3864;background:#F4F7FC;padding:9pt 8pt;min-width:0}
.cap h4{margin:0 0 7pt;font-size:10.4pt;line-height:1.22;color:#1F3864;font-weight:700}
.cap .ci{background:#fff;border:0.5pt solid #8FAADC;padding:6pt 6pt;margin-bottom:5pt;font-size:9.4pt;line-height:1.22}
.cap .ci b{color:#2E75B6;margin-right:2pt}
.cap .ci.last{margin-bottom:0}
.cap:nth-child(2){border-top-color:#2E75B6}
.cap:nth-child(3){border-top-color:#548235}
.cap:nth-child(4){border-top-color:#BF8F00}
.cap:nth-child(5){border-top-color:#7B5EA7}
.capband{display:flex;gap:11pt;margin-top:14pt}
.capband .bd{flex:1;padding:8pt 11pt;font-size:9.6pt;line-height:1.3;background:#fff;border:0.6pt solid #D9E2F3}
.capband .bd.hi{background:#E2EFDA;border-color:#548235;font-weight:700;color:#3B5C26;font-size:10pt}

/* ---------- CG-полоса ---------- */
.cgstrip{display:flex;gap:5pt;margin-top:11pt}
.cg{flex:1;border-top:2.5pt solid #2E75B6;background:#F4F7FC;padding:7pt 4pt;text-align:center;min-width:0}
.cg b{display:block;font-size:11pt;color:#1F3864;line-height:1.1}
.cg span{display:block;font-size:9pt;color:#2E75B6;font-weight:700}
.cg small{display:block;font-size:8.8pt;color:#3C3C3C;line-height:1.18;margin-top:2pt}
.cg.first{border-top-color:#548235}
.cg.last{border-top-color:#C00000}
.s9 .col-r{width:452pt;align-self:center}
.s9 .col-r img{height:248pt;width:auto;max-width:100%;max-height:none}
.s9 ul.bl{font-size:12.6pt;line-height:1.38}
.s9 ul.bl li{margin-bottom:9pt}

/* ---------- слайд 10: бюджет ---------- */
.dir7{display:flex;gap:8pt}
.dir{flex:1;border-top:2.5pt solid #2E75B6;background:#F4F7FC;padding:8pt 8pt;min-width:0}
.dir b{display:block;font-size:17.5pt;color:#1F3864;line-height:1.08}
.dir span{display:block;font-size:9.2pt;color:#3C3C3C;line-height:1.2;margin-top:3pt}
.dir small{display:block;font-size:9pt;color:#6B7280;margin-top:2pt}
.dir.d1{border-top-color:#1F3864}
.dir.d2{border-top-color:#2E75B6}
.dir.d3{border-top-color:#7B5EA7}
.dir.d4{border-top-color:#BF8F00}
.dir.d5{border-top-color:#C00000}
.dir.d6{border-top-color:#548235}
.dir.d7{border-top-color:#6B7280}
.budget-row{display:flex;gap:14pt;margin-top:17pt;align-items:stretch}
.bcol{flex:1;min-width:0}
.bcol h5{margin:0 0 5pt;font-size:9.4pt;color:#1F3864;font-weight:700;letter-spacing:.2pt}
.stack{display:flex;height:44pt;overflow:hidden;margin-top:18pt;border:0.5pt solid #D9E2F3}
.stack span{display:flex;flex-direction:column;align-items:center;justify-content:center;font-size:9.6pt;font-weight:700;color:#fff;overflow:hidden;white-space:nowrap;line-height:1.1}
.stack span small{display:block;font-size:8.2pt;font-weight:700;color:#fff;line-height:1.1;margin-top:1pt}
.years{display:flex;gap:9pt}
.year{flex:1;text-align:center;border:0.6pt solid #2E75B6;background:#fff;padding:8pt 6pt}
.year b{display:block;font-size:19pt;color:#1F3864;line-height:1.08}
.year span{display:block;font-size:8.8pt;color:#3C3C3C;line-height:1.22}
.year small{display:block;font-size:8.8pt;color:#2E75B6;font-weight:700}
.econ{display:flex;gap:9pt;margin-top:18pt;align-items:stretch}
.echip{flex:1;background:#D9E2F3;padding:8pt 10pt;font-size:9.8pt;line-height:1.25;color:#1F3864}
.echip b{font-size:15pt;display:block;line-height:1.1}
.stamp{flex:none;background:#E2EFDA;border:1pt solid #548235;color:#3B5C26;font-weight:700;font-size:11pt;padding:8pt 12pt;display:flex;align-items:center;text-align:center;line-height:1.25}

/* ---------- слайд 11: матрица рисков ---------- */
.matrix{display:grid;grid-template-columns:14pt repeat(5, 48pt);grid-template-rows: repeat(5, 48pt) 14pt;gap:2pt}
.mx-cell{border:0.5pt solid #D9E2F3;background:#FAFBFE;display:flex;flex-wrap:wrap;align-content:center;justify-content:center;gap:1pt;padding:2pt;min-width:0}
.mx-cell.hi{background:#FBE9E9;border-color:#E7B3B3}
.mx-cell.md{background:#FCF4E0;border-color:#E8D49A}
.mx-cell.lo{background:#EEF5EA;border-color:#BFD6B0}
.mx-dot{font-size:5.9pt;font-weight:700;line-height:1;padding:1.2pt 1.6pt;color:#fff;background:#C00000}
.mx-dot.md{background:#BF8F00}
.mx-dot.lo{background:#548235}
.mx-lbl{font-size:8.4pt;color:#5A6472;display:flex;align-items:center;justify-content:center;font-weight:700}
.mx-lbl.v{writing-mode:vertical-rl;transform:rotate(180deg)}
.mx-wrap{display:flex;gap:5pt;align-items:stretch}
.mx-col{display:flex;flex-direction:column;min-width:0}
.mx-ax{font-size:9pt;font-weight:700;color:#1F3864;text-align:right;margin-bottom:3pt}
.mx-ay{font-size:9pt;font-weight:700;color:#1F3864;writing-mode:vertical-rl;transform:rotate(180deg);display:flex;align-items:center;justify-content:center;padding-top:16pt}

/* ---------- слайд 12 ---------- */
.dec{display:flex;gap:12pt}
.dec .d{flex:1;border-top:3pt solid #1F3864;background:#F4F7FC;padding:16pt 15pt}
.dec .d .dn{font-size:9.6pt;color:#2E75B6;font-weight:700;letter-spacing:.3pt}
.dec .d b{display:block;font-size:16.5pt;color:#1F3864;line-height:1.18;margin:6pt 0 7pt}
.dec .d span{display:block;font-size:11pt;line-height:1.34;color:#1A1A1A}
.thanks{margin-top:22pt;background:#1F3864;color:#fff;padding:18pt 20pt;display:flex;align-items:center;justify-content:space-between;gap:14pt}
.thanks .th1{font-size:27pt;font-weight:700;letter-spacing:.3pt}
.thanks .th2{font-size:9.8pt;color:#D9E2F3;line-height:1.35;text-align:right}
.timeline{display:flex;gap:5pt;margin-top:18pt}
.tl{flex:1;border-top:2pt solid #8FAADC;padding:7pt 4pt;font-size:9pt;color:#3C3C3C;text-align:center;line-height:1.2}
.tl b{display:block;font-size:10.4pt;color:#1F3864}
"""

CHECK_JS = r"""
<script>
(function(){
  if (location.search.indexOf('check') < 0) return;
  var out = [];
  function rectOf(e){ var r = e.getBoundingClientRect(); return r; }
  document.querySelectorAll('.slide').forEach(function(s, i){
    var r = s.getBoundingClientRect();
    s.querySelectorAll('*').forEach(function(el){
      if (el.tagName === 'SCRIPT' || el.id === 'ovf') return;
      var b = el.getBoundingClientRect();
      if (b.width === 0 && b.height === 0) return;
      if (b.bottom > r.bottom + 1.5 || b.right > r.right + 1.5 || b.top < r.top - 1.5 || b.left < r.left - 1.5) {
        out.push('s' + (i+1) + ':' + (el.className || el.tagName) + ' dB=' + Math.round(b.bottom - r.bottom) + ' dR=' + Math.round(b.right - r.right) + ' dT=' + Math.round(r.top - b.top) + ' dL=' + Math.round(r.left - b.left));
      }
      if (el.scrollHeight > el.clientHeight + 1.5 && el.clientHeight > 0 && getComputedStyle(el).overflow !== 'visible') {
        out.push('s' + (i+1) + ':clip ' + (el.className || el.tagName) + ' ' + (el.scrollHeight - el.clientHeight));
      }
    });
  });
  var pre = document.createElement('pre');
  pre.id = 'ovf';
  pre.textContent = 'RESULT ' + JSON.stringify(out);
  document.body.appendChild(pre);
})();
</script>
"""

# ------------------------------------------------------------------ helpers

def slide_head(title, key):
    return f'<div class="bar"></div><div class="head"><h1 class="title">{title}</h1><div class="key">{key}</div></div>'


def foot(src, speaker, num, total, kind="board"):
    right = f"{num} / {total}"
    sp = f" · говорит: <b>{speaker}</b>" if speaker else ""
    return f'<div class="foot"><span>Источник: {src}{sp}</span><span class="pnum">{right}</span></div>'


def img(path, alt=""):
    p = os.path.relpath(os.path.join(REPO, path), HERE)
    return f'<img src="{p}" alt="{alt}">'


def bullets(items):
    return '<ul class="bl">' + ''.join(f'<li>{i}</li>' for i in items) + '</ul>'


def wrap(slides, title):
    body = "\n".join(slides)
    return f"""<!doctype html>
<html lang="ru"><head><meta charset="utf-8"><title>{title}</title><style>{CSS}</style></head>
<body>
{body}
{CHECK_JS}
</body></html>"""


# ------------------------------------------------------------------ shared slide bodies

def s_asis():
    actors = ["Студент", "Преподаватель", "Сотрудник деканата", "IT-поддержка"]
    procs = ["Запись на курс", "Проведение курса", "Оценивание студента",
             "Ведение академических записей", "Формирование расписаний", "IT-поддержка пользователей"]
    apps = ["LMS-платформа", "Api-шлюз", "Система деканата"]

    def level(name, n, items, cls=""):
        chips = ''.join(f'<span class="lvl-chip {cls}">{x}</span>' for x in items)
        return (f'<div class="lvl"><div class="lvl-h">{name}: <b>{n}</b></div>'
                f'<div class="lvl-b">{chips}</div></div>')

    vis = (
        '<div class="vis">'
        '<div class="vis-h">As-Is · 4 актора → 6 процессов → 3 приложения</div>'
        '<div class="levels">'
        + level("Акторы", 4, actors, "act")
        + '<div class="lvl-arrow">↓</div>'
        + level("Процессы", 6, procs)
        + '<div class="lvl-arrow">↓</div>'
        + level("Приложения", 3, apps, "app")
        + '</div>'
        '<div class="no-row"><span class="no">НЕТ · SSO</span><span class="no">НЕТ · SIEM</span>'
        '<span class="no">НЕТ · DR</span><span class="no">НЕТ · HA</span><span class="no">НЕТ · шифрование</span></div>'
        '<div class="gap-h">24 разрыва</div>'
        '<div class="gapbar"><span class="crit">12 критических</span><span class="high">9 высоких</span><span class="mid">3 средних</span></div>'
        '</div>'
    )
    return vis


def s_goals_kpi():
    goals = (
        '<div class="goals">'
        '<div class="goal"><div class="gv">≥ 99,9%</div><div class="gl">доступность LMS в месяц (порог кейса ≥ 99%); RPO ≤ 1 ч, RTO ≤ 4 ч</div></div>'
        '<div class="goal"><div class="gv">152-ФЗ · ФСТЭК</div><div class="gl">соответствие и защита персональных данных: 20 требований СБ SR-01…SR-20</div></div>'
        '<div class="goal"><div class="gv">≤ 50,0 млн ₽</div><div class="gl">стоимость владения за 36 месяцев; Constraint в To-Be модели</div></div>'
        '</div>'
    )
    kpis = [
        ("≥ 80%", "MAU: студенты с значимым действием в LMS за 30 дней"),
        ("≥ 85%", "курсов активно ведутся в LMS"),
        ("≥ 99%", "корректно сверенных академических записей"),
        ("≤ 50 млн ₽", "полная стоимость = факт + обязательства + план"),
        ("≥ 99,9%", "доступность LMS = (T − простой) / T × 100%"),
        ("≥ 90%", "проверенных курсов проходят чек-лист методистов"),
    ]
    row = '<div class="kpis">' + ''.join(
        f'<div class="kpi"><div class="kv">{v}</div><div class="kt">{t}</div></div>'
        for v, t in kpis) + '</div>'
    return goals + row


STAKEHOLDERS = [
    ("Студенты", "Единый доступ к учебным курсам и материалам", "MAU ≥ 80%", "Неполные сведения из старых систем"),
    ("Преподаватели", "Удобные инструменты ведения курсов при сохранении педагогической роли", "≥ 85% курсов в LMS", "Сопротивление и рост трудоёмкости"),
    ("Деканат", "Корректность академических записей и непрерывность учёта", "≥ 99% корректно сверенных записей", "Несовместимость legacy-систем"),
    ("Руководство университета", "Цели трансформации и контроль инвестиций", "Совокупные затраты ≤ 50 млн ₽", "Рост стоимости и объёма проекта"),
    ("ИТ-служба и ИБ", "Эксплуатационная устойчивость, защита данных, управляемость платформы", "Доступность LMS ≥ 99% в месяц", "Техническая сложность"),
    ("Методисты", "Единые требования к качеству электронных курсов", "≥ 90% проверенных курсов по чек-листу", "Стандартизация повышает нагрузку"),
]

CONFLICTS = [
    ("Студенты ↔ Деканат", "несовместимость legacy", "обследование данных и поэтапная проверяемая миграция; критерий ≥ 99% совпадений (G-09)", "W3"),
    ("Преподаватели ↔ администрация", "цифровизация как угроза профессии", "пилот на 3 факультетах 1,0 млн ₽ · обучение 1,2 млн ₽ · изменения 0,6 млн ₽ (6.1–6.3, R-10)", "W4"),
    ("Руководство ↔ ИТ-команда", "объём против бюджета 50 млн ₽", "приоритет обязательным учебным сценариям; резерв 4,7 млн ₽ (7.1, R-08)", "CG0–CG9"),
]


def s_stakeholders(extra_note=""):
    rows = ''.join(
        f'<tr><td class="b">{g}</td><td>{i}</td><td>{k}</td><td>{c}</td></tr>' for g, i, k, c in STAKEHOLDERS)
    tbl = ('<table class="tbl"><tr><th style="width:19%">Группа</th><th style="width:31%">Интерес</th>'
           '<th style="width:26%">KPI</th><th>Риск / конфликт</th></tr>' + rows + '</table>')
    con = '<table class="tbl" style="margin-top:8pt"><tr><th style="width:18%">Конфликт</th><th style="width:19%">Причина</th><th>Договорённость и мера</th><th style="width:8%">Волна</th></tr>' + ''.join(
        f'<tr><td class="b">{a}</td><td>{b}</td><td>{c}</td><td class="c">{d}</td></tr>' for a, b, c, d in CONFLICTS) + '</table>'
    return tbl + con


CAPS = [
    ("1. Управление образовательными программами", [
        ("1.1", "Управление образовательными программами"),
        ("1.2", "Планирование образовательной деятельности"),
        ("1.3", "Управление реализацией образовательных программ")]),
    ("2. Управление образовательным контентом", [
        ("2.1", "Разработка учебно-методического обеспечения"),
        ("2.2", "Управление учебными материалами"),
        ("2.3", "Управление оценочными материалами")]),
    ("3. Управление контингентом и академической информацией", [
        ("3.1", "Управление данными обучающихся"),
        ("3.2", "Управление академическими результатами"),
        ("3.3", "Управление академической документацией")]),
    ("4. Взаимодействие и поддержка участников", [
        ("4.1", "Управление коммуникациями участников"),
        ("4.2", "Информационное сопровождение образовательной деятельности"),
        ("4.3", "Поддержка участников образовательного процесса")]),
    ("5. Управление качеством и цифровым обеспечением", [
        ("5.1", "Управление качеством образования"),
        ("5.2", "Аналитическое обеспечение образовательной деятельности"),
        ("5.3", "Управление цифровыми образовательными сервисами")]),
]


def s_capabilities():
    cols = []
    for gi, (gname, items) in enumerate(CAPS):
        its = ''.join(
            f'<div class="ci{" last" if k == len(items) - 1 else ""}"><b>{c}</b>{n}</div>' for k, (c, n) in enumerate(items))
        cols.append(f'<div class="cap"><h4>{gname}</h4>{its}</div>')
    caps = '<div class="caps">' + ''.join(cols) + '</div>'
    band = ('<div class="capband">'
            '<div class="bd hi">LMS на Rails закрывает ядро: контент, обучение, оценивание, расписание, личный кабинет. '
            'Академические записи ведёт деканат — источник истины; обмен через адаптер (≥ 99% совпадений, G-09).</div>'
            '<div class="bd"><b>Ценность по канве Остервальдера:</b> студентам — единая точка доступа · преподавателям — управление курсом без замены роли · '
            'деканату — согласованность данных · руководству — управляемая цифровизация.</div>'
            '</div>')
    return caps + band


def s_tobe_apps():
    left = (
        '<div class="grp first">Приложения</div>'
        '<div class="comp"><b>A-LMS</b><span>8,0 млн ₽ · LMS на Ruby on Rails · референс Canvas LMS (AGPL-3.0)</span></div>'
        '<div class="comp"><b>A-INT</b><span>3,5 млн ₽ · API Gateway + адаптер к деканату</span></div>'
        '<div class="comp"><b>A-BI</b><span>аналитический модуль · только чтение</span></div>'
        '<div class="grp">Внешняя система</div>'
        '<div class="comp ext"><b>A-LEG</b><span>0 ₽ · система деканата — внешняя, за шлюзом</span></div>'
        '<div class="proto"><b>Протоколы:</b> REST <code>/api/v1</code> · OIDC/SAML 2.0 (Keycloak) · S3 API · SFTP/SMTP</div>'
        '<div class="acc">G-09: ≥ 99% совпадений при контрольной сверке; 0 расхождений по оценкам и приказам</div>'
    )
    right = '<div class="col-r fig">' + img("reports/renders/01_context.png", "To-Be: контекст, приложения и сервисы") + '</div>'
    return f'<div class="split"><div class="col-l">{left}</div>{right}</div>'


def s_tobe_infra():
    left = (
        '<div class="chips2">'
        '<div class="chip2">3 AZ<small>Yandex Cloud, ru-central1 (РФ)</small></div>'
        '<div class="chip2">20 SR<small>SR-01…SR-20 с доказательствами</small></div>'
        '<div class="chip2">RPO ≤ 1 ч<small>потеря данных</small></div>'
        '<div class="chip2">RTO ≤ 4 ч<small>восстановление</small></div>'
        '</div>'
        + bullets([
            "<b>Платформа:</b> K8s 5 узлов · PostgreSQL 16 HA 2 узла 500 ГБ · Valkey HA · S3 5 ТБ · ALB · CDN",
            "<b>ИБ-контур:</b> Keycloak + MFA · KMS и КриптоПро (ГОСТ TLS) · WAF и DDoS · MaxPatrol SIEM/VM · Kaspersky · Cloud Backup 3-2-1",
            "<b>Доказательства:</b> акт аудита 152-ФЗ/ФСТЭК · пентест ×2 · учения DR · ИБ 7,5 млн ₽ (15%) · SR-01…SR-45: 20 + 25 (P0 26 / P1 15 / P2 4)",
        ])
    )
    right = '<div class="col-r fig">' + img("reports/renders/02_infrastructure_security.png", "To-Be: инфраструктура, СБ и эксплуатация") + '</div>'
    return f'<div class="split"><div class="col-l">{left}</div>{right}</div>'


GAPS = [
    ("G-01 · G-03", "Хостинг, сеть, вычисления", "площадки и платформы нет → Yandex Cloud (3 зоны), Kubernetes (5 узлов)", "W1 / W2"),
    ("G-04", "СУБД", "старая база деканата без резерва → PostgreSQL 16 HA, 2 узла, диск 500 ГБ", "W2"),
    ("G-09", "Интеграция с деканатом", "интеграции нет → API Gateway + адаптер, сверка ≥ 99%", "W3"),
    ("G-10", "Идентификация и доступ", "свои логины везде → Keycloak: SSO, MFA, роли", "W1"),
    ("G-11", "Шифрование", "шифрование не подтверждено → TLS/ГОСТ TLS, KMS, диски и копии", "W4"),
    ("G-16", "SIEM и ИБ-мониторинг", "SIEM нет → MaxPatrol SIEM: правила, оповещения, связка с ITSM", "W4"),
    ("G-20", "152-ФЗ и ФСТЭК", "нет модели угроз и оценки → модель угроз, аудит, соответствие", "W4"),
]


def s_gap(full=False):
    rows = ''.join(
        f'<tr><td class="b">{a}</td><td>{b}</td><td>{c}</td><td class="c">{d}</td></tr>' for a, b, c, d in GAPS)
    tbl = ('<table class="tbl"><tr><th style="width:11%">Gap ID</th><th style="width:20%">Домен</th>'
           '<th>As-Is → To-Be</th><th style="width:9%">Волна</th></tr>' + rows + '</table>')
    right = ('<div class="gapbar vert"><span class="crit">12 критических</span><span class="high">9 высоких</span>'
             '<span class="mid">3 средних</span></div>')
    return f'<div class="split"><div class="col-l">{tbl}</div><div class="col-r">{right}</div></div>'


CGATES = [
    ("CG0", "M0–1", "устав · команда · бюджет", "first"),
    ("CG1", "M1–3", "видение · бизнес-архитектура", ""),
    ("CG2", "M2–8", "архитектуры · решения · план", ""),
    ("CG3", "M7–10", "W1 · landing zone", ""),
    ("CG4", "M9–12", "W2 · ядро LMS", ""),
    ("CG5", "M11–14", "W3 · интеграция ≥ 99%", ""),
    ("CG6/7", "M13–16", "W4 · аудит 152-ФЗ · пилот", ""),
    ("CG8/9", "M15–18", "W5 · запуск · DR · передача", "last"),
]


def s_cgstrip():
    return '<div class="cgstrip">' + ''.join(
        f'<div class="cg {cls}"><b>{b}</b><span>{m}</span><small>{d}</small></div>' for b, m, d, cls in CGATES) + '</div>'


def s_roadmap():
    left = bullets([
        "<b>ADM A–F (M1–8):</b> видение, бизнес-, ИС- и техархитектура, решения, план и бюджет — ворота CG0–CG2",
        "<b>Волны:</b> W1 landing zone (M7–10) · W2 LMS core (M9–12) · W3 интеграция (M11–14) · W4 ИБ и пилот (M13–16) · W5 rollout и DR (M15–17)",
        "<b>Phase H (M17–18)</b> и эксплуатация до M36: SLA/SLO, совет по изменениям, передача в ИТ-службу",
    ])
    right = '<div class="col-r fig">' + img("reports/renders/03_roadmap.png", "To-Be: дорожная карта") + '</div>'
    return '<div class="split s9" style="height:auto"><div class="col-l">' + left + '</div>' + right + '</div>' + s_cgstrip()


DIRS = [
    ("Управление и архитектура", 7.0, 14, "d1"),
    ("Реализация LMS", 8.0, 16, "d2"),
    ("Интеграция и миграция", 6.5, 13, "d3"),
    ("Облачная инфраструктура", 11.7, 23.4, "d4"),
    ("Информационная безопасность", 7.5, 15, "d5"),
    ("Внедрение и обучение", 4.6, 9.2, "d6"),
    ("Резерв", 4.7, 9.4, "d7"),
]
STACK_COLORS = ["#1F3864", "#2E75B6", "#7B5EA7", "#BF8F00", "#C00000", "#548235", "#6B7280"]
STACK_SHORT = ["Управление", "LMS", "Интеграция", "Инфраструктура", "Безопасность", "Обучение", "Резерв"]


def s_budget():
    cards = ''.join(
        f'<div class="dir {k}"><b>{amt:.1f} млн ₽</b><span>{name}</span><small>{share} %</small></div>'
        for name, amt, share, k in DIRS)
    segs = ''.join(
        f'<span style="flex:{share};background:{STACK_COLORS[i]}">{amt:.1f}<small>{STACK_SHORT[i]}</small></span>'
        for i, (name, amt, share, k) in enumerate(DIRS))
    years = ''.join(
        f'<div class="year"><b>{amt}</b><span>{lab}</span><small>{share}</small></div>' for lab, amt, share in [
            ("Год 1 · M1–M12", "28,5 млн ₽", "57 %"),
            ("Год 2 · M13–M24", "13,3 млн ₽", "26,6 %"),
            ("Год 3 · M25–M36", "8,2 млн ₽", "16,4 %")])
    econ = ('<div class="echip"><b>13 ₽</b>облако / студент·мес (325 тыс. ₽/мес)</div>'
            '<div class="echip"><b>≈ 667 ₽</b>полная стоимость владения / студент·год</div>'
            '<div class="echip"><b>2 000 ₽</b>на студента за 36 мес (50 млн / 25 000)</div>'
            '<div class="echip"><b>300 ₽</b>ИБ 7,5 млн ₽ (15 %) / студент</div>'
            '<div class="econ-stamp"><div class="stamp">Проверка лимита<br>50 000 000 ₽ — OK</div></div>')
    return (
        f'<div class="dir7">{cards}</div>'
        f'<div class="budget-row"><div class="bcol"><h5>7 НАПРАВЛЕНИЙ · 50,0 МЛН ₽</h5>'
        f'<div class="stack">{segs}</div></div></div>'
        f'<div class="budget-row" style="margin-top:10pt"><div class="bcol">'
        f'<h5>ПО ГОДАМ: 28,5 + 13,3 + 8,2 = 50,0 МЛН ₽</h5><div class="years">{years}</div></div></div>'
        f'<div class="econ">{econ}</div>'
    )


RISKS = [
    ("R-01", "Утечка персональных данных", 3, 5, 15),
    ("R-02", "Несоответствие 152-ФЗ и ФСТЭК", 3, 5, 15),
    ("R-03", "Не связались с деканатом", 4, 4, 16),
    ("R-04", "Потеря данных при переносе", 3, 5, 15),
    ("R-05", "Недоступность облака или зоны", 2, 5, 10),
    ("R-06", "DDoS или шифровальщик", 3, 5, 15),
    ("R-07", "Ушёл ключевой сотрудник", 3, 4, 12),
    ("R-08", "Превышение бюджета", 3, 4, 12),
    ("R-09", "Срыв сроков", 4, 3, 12),
    ("R-10", "Преподаватели против", 4, 3, 12),
    ("R-11", "Зависимость от вендора", 3, 3, 9),
    ("R-12", "Тормозит в пик", 3, 4, 12),
    ("R-13", "Ошибки прав доступа", 3, 4, 12),
    ("R-14", "Задержка закупок и лицензий", 4, 3, 12),
    ("R-15", "Требования ИБ изменились", 3, 4, 12),
    ("R-16", "Внешний вход (IdP) не работает", 2, 4, 8),
    ("R-17", "Ошибка настроек WAF или сети", 3, 4, 12),
    ("R-18", "Не хватает навыков эксплуатации", 3, 3, 9),
    ("R-19", "Цены выросли", 4, 3, 12),
    ("R-20", "Новые требования законодательства", 2, 4, 8),
]

TOP_RISKS = [
    ("R-03", "Интеграция с деканатом", "16", "обследование и адаптер (3.2), сверка ≥ 99% (3.4)", "> 1% ошибок при сверке", "Архитектор ИС"),
    ("R-01", "Утечка персональных данных", "15", "второй фактор, шифрование, SIEM", "странный доступ или сигнал DLP", "Безопасник"),
    ("R-02", "Несоответствие 152-ФЗ/ФСТЭК", "15", "аудит, модель угроз, средства защиты", "замечания аудита или СБ", "Безопасник"),
    ("R-04", "Потеря данных при переносе", "15", "пробный перенос, контрольные суммы, откат", "расхождение > 0,5%", "Админ БД"),
    ("R-06", "DDoS или шифровальщик", "15", "WAF и DDoS, EDR, неизменяемые копии", "сигнал SIEM или рост трафика", "Безопасник"),
    ("R-08", "Превышение бюджета", "12", "резерв 4,7 млн ₽ (7.1), контрольные точки", "прогноз > 48 млн ₽", "Менеджер проекта"),
]


def s_risks():
    cells = {}
    for rid, name, L, I, score in RISKS:
        cells.setdefault((L, I), []).append((rid, score))
    grid = ['<div class="mx-lbl"></div>']
    for L in range(1, 6):
        grid.append(f'<div class="mx-lbl">{L}</div>')
    for I in range(5, 0, -1):
        grid.append(f'<div class="mx-lbl v">I = {I}</div>')
        for L in range(1, 6):
            items = cells.get((L, I), [])
            cls = ""
            dots = ""
            for rid, score in items:
                if score >= 15:
                    dots += f'<span class="mx-dot">{rid}</span>'
                elif score >= 11:
                    dots += f'<span class="mx-dot md">{rid}</span>'
                else:
                    dots += f'<span class="mx-dot lo">{rid}</span>'
            if any(s >= 15 for _, s in items):
                cls = "hi"
            grid.append(f'<div class="mx-cell {cls}">{dots}</div>')
    grid.append('<div class="mx-lbl"></div>')
    for L in range(1, 6):
        grid.append(f'<div class="mx-lbl">L = {L}</div>')
    matrix = ('<div class="mx-wrap"><div class="mx-ay">Влияние I ↑</div>'
              '<div class="mx-col"><div class="mx-ax">Вероятность L →</div>'
              '<div class="matrix">' + ''.join(grid) + '</div></div></div>')
    rows = ''.join(
        f'<tr><td class="b">{a}</td><td>{b}</td><td class="c"><b>{c}</b></td><td>{m}</td><td>{t}</td><td>{o}</td></tr>'
        for a, b, c, m, t, o in TOP_RISKS)
    tbl = ('<table class="tbl rt"><tr><th style="width:7%">ID</th><th style="width:20%">Риск</th><th style="width:6%">Оценка</th>'
           '<th style="width:27%">Мера (строка бюджета)</th><th style="width:22%">Триггер</th><th>Владелец</th></tr>' + rows + '</table>')
    tail = ('<div class="acc" style="margin-top:7pt">Резерв 4,7 млн ₽ (9,4%) привязан к 20 рискам; пересмотр на CG0–CG9. '
            'R-09: отставание > 2 недель → режем объём W5.</div>')
    return f'<div class="split"><div class="col-l">{matrix}</div><div class="col-r" style="width:456pt">{tbl}{tail}</div></div>'


REQS = [
    ("SR-01", "Локализация ПДн граждан РФ", "Yandex Cloud в России, три зоны", "Безопасник"),
    ("SR-02", "Согласие на обработку ПДн", "модуль согласий в LMS, журнал версий", "Бизнес и ИБ"),
    ("SR-03", "Разграничение доступа, минимальные права", "Keycloak, роли, MFA; проверка раз в квартал", "Специалист ИБ"),
    ("SR-04", "Шифрование при передаче", "TLS 1.2/1.3, КриптоПро ГОСТ TLS", "Тех. архитектор"),
    ("SR-05", "Шифрование при хранении", "KMS, шифрованные диски и копии", "Тех. архитектор"),
    ("SR-06", "Аудит и логирование", "Audit Trails, Monitoring, SIEM; хранение год", "Безопасник"),
    ("SR-07", "Резервное копирование", "Cloud Backup 3-2-1, неизменяемые копии", "Админ БД и DevOps"),
    ("SR-08", "Антивирусная защита", "Kaspersky Endpoint Security на всех узлах", "Безопасник"),
    ("SR-09", "Управление уязвимостями", "сканер уязвимостей, регламент патчей, пентест", "Безопасник"),
    ("SR-10", "Защита от НСД, сетевые экраны", "VPC, правила доступа, WAF, SIEM", "Тех. архитектор"),
    ("SR-11", "Реагирование на инциденты", "SIEM, инструкции, ITSM, дежурство", "Безопасник"),
    ("SR-12", "Обучение и осведомлённость", "программа обучения, фишинг-тесты", "Менеджер и ИБ"),
    ("SR-13", "Управление изменениями", "совет по изменениям, GitOps, CI/CD", "Менеджер и DevOps"),
    ("SR-14", "Физическая безопасность ЦОД", "Yandex Cloud, сертификаты ISO 27001", "Менеджер проекта"),
    ("SR-15", "Управление поставщиками", "SLA, право на аудит, NDA", "Менеджер проекта"),
    ("SR-16", "Непрерывность и восстановление", "несколько зон, план DR, учения", "Тех. архитектор"),
    ("SR-17", "Защита от DDoS и веб-атак", "Smart Web Security, DDoS Protection", "Тех. архитектор"),
    ("SR-18", "Управление секретами", "Vault, External Secrets, KMS", "DevOps"),
    ("SR-19", "Резервирование конфигураций", "Terraform state, Git, копия", "DevOps"),
    ("SR-20", "Соответствие ФСТЭК №17/21", "модель угроз, аудит, отчёт", "Безопасник и технолог"),
]


def s_requirements():
    half = 10
    def half_table(items):
        rows = ''.join(
            f'<tr><td class="b">{a}</td><td>{b}</td><td>{c}</td><td>{d}</td></tr>' for a, b, c, d in items)
        return ('<table class="tbl small"><tr><th style="width:9%">ID</th><th style="width:33%">Требование</th>'
                '<th>Реализация в To-Be</th><th style="width:19%">Владелец</th></tr>' + rows + '</table>')
    tbls = f'<div style="display:flex;gap:10pt">{half_table(REQS[:half])}<div>{half_table(REQS[half:])}</div></div>'
    asm = ('<div class="capband" style="margin-top:9pt">'
           '<div class="bd"><b>Допущения (08_Допущения):</b> 25 000 студентов · 1 800 преподавателей · 500 сотрудников · пик 5 000 · '
           '15–30 млн запросов/мес · Yandex Cloud РФ, 3 зоны · PostgreSQL 16 HA · 99,9% (кейс ≥ 99%) · RPO ≤ 1 ч / RTO ≤ 4 ч · '
           'прайс Yandex Cloud на 05.12.2026 с НДС · ставки 300–350 тыс. ₽/мес · 50 млн ₽ = 33,6 + 11,7 + 4,7</div>'
           '<div class="bd" style="max-width:270pt"><b>Статус:</b> «План» у всех 20 требований; доказательства — на CG6/CG7: акт аудита (5.5), '
           'пентест ×2 (5.6), КриптоПро (5.4), учения DR. Целевой набор расширен до <b>45 требований (SR-01…SR-45)</b>: 20 исходных + 25 новых, '
           'P0 26 / P1 15 / P2 4 (ea-security-requirements.md).</div></div>')
    return tbls + asm


def s_decisions():
    dec = ('<div class="dec">'
           '<div class="d"><div class="dn">РЕШЕНИЕ 1</div><b>Бюджет 50 000 000 ₽ на 36 мес</b>'
           '<span>Создание 33,6 · облако 11,7 · резерв 4,7 млн ₽. 50 строк детализации, проверка лимита — OK. Резерв под 20 рисков.</span></div>'
           '<div class="d"><div class="dn">РЕШЕНИЕ 2</div><b>Старт Wave 1 с M7</b>'
           '<span>Landing zone, IAM/SSO, базовый CI/CD. Владелец — технологический архитектор. Бюджет волны 6,0 млн ₽.</span></div>'
           '<div class="d"><div class="dn">РЕШЕНИЕ 3</div><b>Владельцы данных и совет по изменениям</b>'
           '<span>Phase H, M17–18. Следующий шаг — CG0 через 1 месяц: устав, команда 1,18 FTE, КП на 33,6 млн ₽.</span></div>'
           '</div>')
    tl = ('<div class="timeline">'
          '<div class="tl"><b>CG0 · через 1 мес</b>устав, команда 1,18 FTE, КП на 33,6 млн ₽</div>'
          '<div class="tl"><b>M1–3 · CG1</b>видение и бизнес-архитектура</div>'
          '<div class="tl"><b>M2–8 · CG2</b>архитектуры, решения, план</div>'
          '<div class="tl"><b>M7–10 · W1/CG3</b>landing zone, 6,0 млн ₽</div>'
          '<div class="tl"><b>M9–12 · CG4</b>ядро LMS принято</div>'
          '<div class="tl"><b>M11–14 · CG5</b>интеграция: ≥ 99% сверка</div>'
          '<div class="tl"><b>M13–16 · CG6/7</b>аудит 152-ФЗ и пилот</div>'
          '<div class="tl"><b>M15–18 · CG8/9</b>запуск, DR, передача</div>'
          '</div>')
    thanks = ('<div class="thanks"><div class="th1">Спасибо · Вопросы</div>'
              '<div class="th2">БА — стейкхолдеры и способности · АИС — приложения и интеграции<br>'
              'ТА — инфраструктура и ИБ · PM — roadmap, бюджет, риски<br>'
              '<span class="ph">[ФИО × 4]</span></div></div>')
    return dec + tl + thanks


# ------------------------------------------------------------------ decks

def deck_board():
    n, T = 12, 12
    out = []

    # 1 — титул
    out.append(f'''<div class="slide title-slide">
<div class="tlabel">Совет директоров · Целевая архитектура</div>
<h1 class="ttitle">Единый цифровой контур LMS: 18 месяцев, 50,0 млн ₽, 24 закрытых разрыва</h1>
<div class="tsub">Целевая архитектура и план цифровой трансформации · 27 300 пользователей: 25 000 студентов, 1 800 преподавателей, 500 сотрудников · пик 5 000 · 15–30 млн запросов/мес · 152-ФЗ и ФСТЭК</div>
<div class="chips">
  <div class="chip"><b>50,0 млн ₽</b><span>бюджет на 36 мес</span></div>
  <div class="chip"><b>18 мес</b><span>до эксплуатации</span></div>
  <div class="chip"><b>24 gap</b><span>12 критических</span></div>
  <div class="chip"><b>20 SR</b><span>требований СБ</span></div>
</div>
<div class="ask">Просим: утвердить бюджет 50 000 000 ₽ на 36 мес и старт Wave 1 с M7 · назначить владельцев академических данных и совет по изменениям</div>
<div class="team">
  <div><span>Бизнес-архитектор</span><b>[ФИО]</b></div>
  <div><span>Архитектор ИС (приложений)</span><b>[ФИО]</b></div>
  <div><span>Технологический архитектор</span><b>[ФИО]</b></div>
  <div><span>Менеджер по изменениям (PM)</span><b>[ФИО]</b></div>
</div>
<div class="foot light"><span>Конфиденциально · v1.0 · Источник: ТЗ v1 · 04_Бюджет · 02_Gap-анализ · 06_Требования_СБ · 08_Допущения · 03_Roadmap_TOGAF</span><span>1 / 12</span></div>
</div>''')

    # 2 — As-Is
    out.append(f'''<div class="slide">{slide_head("As-Is: система-остров без единого входа и доказанного 152-ФЗ",
        "Сейчас нет единой цифровой среды: учёт разрознен, интеграции с деканатом нет, ИБ и восстановление не подтверждены.")}
<div class="content"><div class="split"><div class="col-l">{
    bullets([
        "<b>8 бизнес-сервисов в 3 приложениях</b> (LMS-платформа, Api-шлюз, система деканата) — LMS нет как единой точки входа",
        "<b>24 разрыва, из них 12 критических:</b> сеть и СУБД, IAM, шифрование, резервное копирование, SIEM, 152-ФЗ",
        "<b>Три конфликта:</b> студенты ↔ деканат (несовместимость legacy), преподаватели ↔ администрация (сопротивление), руководство ↔ ИТ (50 млн ₽)",
    ])}</div><div class="col-r">{s_asis()}</div></div></div>
{foot("models/as-is/LMS_AsIs.archimate · 02_Gap-анализ · docs/stakeholders-capabilities-swot.pdf · reports/renders/01_context.png (резерв)", "БА", 2, T)}</div>''')

    # 3 — цели и KPI
    out.append(f'''<div class="slide">{slide_head("Цель: 99,9% доступности, 80% MAU и 50,0 млн ₽ — всё измеримо",
        "Три цели и шесть KPI с формулой, источником и периодичностью — успех проверяется, а не декларируется.")}
<div class="content">{s_goals_kpi()}</div>
{foot("docs/stakeholders-capabilities-swot.pdf (стр. 1–2) · 08_Допущения · models/to-be/LMS_ToBe_Technology.archimate (Goal ×3, Constraint ≤ 50 000 000 ₽)", "БА", 3, T)}</div>''')

    # 4 — стейкхолдеры
    out.append(f'''<div class="slide">{slide_head("Шесть групп стейкхолдеров, три конфликта — у каждого свой KPI",
        "Мы не обещаем всем одного: у каждой группы свой измеримый KPI, а три конфликта закрыты договорённостями.")}
<div class="content">{s_stakeholders()}</div>
{foot("docs/stakeholders-capabilities-swot.pdf · 04_Бюджет 6.1–6.3 · 05_Риски R-10 · 02_Gap-анализ G-09 · models/as-is/LMS_AsIs.archimate", "БА", 4, T)}</div>''')

    # 5 — способности
    out.append(f'''<div class="slide">{slide_head("15 способностей в 5 группах: LMS закрывает ядро, деканат остаётся источником истины",
        "Карта способностей показывает, что цифровизируется ядро образовательного процесса, а не весь вуз сразу.")}
<div class="content">{s_capabilities()}</div>
{foot("docs/stakeholders-capabilities-swot.pdf (разд. 3) · docs/osterwalder-canvas.pdf · 01_Целевая_архитектура (A-LMS, A-LEG)", "БА", 5, T)}</div>''')

    # 6 — To-Be приложения
    out.append(f'''<div class="slide">{slide_head("To-Be: LMS на Rails + API Gateway, легаси-деканат за адаптером",
        "Ландшафт сжимается до LMS на Rails, интеграционной платформы и шлюза к деканату — без замены легаси.")}
<div class="content">{s_tobe_apps()}</div>
{foot("reports/renders/01_context.png · 01_Целевая_архитектура (A-LMS 8 000 000, A-INT 3 500 000, A-LEG 0, A-BI) · 02_Gap-анализ G-09 · 04_Бюджет 2.1–2.5, 3.1–3.4", "АИС", 6, T)}</div>''')

    # 7 — To-Be ИБ
    out.append(f'''<div class="slide">{slide_head("To-Be ИБ: 3 зоны доступности, 20 контролей СБ, RPO ≤1 ч и RTO ≤4 ч",
        "Инфраструктура и ИБ спроектированы под 152-ФЗ: данные в РФ, три зоны, единый вход, SIEM и проверяемое восстановление.")}
<div class="content">{s_tobe_infra()}</div>
{foot("reports/renders/02_infrastructure_security.png · 01_Целевая_архитектура (T-CLOUD, T-K8S, T-PG, T-REDIS, T-S3, T-ALB, T-WAF, T-KMS, T-SIEM, T-IDP) · 06_Требования_СБ · 04_Бюджет 4.x, 5.x · 08_Допущения", "ТА", 7, T)}</div>''')

    # 8 — gap
    out.append(f'''<div class="slide">{slide_head("24 разрыва, 12 критических: семь из них задают волны и стоимость",
        "Из 24 разрывов мы показываем семь критических, которые задают последовательность волн и стоимость.")}
<div class="content">{s_gap()}</div>
{foot("02_Gap-анализ (24 строки: 12/9/3) · 03_Roadmap_TOGAF (волны W1–W5) · 05_Риски R-01…R-06", "АИС", 8, T)}</div>''')

    # 9 — roadmap
    out.append(f'''<div class="slide">{slide_head("18 месяцев до эксплуатации: 6 волн и 10 контрольных точек CG0–CG9",
        "Дорожная карта TOGAF ADM укладывает переход в 18 месяцев и 6 волн с измеримыми воротами CG0–CG9.")}
<div class="content s9wrap">{s_roadmap()}</div>
{foot("reports/renders/03_roadmap.png · 03_Roadmap_TOGAF (16 строк, CG0–CG9, итог 50 000 000) · diagrams/roadmap/ToBe_Roadmap.puml", "PM", 9, T)}</div>''')

    # 10 — бюджет
    out.append(f'''<div class="slide">{slide_head("50,0 млн ₽ сходятся до рубля: 33,6 / 11,7 / 4,7 млн",
        "Бюджет 50,0 млн ₽ собран из 50 строк и сходится по направлениям и годам — 13 ₽ на студента в месяц за облако.")}
<div class="content">{s_budget()}</div>
{foot("04_Бюджет (сводка, бюджет по годам, 50 строк, контрольная строка «OK») · 08_Допущения · 07_Источники №7–21 · 03_Roadmap_TOGAF", "PM", 10, T)}</div>''')

    # 11 — риски
    out.append(f'''<div class="slide">{slide_head("Топ-6 рисков: интеграция с деканатом (16) и 152-ФЗ (15) — под контролем",
        "Самые тяжёлые риски — интеграция с деканатом и несоответствие 152-ФЗ — уже имеют владельца, триггер и меры в бюджете.")}
<div class="content">{s_risks()}</div>
{foot("05_Риски (20 рисков) · 04_Бюджет 6.1–6.5, 7.1 · 03_Roadmap_TOGAF CG3–CG9", "ТА", 11, T)}</div>''')

    # 12 — решения
    out.append(f'''<div class="slide">{slide_head("Просим: утвердить 50,0 млн ₽, старт Wave 1 с M7 и контрольные точки",
        "Просим утвердить бюджет 50,0 млн ₽ и старт Wave 1 с месяца 7 с отчётностью на воротах CG0–CG9.")}
<div class="content">{s_decisions()}</div>
{foot("04_Бюджет (итог 50 000 000; 1.1–1.3 = 1,18 FTE; 7.1 резерв) · 03_Roadmap_TOGAF (CG0–CG9, Wave 1 6 000 000, Phase H 1 000 000) · 05_Риски R-08, R-09", "PM", 12, T)}</div>''')

    return wrap(out, "EA Board Deck LMS v1.0")


def deck_kt1():
    T = 3
    out = []
    out.append(f'''<div class="slide">{slide_head("Шесть групп стейкхолдеров: у каждой свой KPI и свой конфликт",
        "Успех КТ-1 — не список заинтересованных лиц, а шесть измеримых KPI и три конфликта, у которых есть способ разрешения.")}
<div class="content">{s_stakeholders()}</div>
{foot("docs/stakeholders-capabilities-swot.pdf (стр. 1–2) · 05_Риски R-10 · 02_Gap-анализ G-09 · models/as-is/LMS_AsIs.archimate", "БА", 1, T)}</div>''')

    out.append(f'''<div class="slide">{slide_head("15 способностей в 5 группах: цифровизируем ядро, а не весь вуз",
        "Карта способностей очерчивает границу проекта: LMS закрывает ядро образовательного процесса, деканат остаётся источником академических истин.")}
<div class="content">{s_capabilities()}</div>
{foot("docs/stakeholders-capabilities-swot.pdf (разд. 3, 1.1–5.3) · docs/osterwalder-canvas.pdf · models/as-is/LMS_AsIs.archimate (BusinessFunction ×10, BusinessProcess ×6)", "БА", 2, T)}</div>''')

    q = [
        ("S", "Сильные стороны", "#548235", ["Единое приложение для студентов", "Интеграция курсов и расписания", "Снижение рутины преподавателей", "Масштабируемость через облако"]),
        ("W", "Слабые стороны", "#BF8F00", ["Зависимость от данных деканата (legacy)", "Сложность миграции данных", "Преподаватели настроены скептично к системе"]),
        ("O", "Возможности", "#2E75B6", ["Рост NPS со стороны ключевых потребителей", "Дополнительное профессиональное образование с партнёрами", "Аналитика на единых данных", "Рост цифровой зрелости"]),
        ("T", "Угрозы", "#C00000", ["Саботаж преподавателей", "Провал интеграции со старой системой", "Утечка персональных данных"]),
    ]
    quads = ''.join(
        f'<div class="q" style="border-top-color:{col}"><div class="qh"><b>{l}</b><span>{name}</span></div><ul>'
        + ''.join(f'<li>{it}</li>' for it in items) + '</ul></div>'
        for l, name, col, items in q)
    strategies = [
        ("S → O", "использовать академические данные как основу цифрового контура — после проверки их качества и доступности", "G-09 · W3"),
        ("W → O", "запускать LMS с ключевых учебных сценариев; решение об интеграции — после обследования legacy", "W2 · M9–12"),
        ("S → T", "определить владельцев данных, правила сверки, резервное копирование и критерии приёмки", "R-01/R-02/R-04 · CG3–5"),
        ("W → T", "внедрять поэтапно: пилот, обучение преподавателей, контроль бюджета, план отката миграции", "W4 · 4,7 млн ₽"),
    ]
    strat = ''.join(
        f'<div class="st"><div class="sth"><b>{a}</b><span>{link}</span></div><div class="stt">{t}</div></div>'
        for a, t, link in strategies)
    swot = (f'<div class="swot">{quads}</div>'
            f'<div class="strats">{strat}</div>')
    out.append(f'''<div class="slide">{slide_head("SWOT: сильная сторона — единое приложение, главная угроза — интеграция и данные",
        "SWOT нужен не для списка, а для четырёх стратегий: S→O, W→O, S→T, W→T, каждая из которых превращается в мероприятие дорожной карты.")}
<div class="content">{swot}</div>
{foot("docs/stakeholders-capabilities-swot.pdf (стр. 4) · 05_Риски · 03_Roadmap_TOGAF · 04_Бюджет 6.1–6.3", "БА", 3, T)}</div>''')
    return wrap(out, "EA KT1 LMS")


def deck_kt2():
    T = 7
    out = []
    out.append(f'''<div class="slide">{slide_head("To-Be: LMS на Rails + API Gateway, легаси-деканат за адаптером",
        "Ландшафт приложений сжимается до LMS на Rails, интеграционной платформы и шлюза к деканату — без замены легаси.")}
<div class="content">{s_tobe_apps()}</div>
{foot("reports/renders/01_context.png · 01_Целевая_архитектура (A-LMS, A-INT, A-LEG, A-BI) · 02_Gap-анализ G-09 · 04_Бюджет 2.1–2.5, 3.1–3.4 · models/to-be/LMS_ToBe_Technology.archimate", "АИС", 1, T)}</div>''')

    out.append(f'''<div class="slide">{slide_head("To-Be ИБ: 3 зоны доступности, 20 контролей, RPO ≤1 ч и RTO ≤4 ч",
        "Инфраструктура спроектирована под 152-ФЗ и доступность 99,9%: три зоны, отказоустойчивые managed-сервисы, проверяемое восстановление.")}
<div class="content">{s_tobe_infra()}</div>
{foot("reports/renders/02_infrastructure_security.png · 01_Целевая_архитектура (T-*) · 06_Требования_СБ · 08_Допущения · 04_Бюджет 4.1–4.22, 5.1–5.9", "ТА", 2, T)}</div>''')

    out.append(f'''<div class="slide">{slide_head("24 разрыва: 12 критических, 9 высоких, 3 средних — топ-7 задаёт волны",
        "Gap-анализ связывает As-Is и To-Be в 24 строки, где у каждого разрыва есть владелец, критерий приёмки, фаза и волна.")}
<div class="content">{s_gap(full=True)}</div>
{foot("02_Gap-анализ (24 строки × 12 колонок) · 03_Roadmap_TOGAF · 05_Риски R-01…R-06", "АИС", 3, T)}</div>''')

    out.append(f'''<div class="slide">{slide_head("18 месяцев до эксплуатации: 6 волн, 10 ворот CG0–CG9",
        "Дорожная карта по TOGAF ADM раскладывает переход на фазы A–H, шесть волн и десять контрольных точек с бюджетом и владельцем на каждом шаге.")}
<div class="content s9wrap">{s_roadmap()}</div>
{foot("reports/renders/03_roadmap.png · 03_Roadmap_TOGAF (16 строк: ADM, волна, начало/конец, зависимости, результаты, CG, владелец, бюджет) · diagrams/roadmap/ToBe_Roadmap.puml", "PM", 4, T)}</div>''')

    out.append(f'''<div class="slide">{slide_head("50,0 млн ₽ сходятся до рубля: 33,6 создание · 11,7 облако · 4,7 резерв",
        "Бюджет собран из 50 строк, сходится по семи направлениям и трём годам и проверен контрольным лимитом 50 000 000 ₽.")}
<div class="content">{s_budget()}</div>
{foot("04_Бюджет (сводка, бюджет по годам, 50 строк 1.1–7.1, контрольная строка) · 08_Допущения · 07_Источники №7–21 · 03_Roadmap_TOGAF", "PM", 5, T)}</div>''')

    out.append(f'''<div class="slide">{slide_head("Требования СБ: 20 требований с доказательствами — статус «План», проверка на CG6/CG7",
        "Каждое из 20 требований безопасности имеет источник, меру, реализацию в To-Be, доказательство и владельца — соответствие 152-ФЗ проверяется, а не декларируется.")}
<div class="content">{s_requirements()}</div>
{foot("06_Требования_СБ (20 строк: ID, требование, источник, мера, реализация, доказательство, владелец, статус) · 08_Допущения · 01_Целевая_архитектура", "ТА", 6, T)}</div>''')

    out.append(f'''<div class="slide">{slide_head("Риски: 20 рисков, топ-5 — данные и безопасность; резерв 4,7 млн ₽ привязан к триггерам",
        "Реестр из 20 рисков управляем: у каждого есть оценка, владелец, триггер и мера, а под высокие риски выделен резерв 4,7 млн ₽.")}
<div class="content">{s_risks()}</div>
{foot("05_Риски (20 рисков × 14 колонок) · 04_Бюджет 6.1–6.5, 7.1 · 03_Roadmap_TOGAF CG3–CG9", "PM", 7, T)}</div>''')
    return wrap(out, "EA KT2 LMS")


# ------------------------------------------------------------------ build

EXTRA_CSS = r"""
.q{border-top:3pt solid #1F3864;background:#F4F7FC;padding:7pt 9pt;min-width:0}
.quads{display:grid;grid-template-columns:1fr 1fr;gap:8pt}
.swot{display:grid;grid-template-columns:1fr 1fr;gap:8pt}
.q .qh{display:flex;align-items:baseline;gap:6pt;margin-bottom:4pt}
.q .qh b{font-size:17pt;line-height:1}
.q .qh span{font-size:9.2pt;font-weight:700;color:#1F3864;text-transform:uppercase;letter-spacing:.2pt}
.q ul{margin:0;padding-left:12pt;font-size:9pt;line-height:1.28}
.q ul li{margin-bottom:2.5pt}
.q ul li::marker{color:#2E75B6}
.strats{display:flex;gap:8pt;margin-top:9pt}
.st{flex:1;border-left:3pt solid #2E75B6;background:#fff;border-top:0.5pt solid #D9E2F3;border-right:0.5pt solid #D9E2F3;border-bottom:0.5pt solid #D9E2F3;padding:6pt 8pt;min-width:0}
.sth{display:flex;justify-content:space-between;align-items:center;gap:4pt}
.sth b{font-size:12pt;color:#1F3864;line-height:1.1;white-space:nowrap}
.sth span{font-size:8.6pt;font-weight:700;color:#1F3864;background:#D9E2F3;border:0.5pt solid #8FAADC;padding:1.5pt 5pt;line-height:1.15;white-space:nowrap}
.stt{font-size:8.8pt;line-height:1.25;margin-top:4pt;color:#1A1A1A}
"""


def _inject_extra_css(html):
    return html.replace("</style>", EXTRA_CSS + "</style>")


def write_decks():
    files = {
        "board": (deck_board(), "EA_Board_Deck_LMS_v1.0"),
        "kt1": (deck_kt1(), "EA_KT1_LMS"),
        "kt2": (deck_kt2(), "EA_KT2_LMS"),
    }
    paths = {}
    for key, (html, name) in files.items():
        html = _inject_extra_css(html)
        hp = os.path.join(OUT, f"{key}.html")
        with open(hp, "w", encoding="utf-8") as f:
            f.write(html)
        paths[key] = (hp, os.path.join(DECK_DIR, name + ".pdf"))
    return paths


def chrom_bin():
    for c in CHROME_CANDIDATES:
        from shutil import which
        if which(c):
            return which(c)
    raise SystemExit("chromium not found")


def to_pdf(html_path, pdf_path):
    cmd = [chrom_bin(), "--headless", "--disable-gpu", "--no-sandbox", "--no-pdf-header-footer",
           f"--print-to-pdf={pdf_path}", "file://" + html_path]
    r = subprocess.run(cmd, capture_output=True, text=True)
    err = [l for l in r.stderr.splitlines() if "DBus" not in l and "dbus" not in l]
    if r.returncode != 0 or not os.path.exists(pdf_path):
        raise SystemExit("chromium failed: " + "\n".join(err[-10:]))
    return pdf_path


def overflow_check(html_path):
    cmd = [chrom_bin(), "--headless", "--disable-gpu", "--no-sandbox", "--virtual-time-budget=3000",
           "--dump-dom", "file://" + html_path + "?check=1"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    dom = r.stdout
    import re
    m = re.search(r"RESULT (\[.*?\])", dom, re.S)
    if not m:
        return None
    return json.loads(m.group(1))


def main():
    paths = write_decks()
    only_check = "--check" in sys.argv
    for key, (hp, pdf) in paths.items():
        issues = overflow_check(hp)
        print(f"[{key}] overflow issues: {0 if issues is None else len(issues)}")
        if issues:
            for it in issues[:12]:
                print("   ", it)
        if not only_check:
            to_pdf(hp, pdf)
            print(f"[{key}] wrote {pdf}")


if __name__ == "__main__":
    main()
