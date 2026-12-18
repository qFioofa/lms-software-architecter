# -*- coding: utf-8 -*-
"""Собирает reports/board-deck/speaker-notes.md из раскадровки /tmp/pi/ea-upgrade/artifacts/ea-deck-outline.md
и разрезов ea-deck-kt1.md / ea-deck-kt2.md. Запуск: python3 reports/board-deck/src/gen_notes.py
"""
import os, re

HERE = os.path.dirname(os.path.abspath(__file__))
DECK = os.path.dirname(HERE)
ART = "/tmp/pi/ea-upgrade/artifacts"

TITLES = {
    1: "Единый цифровой контур LMS: 18 месяцев, 50,0 млн ₽, 24 закрытых разрыва",
    2: "As-Is: система-остров без единого входа и доказанного 152-ФЗ",
    3: "Цель: 99,9% доступности, 80% MAU и 50,0 млн ₽ — всё измеримо",
    4: "Шесть групп стейкхолдеров, три конфликта — у каждого свой KPI",
    5: "15 способностей в 5 группах: LMS закрывает ядро, деканат остаётся источником истины",
    6: "To-Be: LMS на Rails + API Gateway, легаси-деканат за адаптером",
    7: "To-Be ИБ: 3 зоны доступности, 20 контролей СБ, RPO ≤1 ч и RTO ≤4 ч",
    8: "24 разрыва, 12 критических: семь из них задают волны и стоимость",
    9: "18 месяцев до эксплуатации: 6 волн и 10 контрольных точек CG0–CG9",
    10: "50,0 млн ₽ сходятся до рубля: 33,6 / 11,7 / 4,7 млн",
    11: "Топ-6 рисков: интеграция с деканатом (16) и 152-ФЗ (15) — под контролем",
    12: "Просим: утвердить 50,0 млн ₽, старт Wave 1 с M7 и контрольные точки",
}

TIMING = {1: 15, 2: 30, 3: 25, 4: 25, 5: 25, 6: 30, 7: 30, 8: 25, 9: 25, 10: 25, 11: 20, 12: 25}
ROLE = {1: "PM", 2: "БА", 3: "БА", 4: "БА", 5: "БА", 6: "АИС", 7: "ТА", 8: "АИС", 9: "PM", 10: "PM", 11: "ТА", 12: "PM"}
ROLE_FULL = {"БА": "бизнес-архитектор", "АИС": "архитектор ИС (приложений)", "ТА": "технологический архитектор", "PM": "менеджер по изменениям"}


def parse_notes(path):
    t = open(path, encoding="utf-8").read()
    secs = re.split(r"\n## Слайд ", t)
    out = []
    for sec in secs[1:]:
        n = int(re.match(r"(\d+)", sec).group(1))
        m = re.search(r"\*\*Speaker notes \([^)]*\):\*\*\s*«(.+?)»", sec, re.S)
        who = re.search(r"\*\*Кто говорит:\*\*\s*(.+)", sec)
        out.append((n, m.group(1).strip() if m else "", (who.group(1).strip() if who else "")))
    return out


def parse_kt(path):
    t = open(path, encoding="utf-8").read()
    secs = re.split(r"\n## Слайд ", t)
    out = []
    for sec in secs[1:]:
        m = re.match(r"(\d+) из (\d+) — (.+)", sec)
        notes = re.search(r"\*\*Speaker notes \([^)]*\):\*\*\s*«(.+?)»", sec, re.S)
        who = re.search(r"\*\*Кто говорит:\*\*\s*(.+)", sec)
        title = re.search(r"\*\*Заголовок:\*\*\s*«(.+?)»", sec)
        out.append((int(m.group(1)), int(m.group(2)), title.group(1) if title else m.group(3),
                    notes.group(1).strip() if notes else "", who.group(1).strip() if who else ""))
    return out


# Слайд 12 просит три решения (бюджет, старт Wave 1, владельцы данных) — синхронизируем вступление.
NOTES_OVERRIDE = {
    1: "Добрый день. Мы — команда внешних архитекторов-консультантов. По поручению Совета мы спроектировали целевую "
       "архитектуру LMS и план цифровой трансформации. Рамка задана: 50 миллионов рублей, 36 месяцев, 27 300 пользователей, "
       "152-ФЗ. Ключевые артефакты — ArchiMate-модель, Excel с gap-анализом, дорожной картой и бюджетом — у вас на руках. "
       "Пять минут мы тратим на суть, остальное время — ваши вопросы. Просим принять три конкретных решения: бюджет, старт "
       "первой волны и владельцы академических данных.",
}


def main():
    board = [(n, NOTES_OVERRIDE.get(n, note), who) for n, note, who in parse_notes(os.path.join(ART, "ea-deck-outline.md"))]
    kt1 = parse_kt(os.path.join(ART, "ea-deck-kt1.md"))
    kt2 = parse_kt(os.path.join(ART, "ea-deck-kt2.md"))

    L = []
    L.append("# Speaker notes — финальная презентация для Совета директоров (EA Board Deck LMS v1.0)\n")
    L.append("Слот 15 минут = **5 минут презентация (300 с) + 10 минут вопросы** (CFO / СБ / HR). "
             "Формат: 12 слайдов 16:9, PDF `EA_Board_Deck_LMS_v1.0.pdf`.\n")
    L.append("Правило: **1 слайд = 1 мысль**; цифру называем с источником (файл → лист), оценки — "
             "«оценка по рынку, подтверждается КП на CG0».\n")
    L.append("## Роли (ТЗ v1, 4 человека)\n")
    L.append("| Роль | Слайды | Что защищает |")
    L.append("|---|---|---|")
    L.append("| БА — бизнес-архитектор | 2, 3, 4, 5 | стейкхолдеры и KPI, карта способностей, SWOT, конфликты интересов |")
    L.append("| АИС — архитектор ИС (приложений) | 6, 8 | ландшафт приложений As-Is/To-Be, интеграции, легаси, gap-анализ |")
    L.append("| ТА — технологический архитектор | 7, 11 | инфраструктура, хостинг, ИБ, 152-ФЗ/ФСТЭК, риски |")
    L.append("| PM — менеджер по изменениям | 1, 9, 10, 12 | roadmap, бюджет, риски, экономика, решения Совета |\n")
    L.append("## Тайминг-план (300 секунд)\n")
    L.append("| № | Слайд | Кто | Сек | Сек (накопл.) |")
    L.append("|---:|---|---|---:|---:|")
    acc = 0
    for n in range(1, 13):
        acc += TIMING[n]
        L.append(f"| {n} | {TITLES[n]} | {ROLE[n]} | {TIMING[n]} | {acc} ({acc//60}:{acc%60:02d}) |")
    L.append(f"\n**Итого: {sum(TIMING.values())} с = 5:00.** Резерв на ответы — 10:00 (600 с), банк вопросов — `qa-bank.md`.\n")
    L.append("## Заметки по слайдам (60–90 слов на слайд)\n")
    for n, note, who in board:
        wc = len(note.split())
        L.append(f"### Слайд {n} — {TITLES[n]}")
        L.append(f"*Говорит:* {ROLE[n]} ({ROLE_FULL[ROLE[n]]}) · *время:* {TIMING[n]} с · *слов:* {wc}\n")
        L.append(f"> {note}\n")
    L.append("## Разрез КТ-1 — 3 слайда, 5–7 минут (`EA_KT1_LMS.pdf`)\n")
    L.append("Тайминг: 2:00 + 2:00 + 1:30 = 5:30, запас до 7:00 — устные вопросы преподавателя по ходу. "
             "Говорит бизнес-архитектор (вопросы по ИБ/рискам — технологический архитектор).\n")
    for n, tot, title, note, who in kt1:
        L.append(f"### КТ-1 · Слайд {n}/{tot} — {title}")
        L.append(f"*Говорит:* {who} · *слов:* {len(note.split())}\n")
        L.append(f"> {note}\n")
    L.append("## Разрез КТ-2 — 7 слайдов, 7–10 минут (`EA_KT2_LMS.pdf`)\n")
    L.append("Тайминг: 60+60+90+80+80+60+70 = 500 с ≈ 8:20, запас до 10:00. "
             "Проверяется логика перехода As-Is → To-Be: gap → волны → бюджет → риски.\n")
    for n, tot, title, note, who in kt2:
        L.append(f"### КТ-2 · Слайд {n}/{tot} — {title}")
        L.append(f"*Говорит:* {who} · *слов:* {len(note.split())}\n")
        L.append(f"> {note}\n")
    L.append("## Подготовка к вопросам (10 минут, CFO / СБ / HR)\n")
    L.append("- Банк ответов — `qa-bank.md` (33 позиции с привязкой к листам и строкам).")
    L.append("- Обязательные 9 вопросов ТЗ: **A1, A4, A5, A6, A7, A8, B1, C1, C5** (помечены ★ в `qa-bank.md`).")
    L.append("- Шпаргалка цифр — раздел E `qa-bank.md`; ключевые: 50 000 000 ₽ / 36 мес; 33,6 + 11,7 + 4,7; "
             "28,5 / 13,3 / 8,2; 24 = 12 + 9 + 3; 20 SR (расширенно 45); 20 рисков, R-03 = 16; 27 300 пользователей, пик 5 000.")
    L.append("- Расхождения названы заранее (см. `README.md`, разд. «Расхождения»): «приводим к `04_Бюджет` на CG0».")
    L.append("- [ ] Заполнить `[ФИО]` на слайдах 1 и 12; репетиция с таймером; PDF проверен на проекторе.\n")

    out = os.path.join(DECK, "speaker-notes.md")
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    print("wrote", out)


if __name__ == "__main__":
    main()
