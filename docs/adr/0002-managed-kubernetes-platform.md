# ADR-0002: Managed Kubernetes как платформа запуска LMS и интеграции

**Дата:** 17.12.2026 · **Статус:** Proposed (см. Status ниже) · **Проект:** цифровая трансформация LMS университета, ТЗ v1, горизонт 36 мес, ≤ 50 млн ₽

> Шаблон: **Status → Context → Drivers → Options → Decision → Consequences → Verification → Traces**. Индекс: [README.md](README.md) · трассировка: [../traceability.md](../traceability.md) · модель угроз: [../threat-model.md](../threat-model.md) · бюджет/дорожная карта: `reports/kt2-gap-roadmap-budget.xlsx` (листы 01, 03, 04).

Навигация: [Индекс ADR](README.md) · ← [0001](0001-cloud-provider-yandex-cloud.md) · [0003](0003-managed-postgresql-16-ha.md) →

---

**Status:** Proposed (01 T-K8S; 04 4.1–4.4 = 3 558 470,4 ₽; модель Node `id-5c2e…`).

**Context.** 25 тыс. студентов, 1 800 преподавателей, 500 сотрудников, пик до 5 000 человек (`08`);
цель p95 <2 с (R-12), доступность 99,9%, три среды (prod/staging/dev), 5 worker-узлов 8 vCPU/32 ГБ
(`04` 4.1), master managed 3 000 ₽/мес (`04` 4.4). КТ-1 уже включал «5 worker-узлов Kubernetes».

**Drivers.** G-03 (критерий: нагрузочный тест и отказ узла), R-12, R-18, SR-13/SR-19 (IaC, изменения),
P-IaC (`id-0a8c…`), WP1/WP3.

**Options.**

| Вариант | Плюсы | Минусы |
|---|---|---|
| A. Managed K8s в Yandex Cloud (выбран) | самовосстановление подов, HPA, rolling update без простоя, 3 AZ, Helm/Terraform | сложность для команды (R-18), 3 000 ₽/мес за master, нужны DevOps-навыки |
| B. IaaS ВМ + Ansible/systemd | проще для монолита Rails, дешевле список | rolling update и автомасштабирование руками, три среды поддерживать вручную, отказ узла = простой |
| C. Serverless Containers / PaaS | меньше эксплуатации | ограничения на длительные соединения Rails↔PG, холодные старты, меньше контроля, не покрывает фоновые задачи |
| D. Свой K8s на ВМ | нет платы за master | самостоятельно чинить control plane и обновления — не по бюджету 1.x |

**Decision.** Managed Kubernetes, prod 5×(8 vCPU/32 ГБ), staging 2×(4/16), dev/test 1×(4/16),
master — провайдера; приложения — Helm-чарты, Ingress NGINX, cert-manager, External Secrets.

**Consequences.**
- Плюсы: соответствие P-IaC и SR-13, отказоустойчивость, три среды в одном контуре.
- Минусы: эксплуатационная сложность; бюджет 4.1–4.4 ≈ 3,56 млн ₽ за 36 мес.
- Митигация: managed master, обучение 6.2 (1,2 млн) и 5.8 (0,4 млн), поддержка 6.4; при отсутствии
  DevOps к M6 — пересмотр (переезд на IaaS ВМ, оценка (допущение: −1,0 млн ₽ CAPEX, +ручные операции)).

**Verification.** Нагрузочный тест на пиковых 5 000 (критерий G-03); убийство пода без 5xx; деплой
только из пайплайна (WP7); замер p95 <2 с (R-12).

**Traces.** ADR-0003, 0004, 0012; G-03, G-13; R-12, R-18.
