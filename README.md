# LMS Software Architect

Учебный архитектурный проект для LMS: анализ As-Is (КТ1), целевая
архитектура To-Be (КТ2), gap-анализ, дорожная карта, бюджет и риски.

## Структура репозитория

```text
.
├── README.md
├── LICENSE
├── .gitignore
├── docs/                        # аналитические материалы КТ1
│   ├── stakeholders-capabilities-swot.pdf
│   ├── osterwalder-canvas.pdf
│   └── gap-roadmap-budget-risks.xlsx
├── models/                      # модели ArchiMate (открывать в Archi)
│   ├── as-is/LMS_AsIs.archimate
│   └── to-be/LMS_ToBe_Technology.archimate
├── diagrams/                    # PlantUML-исходники и их рендеры
│   ├── deployment/ToBe_Deployment.{puml,svg,png}
│   ├── roadmap/ToBe_Roadmap.{puml,svg,png}
│   └── security-zones/ToBe_Security_Zones.{puml,svg,png}
├── reports/                     # итоговые материалы КТ2
│   ├── kt2-gap-roadmap-budget.xlsx
│   ├── Archimate_Views.pdf
│   └── renders/                 # PNG-экспорты ArchiMate-вью
└── scripts/
    └── render-diagrams.sh       # пересборка SVG/PNG из .puml
```

## Артефакты

| Файл | Что внутри |
| --- | --- |
| `docs/stakeholders-capabilities-swot.pdf` | Стейкхолдеры, способности, SWOT |
| `docs/osterwalder-canvas.pdf` | Канва Остервальдера |
| `docs/gap-roadmap-budget-risks.xlsx` | Gap-анализ, roadmap, бюджет, риски (КТ1) |
| `models/as-is/LMS_AsIs.archimate` | Модель As-Is, ArchiMate 5.0 |
| `models/to-be/LMS_ToBe_Technology.archimate` | Целевая модель To-Be, ArchiMate 5.0 |
| `diagrams/*/*.puml` | Исходники схем To-Be (PlantUML) |
| `diagrams/*/*.{svg,png}` | Рендеры схем (генерируются скриптом) |
| `reports/kt2-gap-roadmap-budget.xlsx` | Листы: `01_Целевая_архитектура`, `02_Gap-анализ`, `03_Roadmap_TOGAF`, `04_Бюджет`, `05_Риски`, `06_Требования_СБ`, `07_Источники`, `08_Допущения` |
| `reports/Archimate_Views.pdf` | Все ArchiMate-вью одним PDF |
| `reports/renders/*.png` | PNG-экспорты вью: `01_context`, `02_infrastructure_security`, `03_roadmap` |

## Соответствие прежним путям

| Было | Стало |
| --- | --- |
| `Gap-анализ, roadmap, бюджет, риски.xlsx` | `docs/gap-roadmap-budget-risks.xlsx` |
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

## Как работать

- **ArchiMate-модели**: открыть `.archimate` в [Archi](https://www.archimatetool.com/)
  (формат ArchiMate 5.0).
- **Таблицы**: `.xlsx` — LibreOffice Calc / Excel / WPS.
- **Диаграммы**: править `.puml`, затем пересобрать рендеры:

```bash
./scripts/render-diagrams.sh
```

Скрипт требует `plantuml` в `PATH` и кладёт `.svg` и `.png` рядом с
исходником.
