# Архитектурные решения (ADR) — LMS университета

**Проект:** целевая архитектура и план цифровой трансформации LMS университета (ТЗ v1).
**Дата:** 17.12.2026. **Горизонт:** 36 мес (M1–M36), рамка бюджета ≤ 50 млн ₽.

Набор из **12 архитектурных решений** (ADR-0001 … ADR-0012), по одному файлу на решение.
Формат — MADR-лайт: **Status / Context / Drivers / Options / Decision / Consequences /
Verification / Traces**. Статус всех ADR — **Proposed**: это реконструкция решений, которые уже
де-факто заложены в `reports/kt2-gap-roadmap-budget.xlsx` (листы 01_Целевая_архитектура,
04_Бюджет, 03_Roadmap_TOGAF), в модели `models/to-be/LMS_ToBe_Technology.archimate` и
`diagrams/*`; тексты утверждаются на архитектурном совете / защите.

Обозначения: `01`/`02`/`03`/`04`/`05`/`06`/`08` — листы книги `reports/kt2-gap-roadmap-budget.xlsx`;
`id` — элементы модели `models/to-be/LMS_ToBe_Technology.archimate`; WP — пакет работ; R-xx — риск из
`05_Риски`; G-xx — гэп из `02_Gap-анализ`; SR-xx — требование из `06_Требования_СБ`.

## Список ADR

| # | Файл | Решение |
|---|---|---|
| 0001 | [0001-cloud-provider-yandex-cloud.md](0001-cloud-provider-yandex-cloud.md) | Один облачный провайдер (Yandex Cloud, ru-central1, 3 AZ), не on-prem и не гибрид |
| 0002 | [0002-managed-kubernetes-platform.md](0002-managed-kubernetes-platform.md) | Managed Kubernetes как платформа запуска LMS и интеграции |
| 0003 | [0003-managed-postgresql-16-ha.md](0003-managed-postgresql-16-ha.md) | Managed PostgreSQL 16 (HA) как БД LMS и академических данных |
| 0004 | [0004-managed-valkey-cache.md](0004-managed-valkey-cache.md) | Managed Valkey (HA) как кэш и хранилище сессий |
| 0005 | [0005-keycloak-idp-oidc-mfa-rbac.md](0005-keycloak-idp-oidc-mfa-rbac.md) | Keycloak как единый IdP (OIDC/SAML, MFA, RBAC) |
| 0006 | [0006-legacy-dekanat-api-gateway.md](0006-legacy-dekanat-api-gateway.md) | Интеграция с legacy-деканатом через API Gateway; деканат остаётся источником академических записей |
| 0007 | [0007-own-lms-rails-canvas-reference.md](0007-own-lms-rails-canvas-reference.md) | Собственная LMS на Ruby on Rails; Canvas LMS — только референс (не форк) |
| 0008 | [0008-maxpatrol-siem-vm-security-contour.md](0008-maxpatrol-siem-vm-security-contour.md) | MaxPatrol SIEM + MaxPatrol VM как сертифицированный контур ИБ-мониторинга |
| 0009 | [0009-vault-external-secrets.md](0009-vault-external-secrets.md) | Vault + External Secrets Operator для секретов |
| 0010 | [0010-tls-gost-kms.md](0010-tls-gost-kms.md) | TLS 1.2/1.3 на периметре + ГОСТ TLS (КриптоПро) на внешних каналах + KMS |
| 0011 | [0011-perimeter-waf-ddos-alb-cdn.md](0011-perimeter-waf-ddos-alb-cdn.md) | Периметр — Smart Web Security + DDoS Protection + ALB + Cloud CDN |
| 0012 | [0012-iac-terraform-gitlab-ci-gitops.md](0012-iac-terraform-gitlab-ci-gitops.md) | IaC (Terraform) + GitLab CI, состояние в S3, Helm/GitOps |

## Индекс решений (решение → модель → 01 → 04 → WP → риски)

| ADR | Решение | Модель (id) | 01 | 04 | WP | Риски |
|---|---|---|---|---|---|---|
| 0001 | Один облачный провайдер: Yandex Cloud, ru-central1, 3 AZ | Node `id-4caa…`, зоны `…0999/…ff2c/…bd28` | T-CLOUD | 4.1–4.22 | WP1 | R-05, R-11, R-19 |
| 0002 | Managed Kubernetes (prod 5×8/32) | Node `id-5c2e…`, SS `id-a9d6…` | T-K8S | 4.1–4.4 | WP1, WP3 | R-12, R-18 |
| 0003 | Managed PostgreSQL 16 HA + PITR | Node `id-d33e…`, SS `id-08f1…` | T-PG | 4.5–4.6 | WP2 | R-04, R-05 |
| 0004 | Managed Valkey HA | Node `id-9345…`, SS `id-241a…` | T-REDIS | 4.7–4.8 | WP2 | R-16 |
| 0005 | Keycloak (self-hosted IdP, OIDC/SAML, MFA, RBAC) | Node `id-45ab…`, SS `id-ad17…` | T-IDP | 4.21 (внутри) | WP2 | R-13, R-16 |
| 0006 | Интеграция с деканатом через API Gateway; деканат — источник академических записей | AC `id-c063…`, `id-148e…` | A-INT, A-LEG | 3.1–3.4 | WP4, WP5 | R-03, R-04 |
| 0007 | Своя LMS на Ruby on Rails; Canvas LMS — только референс (не форк) | AC `id-3ae7…`, SS `id-3997…` | A-LMS | 2.1–2.5 | WP3 | R-09, R-10 |
| 0008 | MaxPatrol SIEM + MaxPatrol VM (сертифицированный контур ИБ) | Node `id-9bf5…`, `id-0e47…` | T-SIEM, T-SCAN | 5.1, 5.2, 5.7, 4.21 | WP6 | R-02, R-06 |
| 0009 | Vault + External Secrets Operator для секретов | Node `id-7f85…`, SS `id-60e3…` | T-VAULT (0 ₽) | нет строки | WP6 | R-13 |
| 0010 | TLS 1.2/1.3 на периметре + ГОСТ TLS (КриптоПро) на внешних каналах + KMS | Node `id-b4d8…`, IF `id-15a5…`, `id-9774…` | T-KMS | 4.17, 5.4 | WP6 | R-02 |
| 0011 | Периметр: Smart Web Security + DDoS Protection + ALB + CDN | Node `id-88ed…`, `id-478b…`, `id-a381…`, `id-b238…` | T-WAF, T-DDOS, T-ALB, T-CDN | 4.10–4.13 | WP1 | R-06, R-17 |
| 0012 | IaC (Terraform) + GitLab CI, состояние в S3, Helm/GitOps | Node `id-1015…`, TP `id-675d…`, Artifact `id-5597…` | T-CICD, T-REGISTRY | 4.20, 4.21, 1.4 | WP7 | R-17, R-18 |

## Как читать и как проверять

- **Status** — Proposed; де-факто заложено в артефактах (01/04, модель, диаграммы), требует
  утверждения на архитектурном совете.
- **Context / Drivers** — что вынудило решение: требования 152-ФЗ/ФСТЭК (SR-xx), цели (Goal),
  разрывы (G-xx), риски (R-xx), рамка бюджета.
- **Options** — отклонённые альтернативы с плюсами и минусами: ответ на вопрос «а почему не …»
  (SaaS, on-prem, гибрид, свой K8s, другой IdP, ручные изменения и т. п.).
- **Decision** — что выбрано и где закреплено (элемент модели, строка `01`, код `04`, WP).
- **Consequences** — цена решения: плюсы, минусы, митигации и открытые разрывы
  (exit-план, вторая копия вне региона, строки бюджета для Vault и DNS).
- **Verification** — критерий приёмки (акт SR-01, нагрузочный тест G-03, учения DR, скан TLS,
  замер p95 < 2 с, SR-13/SR-19).
- **Traces** — связанные ADR, гэпы, риски.

## Связь с другими документами

| Документ | Что содержит |
|---|---|
| [../traceability.md](../traceability.md) | трассировка «драйвер/требование → ADR → элемент модели → строка 01 → код 04 → WP → проверка» и список разрывов |
| [../threat-model.md](../threat-model.md) | модель угроз STRIDE (активы, акторы, DFD, реестр угроз, сценарии, остаточные риски); полный реестр контролей — лист `06_Требования_СБ` |
| [../qa-bank.md](../qa-bank.md) | банк вопросов и ответов для защиты (CFO, СБ, HR, архитектура) |
| [../stakeholders-capabilities-swot.pdf](../stakeholders-capabilities-swot.pdf) | КТ-1: стейкхолдеры и KPI (12 групп), методика расчёта, карта способностей (9 доменов), SWOT и PESTEL |
| [../osterwalder-canvas.pdf](../osterwalder-canvas.pdf) | КТ-1: канва Остервальдера (To-Be · 36 мес · ≤ 50 млн ₽, 9 блоков) |
| `reports/kt2-gap-roadmap-budget.xlsx` | книга КТ-2: листы 01–08 |
| `docs/archive/gap-roadmap-budget-risks.KT1-archive.xlsx` | историческая книга КТ-1 (12 мес, 49,1 млн ₽) — только история, не для КТ-2 |
