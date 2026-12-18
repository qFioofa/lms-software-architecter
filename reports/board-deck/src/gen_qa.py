# -*- coding: utf-8 -*-
"""Сокращает /tmp/pi/ea-upgrade/artifacts/ea-qa-bank.md до reports/board-deck/qa-bank.md
(33 позиции: вопрос — ответ 1–3 предложения — опора). Запуск: python3 reports/board-deck/src/gen_qa.py
"""
import os, re

HERE = os.path.dirname(os.path.abspath(__file__))
DECK = os.path.dirname(HERE)
SRC = "/tmp/pi/ea-upgrade/artifacts/ea-qa-bank.md"

REQUIRED = {"A1", "A4", "A5", "A6", "A7", "A8", "B1", "C1", "C5"}  # обязательные вопросы ТЗ v1
SECTION_TITLES = {
    "A": ("A. CFO — бюджет и экономика", "Отвечает PM (менеджер по изменениям); подстраховка — БА по KPI и лимиту 50 млн ₽."),
    "B": ("B. СБ — безопасность и соответствие", "Отвечает ТА (технологический архитектор); модель и связи — АИС."),
    "C": ("C. HR и люди — сопротивление, роли, изменения", "Отвечает БА (бизнес-архитектор) и PM; обучение — по бюджету 6.1–6.3."),
    "D": ("D. Архитектура и общие вопросы", "Отвечает АИС / ТА / БА — по принадлежности блока."),
}
ABBR = ("ст.", "т.", "е.", "д.", "г.", "руб.", "млн", "тыс.", "трлн", "п.", "см.")


def trim_answer(text, limit=360):
    """Оставляем 1–3 предложения, не разрывая сокращения и ссылки."""
    text = " ".join(text.split())
    if len(text) <= limit:
        return text
    # границы предложений: . ! ? + пробел + заглавная/цифра
    cuts = [m.end() for m in re.finditer(r"[.!?](?=\s+[А-ЯA-Z0-9«(])", text)]
    best = None
    for c in cuts:
        if c <= limit:
            best = c
    if best is None and cuts:
        best = cuts[0]
    out = text[:best] if best else text[:limit].rsplit(" ", 1)[0] + " …"
    return out.strip()


def parse():
    raw = open(SRC, encoding="utf-8").read()
    items = []
    cur_section = None
    blocks = re.split(r"\n(?=\*\*[A-D]\d+\.)", raw)
    for b in blocks:
        m = re.match(r"\*\*([A-D])(\d+)\.\s*(.+?)\*\*\s*\n(.+)", b, re.S)
        if not m:
            # шапка секции
            sh = re.search(r"^## ([A-D])\.", b, re.M)
            if sh:
                cur_section = sh.group(1)
            continue
        sec, num, q, rest = m.group(1), m.group(2), m.group(3).strip(), m.group(4)
        qid = f"{sec}{num}"
        # опора
        op = re.search(r"\*Опора:\*\s*(.+?)(?:\n\n|\Z)", rest, re.S)
        opora = " ".join(op.group(1).split()) if op else ""
        body = rest[:op.start()] if op else rest
        body = " ".join(body.split())
        items.append(dict(sec=sec, id=qid, q=q, a=trim_answer(body), opora=opora))
    # «Резерв CFO» оформлен отдельной строкой *Резерв CFO:* «вопрос» — ... *Опора:* ...
    m = re.search(r"\*Резерв CFO:\*\s*«(.+?)»\s*—\s*([^\n]+?)\*Опора:\*\s*([^\n]+)", raw)
    if m:
        items.append(dict(sec="A", id="A11", q=m.group(1).strip() + " (резерв CFO)",
                          a=trim_answer(m.group(2))[:1].upper() + trim_answer(m.group(2))[1:], opora=" ".join(m.group(3).split())))
    return items


def main():
    items = parse()
    L = []
    L.append("# Банк вопросов и ответов — финальная защита (10 минут вопросов: CFO / СБ / HR)\n")
    L.append("Формат: **вопрос — ответ 1–3 предложения — опора (файл / лист / строка)**. "
             "Правило: если цифра — называем лист и строку; если оценка — «оценка по рынку, подтверждается КП на CG0».\n")
    cnt = {k: sum(1 for i in items if i["sec"] == k) for k in "ABCD"}
    L.append("★ — обязательные вопросы ТЗ v1 (A1, A4, A5, A6, A7, A8, B1, C1, C5). "
             f"Всего позиций: **{len(items)}** (CFO {cnt['A']}, СБ {cnt['B']}, HR {cnt['C']}, общие {cnt['D']}).\n")
    L.append("Роли: CFO — экономика и бюджет (PM); СБ — безопасность и соответствие (ТА); "
             "HR — люди, сопротивление, изменения (БА + PM); общие — архитектура (АИС / ТА / БА).\n")
    order = ["A", "B", "C", "D"]
    for sec in order:
        its = [i for i in items if i["sec"] == sec]
        if not its:
            continue
        title, who = SECTION_TITLES[sec]
        L.append(f"## {title} ({len(its)})")
        L.append(f"*{who}*\n")
        for it in its:
            star = " ★" if it["id"] in REQUIRED else ""
            L.append(f"**{it['id']}.{star} {it['q']}**  ")
            L.append(f"{it['a']}  ")
            L.append(f"*Опора:* {it['opora']}\n")
    # шпаргалка цифр
    raw = open(SRC, encoding="utf-8").read()
    m = re.search(r"## E\. Шпаргалка цифр.*?\n(.*)", raw, re.S)
    if m:
        L.append("## E. Шпаргалка цифр\n")
        L.append(m.group(1).strip() + "\n")
    L.append("## F. Как отвечать, если ответа нет\n")
    L.append("- Честно: «в артефактах этого нет; оценка по рынку, подтверждаем КП / расчётом на воротах CG0».")
    L.append("- Назвать владельца и ворота, где появится ответ (CG0–CG9, лист `03_Roadmap_TOGAF`).")
    L.append("- Не выдумывать цифру: лучше «посчитаем и вернёмся на CG0», чем необоснованное число.\n")
    out = os.path.join(DECK, "qa-bank.md")
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    print("wrote", out, "items:", len(items))


if __name__ == "__main__":
    main()
