# `docs/_src` — исходники сборки PDF КТ-1

Здесь лежат текстовые исходники и скрипт, из которых пересобираются два PDF КТ-1:

| Исходник | Куда собирается |
|---|---|
| `stakeholders-capabilities-swot.md` | `docs/stakeholders-capabilities-swot.pdf` (A4, 4 раздела) |
| `osterwalder-canvas.md` | `docs/osterwalder-canvas.pdf` (A4 landscape, канва 9 блоков) |
| `md2html.py` | markdown → печатный HTML + CSS (`@page` A4, колонтитулы, нумерация страниц «стр. N из M») |
| `build_pdfs.py` | HTML → PDF через `chromium --headless --print-to-pdf` (вектор, текстовый слой) |

## Пересборка

```bash
python3 docs/_src/build_pdfs.py
```

Требуется `chromium` в `PATH`. HTML-промежутки пишутся в `/tmp/pi/ea-upgrade/artifacts/html/`.
PDF получаются векторными (Skia/PDF), без растровых изображений; `pdftotext` извлекает текст,
`pdffonts` показывает встроенные шрифты DejaVu Sans.

## Проверка после сборки

```bash
PD=/nix/store/8nq7xd4vpcw55r98n2ig6r1rfpipqwnq-poppler-utils-26.06.0/bin
$PD/pdfinfo  docs/stakeholders-capabilities-swot.pdf | grep -E 'Pages|Page size'
$PD/pdfimages -list docs/osterwalder-canvas.pdf      # пусто → растра нет
$PD/pdftotext -layout docs/stakeholders-capabilities-swot.pdf - | head
$PD/pdftotext -layout docs/osterwalder-canvas.pdf - | head
```

## Что внутри исходников

- **Раздел 1** — стейкхолдеры и KPI: 12 групп + строка «вне охвата 36 мес», конфликты интересов
  (6 пар), единые согласованные target-значения (доступность 99,9 % — цель, 99 % — порог кейса;
  MAU ≥ 80 % к M18 / ≥ 60 % на пилоте; ≥ 85 % курсов; ≥ 99 % сверка, критичные поля 100 %;
  TCO 36 мес ≤ 50 000 000 ₽, порог 48 000 000 ₽), памятка на защиту.
- **Раздел 2** — методика расчёта показателей: определения и знаменатели, сводная таблица
  «KPI → формула → источник → периодичность → baseline → target», что «требует замера» до пилота,
  сквозные пороги и предохранители.
- **Раздел 3** — карта бизнес-способностей: 9 доменов (C1–C9), владельцы, зрелость As-Is → To-Be
  (шкала 1–5), KPI-коды K1–K8, этап roadmap, трассировка старой карты (5 доменов) → новой,
  связь с моделью Archi, Value Streams и Course of Action.
- **Раздел 4** — PESTEL (29 факторов со статусами «норма» / «требует проверки»), SWOT
  (S7 / W8 / O6 / T8), матрица стратегий, что убрано из SWOT прежней редакции.
- **Канва** — 9 блоков Остервальдера (≤ 7 пунктов в каждом), суммы 50 / 33,6 / 11,7 / 4,7 млн ₽ в
  издержках и финансировании, подзаголовок «To-Be · 36 мес · ≤ 50 млн ₽».

Цифры берутся из `reports/kt2-gap-roadmap-budget.xlsx` (листы 01–08), моделей
`models/*/LMS_*.archimate` и ТЗ v1; пометки «требует проверки» / «требует замера» сохранены.
