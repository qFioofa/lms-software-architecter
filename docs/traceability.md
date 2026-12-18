# Трассировка «цель/требование → решение/ADR → элемент ArchiMate → строка бюджета»

Документ КТ-1/КТ-2 (ТЗ v1): каждая строка связывает драйвер (152-ФЗ/ФСТЭК/SR, Goal, Gap, SWOT,
КТ-2 «логика перехода») с архитектурным решением ([ADR](adr/README.md)), элементом модели
(`models/to-be/LMS_ToBe_Technology.archimate`), строкой целевой архитектуры (лист `01`), кодом
бюджета (лист `04`), пакетом работ и волной (листы `03`, `03`), а также критерием проверки.
**Пустые клетки — реальные разрывы, которые нужно закрыть** (см. «Разрывы» ниже); они вынесены в
повестку CG0, а не замолчаны.

Связанные документы: [docs/adr/](adr/README.md) (12 ADR) · [docs/threat-model.md](threat-model.md) ·
[docs/qa-bank.md](qa-bank.md) · [docs/stakeholders-capabilities-swot.pdf](stakeholders-capabilities-swot.pdf) ·
[docs/osterwalder-canvas.pdf](osterwalder-canvas.pdf).

Обозначения: `01`/`02`/`03`/`04`/`05`/`06`/`08` — листы `reports/kt2-gap-roadmap-budget.xlsx`;
id — элементы `models/to-be/LMS_ToBe_Technology.archimate`; ADR — `docs/adr/`.

| # | Драйвер (ТЗ / источник) | Цель / требование (id) | ADR | Элементы модели (id) | 01 (ID строки) | 04 (код) | 03 (WP / волна) | Проверка (критерий) |
|---|---|---|---|---|---|---|---|---|
| T1 | 152-ФЗ ст.18; SR-01 | Requirement «Локализация ПДн РФ» `id-0c3310d1e6ef4f69940227510293575c`; Goal 152-ФЗ `id-586fb4be0be64ecf944ccf1f412c5c0e` | 0001 | Node Yandex Cloud `id-4caa4a646d13485089366190f950eca7`; зоны `id-0999a7bf107e4087a8a3dcc8c4d48338`, `id-ff2cab2cff2a4c52875aad376cc9e87c`, `id-bd284215782e4a9f884354d581d175c6`; VPC `id-d091040b64854909bb8b55103e0002b3` | T-CLOUD (K=0) | 4.1–4.22 (нет отдельной строки) | WP1 / Wave 1 | Акт SR-01; договор; G-01 |
| T2 | Goal доступность ≥99,9% `id-fc159750bb314c68b2e45fd3ea30c179`; RPO/RTO | Requirement «RPO ≤1 ч, RTO ≤4 ч» `id-54e0ac210d3f47248113b1eca827fe73` | 0001, 0003, 0004, 0011 | Node Managed PG `id-d33ea47ccdd94b1e8e592c182611d389`; Valkey `id-9345a92ebe0449139bbad42a26fb946a`; K8s `id-5c2e9b13cdd04f599366062c6d70a7cb`; ALB `id-a381b2fdeca24881af998b0a0bb6b59f` | T-PG, T-REDIS, T-K8S, T-ALB | 4.1–4.8, 4.10 | WP1, WP2, WP9 | G-04, G-13; учения DR |
| T3 | 152-ФЗ/ФСТЭК; SR-04, SR-05 | Requirement «Шифрование…» `id-fc8e6e09ff054f99859de313bf33c6d3` | 0010 | Node KMS `id-b4d874f3ab7040eea29045e496ebf4ea`; IF ГОСТ TLS `id-15a593d5a4444b039da7b899f070f42b`; IF HTTPS `id-97747515e8eb4f39bdbc6edba44b6ec7`; SS cert-manager `id-8e01bc11b5b94e68bd8cc2c9de3bfe3f` | T-KMS | 4.17, 5.4 | WP6 / Wave 4 | Скан TLS; SR-04, SR-05 |
| T4 | ФСТЭК №17/21; SR-03 | Requirement «MFA и RBAC» `id-6030f1cf3277419b92f021cf168674ab` | 0005 | Node Keycloak `id-45abc58fe93a427e9e7836020a7b0bdb`; SS Keycloak `id-ad171f7c76ee4cbebbd5b0537a283d26`; TS Identity & Access `id-b25ad4825aec4efd8a9c21001e631b35`; IF OIDC/SAML `id-3bc35015de3148b78d41028a714091aa` | T-IDP | 4.21 (внутри, отдельной строки нет) | WP2 / Wave 1, Wave 3 | Матрица ролей; G-10; SR-03 |
| T5 | SR-07 | Requirement «3-2-1 с проверкой восстановления» `id-c4dd5267bf0a41f7b81c52a4ea17aec5` | 0001, 0003 | Node Cloud Backup `id-110b9d22f2364bc5bf44b2211050a284`; TS Backup Service `id-1f016b0b42f74b2b9142a4bc3c36ab5d`; TP Backup job `id-a71d1e6e109e439a92f45a996f5efd56`; Artifact Encrypted backups `id-09509e6844924be3ad7385a8fd298afa` | T-BACKUP | 4.14 (+4.9) | WP9 / Wave 5 | G-12; SR-07; **offsite-плечо не заложено** |
| T6 | SR-06, SR-20 | Requirement «Непрерывный мониторинг и аудит ИБ» `id-1d8bb4dc90d04a7c8a4c8dc2a9e43962` | 0008 | Node MaxPatrol SIEM `id-9bf5c0c20c9c4c58ab74e652850de227`; MaxPatrol VM `id-0e47a6c61a0a481db8e794eadef79d19`; Yandex Monitoring `id-0f21c4d28ad84ad7a0dd9552f555ae24`; Audit Trails `id-e1a30d9d227f4e99901f7d756be750bd` | T-SIEM, T-SCAN, T-MON, T-AUDIT | 4.15, 4.16, 4.21, 5.1, 5.2, 5.7 | WP6 / Wave 4 | G-16; хранение логов 1 год |
| T7 | КТ-2 «логика перехода»; G-21 | Principle IaC `id-0a8c0c507a024dccba7bd10d2f4390f3` | 0012 | Node CI/CD `id-1015991a5f834552b6d3e1a495a4ed4d`; TP CI/CD pipeline `id-675ddda7a2c2497192929009d41adfe4`; Artifact Terraform state `id-5597975f1f8a482aa2d36989fe9e24d6`; K8s manifests `id-ff0669553eae4efc863c590830e6aac6` | T-CICD, T-REGISTRY | 4.20, 4.21, 1.4 | WP7 / Wave 1–2 | SR-13, SR-19; G-21 |
| T8 | SR-18 | Principle Least Privilege `id-7067ef4a1379447a9817bf52a815eb57` | 0005, 0009 | Node Bastion `id-2b2f7ce5caeb4f5f9dfaf53f76cafcfd`; Node Vault `id-7f852f4f9db84c3784d915ae7291dc82`; SS External Secrets Operator `id-60e373eefe9b4db69bdcef6762db9019`; IF SSH via Bastion `id-ffd7d635fa654c7f961f931d5be2d47a` | T-BASTION, T-VAULT (0 ₽) | 4.21; **Vault без строки** | WP1, WP6 | SR-18; R-13 |
| T9 | P-Multi-AZ `id-95ac1e6ef4f84b74bf5fc722f8f89970`; G-13 | Goal доступность; RPO/RTO | 0001, 0002, 0003, 0004 | зоны `id-0999…`, `id-ff2c…`, `id-bd28…`; K8s `id-5c2e…`; PG `id-d33e…`; Valkey `id-9345…` | T-K8S, T-PG, T-REDIS | 4.1–4.8 | WP1–WP2, WP9 | G-04, G-13 |
| T10 | Constraint «Бюджет ≤50 млн ₽» `id-9f31d9265b97404ba3a78afc2da79d9b`; Goal стоимость `id-8c42122d77b945498905fef791ebe6d4` | — | 0001, 0007 | Plateau To-Be `id-1dbb28fd10dc44d1a87ce3a998293d90` | все T-/A- | 04 C13 = 50 000 000 | 03 ИТОГО = 50 000 000 | R-08, R-19; 08 «Бюджет» |
| T11 | G-09; R-03 | *(в модели нет Requirement на интеграцию — разрыв)* | 0006 | AC Интеграционная платформа `id-c063732e9ada40a29b8f66a7505c5806`; AC Система деканата `id-148e789dcf934901bfa0ef81a9f2eda5`; AS Интеграция академических данных `id-504f79937f924770b0d59bdecbb3638f` | A-INT, A-LEG | 3.1–3.4 = 6 500 000 | WP4, WP5 / Wave 3 | Сверка ≥99%; G-09; 02 G-09 |
| T12 | КТ-2 «логика перехода»; WP3 | *(нет Requirement на LMS — разрыв)* | 0007 | AC LMS `id-3ae77124d44d4432b5e8be708f4d3b70`; SS Ruby on Rails `id-3997371655534e65973cd1f7f1bbdf9a`; SS Puma `id-02af9e1c596049e08513efc0ec2d145a`; WP3 `id-00de78a53c014868be70c33c05918927` | A-LMS | 2.1–2.5 = 8 000 000 | WP3 / Wave 2 | 10 сценариев; 2.4; WP8 |
| T13 | SR-17, SR-10; G-19, G-07 | *(нет Requirement в модели на WAF/DDoS — разрыв)* | 0011 | Node WAF `id-88edccb6581740778c19535864394f77`; DDoS `id-478b18b102664f19a01d1f7c57f1b4b3`; ALB `id-a381b2fdeca24881af998b0a0bb6b59f`; CDN `id-b2385325be4943888f7084579da7cebf` | T-WAF, T-DDOS, T-ALB, T-CDN | 4.10–4.13 = 2 549 368,8 | WP1 / Wave 1 | G-19, G-07, R-17 |
| T14 | SR-02 (согласие на ПДн) | *(нет элемента и статьи бюджета — разрыв)* | — | — | — | — | — | SR-02 не закрыт |
| T15 | SR-10 (IDS/IPS) | *(нет элемента, статьи бюджета — разрыв)* | — | — | — | — | — | SR-10 не закрыт |
| T16 | SWOT «Аналитика на единых данных»; capability 5.2 | *(нет Goal/Requirement)* | — | AC Аналитический модуль (BI) `id-79dcda30c78648ffa425e7471dd8101c` | **нет строки в 01** | **нет кода 04** | **нет WP** | «сирота» модели |

## Разрывы (сводно)

1. **Модель → 01:** в 01 нет колонок `ArchiMate id`, `ADR`, `WP`, `код 04`; 148 элементов модели против 24 строк 01; BI (`id-79dc…`) в 01 отсутствует; 23 `TechnologyService` не отражены в 01 (только именованные Node).
2. **01 → 04:** `4.19 DNS` (18 000 ₽) и `4.22 резерв` (86 292,72 ₽) не имеют строк в 01; сумма T-строк 01 = 11 595 695 ₽ против 11 700 000 ₽ в 04 (разница ≈ DNS + 4.22). `A-INT` = 3 500 000 ₽ против 3.1+3.2 = 4 000 000 ₽. `T-VAULT` = 0 ₽ при наличии машины. `4.21` — одна строка на 5 разных статей (SIEM, сканер, Bastion, Keycloak, CI/CD).
3. **04 → 03:** нет ни одного взаимного кода/ссылки (в 04 нет волны, в 03 нет кода 04); `6.4 + 6.5 = 1,8 млн ₽` (поддержка 18 мес. + Service Desk) не покрываются ни `Phase H = 1,0 млн`, ни `Operations = 5,8 млн` (последнее ≈ 18 мес. облака: 11,7 × 18/36 = 5,85 млн). Требует crosswalk-листа.
4. **06 → модель:** 20 SR против 6 Requirement; нет ссылок `SR-xx → id`; SR-02 (модуль согласий) и SR-10 (IDS/IPS) не имеют ни элемента, ни бюджета; SR-14 опирается на сертификаты Yandex Cloud, которых нет в `07_Источники`.
5. **02 → модель:** 24 `G-xx` против 6 `Assessment` (`GAP-01…05` + legacy); нумерация конфликтует: `GAP-01` в модели = `G-01+G-02` листа, `GAP-02` = `G-09`, `GAP-05` = `G-10`; `Assessment` «Legacy не интегрирована» дублирует `GAP-02`.
6. **05 → модель/бюджет:** R-16 «резервный IdP» и R-11 «план выхода» не имеют ни элемента в модели, ни строки в 04; нет риска AGPL-загрязнения (Canvas) и риска «все копии у одного провайдера».
7. **03 ↔ диаграмма roadmap:** `diagrams/roadmap/ToBe_Roadmap.puml`: «Внедрение» стартует на M9, в 03 волны идут с M7; «Эксплуатация» с M19, в 03 — с M18.

## Шаблон колонок для листа 01 (добавить в конец)

`| ArchiMate id | ADR | Цель/требование (id) | WP | Код 04 | Критерий приёмки (G/SR) | Владелец |`
