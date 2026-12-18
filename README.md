# LMS Software Architect

Учебный архитектурный проект для LMS университета (дисциплина «Архитектура
предприятия», ТЗ v1 — `docs/Методические указания к ТДЗ v1.pdf`): анализ As-Is
(КТ1), целевая архитектура To-Be (КТ2), gap-анализ, дорожная карта TOGAF ADM,
бюджет, риски, требования СБ и финальная презентация для Совета директоров.

## Структура репозитория

```text
.
├── README.md
├── LICENSE
├── .gitignore
├── docs/                          # аналитика КТ1 + решения
│   ├── Методические указания к ТДЗ v1.pdf
│   ├── stakeholders-capabilities-swot.pdf   # стейкхолдеры, KPI, способности, SWOT/PESTEL
│   ├── osterwalder-canvas.pdf               # канва Остервальдера (вектор, текстовый слой)
│   ├── adr/                                 # 12 ADR (0001…0012) + README
│   ├── traceability.md                      # требование → решение/ADR → элемент → бюджет
│   ├── qa-bank.md                           # вопросы CFO/СБ/HR с ответами
│   ├── threat-model.md                      # модель угроз (STRIDE, кратко)
│   ├── _src/                                # исходники генерации PDF (md → html → chromium)
│   └── archive/                             # устаревшая КТ-1 книга (12 мес) + пояснение
├── models/                        # модели ArchiMate 5.0 (открывать в Archi)
│   ├── as-is/LMS_AsIs.archimate
│   └── to-be/LMS_ToBe_Technology.archimate
├── diagrams/                      # PlantUML-исходники и их рендеры (.svg/.png рядом)
│   ├── roadmap/ToBe_Roadmap.puml (+ ToBe_Roadmap_5phases.puml)
│   ├── deployment/ToBe_Deployment.puml (+ ToBe_Deployment_Slide.puml)
│   ├── security-zones/ToBe_Security_Zones.puml (+ _Slide.puml)
│   ├── c4/ToBe_C4_Context.puml, ToBe_C4_Container.puml
│   └── apps/ToBe_App_Integration.puml
├── reports/                       # итоговые материалы КТ2 и финал
│   ├── kt2-gap-roadmap-budget.xlsx          # 13 листов, 1975 формул
│   ├── board-deck/                          # финальная колода + разрезы КТ1/КТ2 + Q&A
│   ├── Archimate_Views.pdf                  # экспорт вью из Archi (см. «Как работать»)
│   └── renders/*.png                        # PNG-экспорты вью (01_context, 02_infrastructure_security, 03_roadmap)
└── scripts/
    └── render-diagrams.sh          # пересборка SVG/PNG из .puml (+ --check/--out/--quiet)
```

## Артефакты

| Файл | Что внутри |
| --- | --- |
| `docs/stakeholders-capabilities-swot.pdf` | 18 стр., вектор: 12 групп стейкхолдеров, KPI с формулами и target, карта способностей 9 доменов, SWOT (S7/W8/O6/T8), PESTEL (29 факторов) |
| `docs/osterwalder-canvas.pdf` | Канва Остервальдера (9 блоков, «Потоки финансирования», 50/33,6/11,7/4,7 млн ₽) |
| `docs/adr/` | ADR-0001…0012: облако, K8s, PostgreSQL HA, Valkey, Keycloak, legacy-деканат через API Gateway, своя LMS на Rails (Canvas — референс, AGPL-3.0 учтён), MaxPatrol, Vault, ГОСТ TLS, периметр, IaC |
| `docs/traceability.md` | Трассировка «цель/требование → решение → элемент ArchiMate → строка бюджета» |
| `docs/archive/gap-roadmap-budget-risks.KT1-archive.xlsx` | Историческая версия КТ-1 (12 мес, 49,1 млн) — не использовать для КТ-2 |
| `models/as-is/LMS_AsIs.archimate` | As-Is, ArchiMate 5.0: бизнес+приложения+Strategy (Capability/ValueStream/CourseOfAction), 129 элементов, 181 связь |
| `models/to-be/LMS_ToBe_Technology.archimate` | To-Be, ArchiMate 5.0: все слои + Strategy + WorkPackage/Deliverable/Plateau, 266 элементов, 416 связей |
| `diagrams/*/*.puml` | Схемы To-Be: Roadmap (M0–M36, CG0..CG9), Deployment (зоны A/B/D, K8s, PG HA, S3, WAF/CDN, bastion, SIEM), Security Zones (6 зон, ПДн, ГОСТ TLS), C4 Context/Container, интеграции. Декомпозиция: главная схема — только суть (элементы и связи), детали — в подсхемах-приложениях (`*_Trust`, `*_Flows`, `*_Network`, `*_DR`, `*_Sync`, `*_Async`), слайд-версии — `*_Slide` / `*_5phases`; `note`/`legend` и мелкие пояснительные строки в рендеримом тексте не используются |
| `diagrams/*/*.{svg,png}` | Рендеры (генерируются скриптом; слайд-версии помечены `' intent: slide`) |
| `reports/kt2-gap-roadmap-budget.xlsx` | Листы: `01_Целевая_архитектура`, `02_Gap-анализ` (G-01…G-28), `03_Roadmap_TOGAF`, `03a_Аллокация_03_04`, `04_Бюджет`, `05_Риски` (с денежным резервом), `05b_Шкалы`, `06_Требования_СБ` (SR-01…SR-45, 11 колонок), `07_Источники`, `08_Допущения`, `09_ПЕРТ`, `10_Сверка_01_04`, `11_Штат_и_эксплуатация` |
| `reports/board-deck/EA_Board_Deck_LMS_v1.0.pdf` | Финальная колода для Совета директоров: 12 слайдов, 16:9, векторный текст |
| `reports/board-deck/EA_KT1_LMS.pdf` / `EA_KT2_LMS.pdf` | Разрезы для контрольных точек: 3 слайда (5–7 мин) / 7 слайдов (7–10 мин) |
| `reports/board-deck/speaker-notes.md`, `qa-bank.md` | Заметки на 300 с + 33 вопроса CFO/СБ/HR с ответами и опорой на файлы |
| `reports/Archimate_Views.pdf`, `reports/renders/*.png` | Экспорт вью из Archi (обновляется вручную в Archi — см. ниже) |

## Согласованные значения (единый источник правды)

| Показатель | Значение | Где зафиксировано |
| --- | --- | --- |
| Доступность LMS | цель **99,9 %** (≤ 43,2 мин/мес), порог **99 %** | `01`/`08`/Goal модели, PDF §1–2, колода |
| MAU студентов | **≥ 80 %** (пилот ≥ 60 %) | PDF §1–2, `08_Допущения` |
| Охват курсов в LMS | **≥ 85 %** | там же |
| Корректность сверки с деканатом | **≥ 99 %** (критичные поля 100 %) | `02_Gap-анализ` (G-09), `06` SR, PDF |
| Бюджет проекта | **50 000 000 ₽ / 36 мес**: создание 33,6 + эксплуатация 11,7 + резерв 4,7 млн | `03`, `04`, `08_Допущения`, колода |
| Порог бюджета | 48 000 000 ₽ | `08_Допущения` |
| Доля ИБ | 7,5 млн ₽ прямые статьи (15 %) + облачные ИБ-сервисы ≈ 4,45 млн = **11,95 млн ₽ (23,9 % TCO)** | `04_Бюджет`, `08_Допущения` |
| Годовой расклад | считается формулами от дат `03_Roadmap_TOGAF` (лист `03a_Аллокация_03_04`) | `04_Бюджет` |
| Штат эксплуатации | 4,75 FTE, полная стоимость ≈ 11,29 млн ₽/год (рыночные оклады — оценка) → **дефицит ≈ 7,42 млн ₽/год** к run-rate 7,77 млн | `11_Штат_и_эксплуатация`, `08_Допущения` |
| Canvas LMS | референс; лицензия **AGPL-3.0**, код не копируется | ADR-0007, `08_Допущения` |

## Как работать

- **ArchiMate-модели**: открыть `.archimate` в [Archi](https://www.archimatetool.com/)
  (формат ArchiMate 5.0). Связи добавлены в модель; **раскладку новых связей по вью и
  пересборку `reports/Archimate_Views.pdf` / `reports/renders/*.png` нужно выполнить в Archi
  вручную** (Ctrl+A на вью → Arrange → Auto-layout), затем `File → Export`.
- **Таблицы**: `.xlsx` — LibreOffice Calc / Excel / WPS. После правок бюджетов запускать
  проверку сходимости:
  `python3 /tmp/pi/ea-upgrade/artifacts/validate_workbook.py reports/kt2-gap-roadmap-budget.xlsx`
  (ожидаемо `FAIL=0`; WARN — см. отчёт). Копия валидатора: `docs/_src/validate_workbook.py`.
- **Диаграммы**: править `.puml`, затем пересобрать рендеры:

```bash
./scripts/render-diagrams.sh            # .svg/.png рядом с .puml
./scripts/render-diagrams.sh --check     # проверить, что рендеры совпадают с исходниками
./scripts/render-diagrams.sh --out DIR   # собрать в отдельный каталог, не трогая репозиторий
```

Скрипт требует `plantuml` в `PATH` и проверяет читаемость: диаграммы с пометкой
`' intent: slide` должны быть ≤ 1350×760 px и давать ≥ 9 pt при вставке в слайд 16:9.
- **Колода**: пересобрать из исходников `python3 reports/board-deck/src/gen_deck.py`
  (HTML → PDF через `chromium --headless --print-to-pdf`), проверить `src/verify.py`.
- **PDF КТ-1**: исходники `docs/_src/*.md`, сборка `docs/_src/build_pdfs.py`.

## Соответствие прежним путям

| Было | Стало |
| --- | --- |
| `Gap-анализ, roadmap, бюджет, риски.xlsx` | `docs/archive/gap-roadmap-budget-risks.KT1-archive.xlsx` |
| `Канва Остервальдера.pdf` | `docs/osterwalder-canvas.pdf` |
| `Стейкхолдеры, способности, Swot.pdf` | `docs/stakeholders-capabilities-swot.pdf` |
| `LMS_AsIs.archimate` | `models/as-is/LMS_AsIs.archimate` |
| `KT2/KT2_ToBe_Gap_Roadmap_Budget.xlsx` | `reports/kt2-gap-roadmap-budget.xlsx` |
| `KT2/LMS_ToBe_Technology.archimate` | `models/to-be/LMS_ToBe_Technology.archimate` |
| `KT2/renders/Archimate_Views.pdf` | `reports/Archimate_Views.pdf` |
| `KT2/renders/*.png` | `reports/renders/*.png` |
| `KT2/diagrams/ToBe_Deployment.*` | `diagrams/deployment/ToBe_Deployment.*` |
| `KT2/diagrams/ToBe_Roadmap.*` | `diagrams/roadmap/ToBe_Roadmap.*` |
| `KT2/diagrams/ToBe_Security_Zones.*` | `diagrams/security-zones/ToBe_Security_Zones.*` |

## Что нужно подтвердить у заказчика (допущения, требующие данных)

- Численность контингента (N = 25 000 студентов / 1 800 преподавателей / 500 сотрудников)
  от неё зависит «≈ 2 000 ₽ на студента за 36 мес».
- Рыночные оклады штата (лист `11_Штат_и_эксплуатация`) и страховые взносы 30,2 %.
- Тарифы/лицензии и КП по 20+ строкам детализации бюджета, помеченным «оценка».
- Класс ИСПДн и подтверждение мер СБ; вопрос DLP/HSM/КриптоПро.
- Объём и SLA legacy-деканата.
