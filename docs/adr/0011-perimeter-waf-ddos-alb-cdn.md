# ADR-0011: Периметр — Smart Web Security + DDoS Protection + ALB + Cloud CDN

**Дата:** 17.12.2026 · **Статус:** Proposed (см. Status ниже) · **Проект:** цифровая трансформация LMS университета, ТЗ v1, горизонт 36 мес, ≤ 50 млн ₽

> Шаблон: **Status → Context → Drivers → Options → Decision → Consequences → Verification → Traces**. Индекс: [README.md](README.md) · трассировка: [../traceability.md](../traceability.md) · модель угроз: [../threat-model.md](../threat-model.md) · бюджет/дорожная карта: `reports/kt2-gap-roadmap-budget.xlsx` (листы 01, 03, 04).

Навигация: [Индекс ADR](README.md) · ← [0010](0010-tls-gost-kms.md) · [0012](0012-iac-terraform-gitlab-ci-gitops.md) →

---

**Status:** Proposed (01 T-WAF/T-DDOS/T-ALB/T-CDN; 04 4.10–4.13 = 2 549 368,8 ₽; модель Node `id-88ed…`, `id-478b…`, `id-a381…`, `id-b238…`).

**Context.** Нет WAF и защиты от DDoS (G-19), критерий — «WAF-тесты и учения по DDoS пройдены»;
CDN должен снять ≥40% нагрузки (G-07). Объём 15–30 млн запросов/мес (`08`), тариф WAF Start
включает 100 млн — запас ~3×; при этом WAF — самая дорогая строка после K8s/PG: 40 667 ₽/мес
(1,46 млн ₽/36 мес).

**Drivers.** SR-10, SR-17, G-19, G-07, G-08, R-06, R-17; WP1.

**Options.**

| Вариант | Плюсы | Минусы |
|---|---|---|
| A. SWS + DDoS Protection + ALB + CDN (выбран) | L7 WAF, L3-L4 защита, TLS-терминация, CDN, логи в мониторинг | 2,55 млн ₽/36 мес.; правила WAF — риск ошибки (R-17); привязка к провайдеру |
| B. WAF на NGINX/ModSecurity в кластере | дешевле | нет L3-L4, сами правила и обновления, нагрузка на кластер |
| C. Отдельный анти-DDoS провайдер (Qrator и др.) | сильнее защита | в 07 нет КП; второй договор и интеграция |
| D. Ничего не ставить | 0 ₽ | не выполнить SR-17/G-19 → R-06 |

**Decision.** Вариант A; правила WAF и лимиты — в Terraform, канареечный запуск, алерты на рост 403/5xx.

**Consequences.** + SR-17/G-19; − расходы и риск R-17; пересмотр при приближении к 70% лимита
100 млн запросов или росте 403/5xx.
**Verification.** WAF-тесты и учения DDoS (G-19); доля трафика через CDN ≥40% (G-07); алерты 403/5xx
(триггер R-17); счётчик запросов к SWS.

**Traces.** ADR-0001, 0002, 0008; G-07, G-08, G-19; R-06, R-17.
