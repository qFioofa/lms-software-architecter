# ADR-0003: Managed PostgreSQL 16 (HA) как БД LMS и академических данных

**Дата:** 17.12.2026 · **Статус:** Proposed (см. Status ниже) · **Проект:** цифровая трансформация LMS университета, ТЗ v1, горизонт 36 мес, ≤ 50 млн ₽

> Шаблон: **Status → Context → Drivers → Options → Decision → Consequences → Verification → Traces**. Индекс: [README.md](README.md) · трассировка: [../traceability.md](../traceability.md) · модель угроз: [../threat-model.md](../threat-model.md) · бюджет/дорожная карта: `reports/kt2-gap-roadmap-budget.xlsx` (листы 01, 03, 04).

Навигация: [Индекс ADR](README.md) · ← [0002](0002-managed-kubernetes-platform.md) · [0004](0004-managed-valkey-cache.md) →

---

**Status:** Proposed (01 T-PG; 04 4.5–4.6 = 1 092 890,88 ₽; модель Node `id-d33e…`, SS `id-08f1…`).

**Context.** Единая БД для LMS и учебных данных (КТ-1 «Хранение данных»), RPO ≤1 ч / RTO ≤4 ч,
требование SR-07 (3-2-1), G-04 «проверен отказ одного узла». Вариант — 2 узла 4 vCPU/16 ГБ, диск 500 ГБ.

**Drivers.** Requirement `id-54e0…`, SR-05, SR-07, SR-16, G-04, WP2/WP5; бюджет 1,09 млн ₽.

**Options.**

| Вариант | Плюсы | Минусы |
|---|---|---|
| A. Managed PostgreSQL 16 HA, 2 узла, PITR (выбран) | HA и PITR из коробки, шифрование дисков, JDBC/TLS, меньше эксплуатации | 1,09 млн ₽/36 мес., привязка к провайдеру, 500 ГБ надо следить |
| B. Self-managed PG на IaaS | дешевле прайс-лист, нет lock-in | HA/PITR/бэкапы/патчи на нас, нужен DBA 24/7 — в 1.x его нет |
| C. Postgres Pro / другая СУБД | сертификация, поддержка вендора | отдельный КП и миграция, совместимость с Rails-драйвером; в 07 источников нет |
| D. Не реляционная (MongoDB и т.п.) | гибкая схема | академические записи и оценки требуют ACID/транзакций |

**Decision.** Managed PostgreSQL 16, два узла 4/16, диск 500 ГБ, PITR, шифрование, JDBC/TLS.

**Consequences.** + HA/PITR/шифрование; − lock-in (смягчается pg_dump и стандартным SQL), рост диска
следить (алерт 70%), миграция данных — отдельный риск R-04.
**Verification.** Тест отказа одного узла без потери данных (G-04); восстановление на момент T в
пределах RPO 1 ч / RTO 4 ч; доступ только по JDBC/TLS (`id-fcd2…`); акт SR-07.

**Traces.** ADR-0001, 0004, 0006, 0010; G-04, G-12, G-13; R-04, R-05.
