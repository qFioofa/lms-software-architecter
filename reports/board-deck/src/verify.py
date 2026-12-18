# -*- coding: utf-8 -*-
"""Проверка колоды: число страниц, 16:9, извлекаемый текст, ключевые цифры, картинки без растяжения.

Запуск: python3 reports/board-deck/src/verify.py
Требует poppler-utils (pdfinfo, pdftotext, pdfimages, pdffonts).
"""
import os, re, struct, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
DECK = os.path.dirname(HERE)
REPO = os.path.dirname(os.path.dirname(DECK))

POPPLER = "/nix/store/8nq7xd4vpcw55r98n2ig6r1rfpipqwnq-poppler-utils-26.06.0/bin"
if os.path.isdir(POPPLER):
    os.environ["PATH"] = POPPLER + ":" + os.environ.get("PATH", "")


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    return r.stdout


def pdfinfo(path):
    out = run(["pdfinfo", path])
    info = {}
    for line in out.splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            info[k.strip()] = v.strip()
    return info


def page_texts(path):
    n = int(pdfinfo(path)["Pages"])
    pages = []
    for i in range(1, n + 1):
        t = run(["pdftotext", "-layout", "-f", str(i), "-l", str(i), path, "-"])
        pages.append(t)
    return pages


def images(path):
    """pdfimages -list → список (page, width, height)."""
    out = run(["pdfimages", "-list", path])
    rows = []
    for line in out.splitlines()[2:]:
        p = line.split()
        if len(p) >= 5 and p[0].isdigit():
            rows.append((int(p[0]), int(p[3]), int(p[4])))
    return rows


def png_size(path):
    d = open(path, "rb").read(33)
    return struct.unpack(">II", d[16:24])


CHECKS = {
    "EA_Board_Deck_LMS_v1.0.pdf": dict(
        pages=12, max_pages=12,
        numbers=["50 000 000", "33,6", "11,7", "4,7", "99,9", "80%", "2 000", "13 ₽",
                 "24 разрыва", "12 критических", "20 SR", "SR-01", "SR-45",
                 "R-03", "CG0", "CG9", "6 волн", "18 мес", "152-ФЗ", "27 300",
                 "Спасибо", "Вопросы", "Конфиденциально", "Бизнес-архитектор",
                 "Технологический архитектор", "Менеджер по изменениям"],
        min_chars_per_page=180),
    "EA_KT1_LMS.pdf": dict(
        pages=3, max_pages=3,
        numbers=["Студенты", "MAU ≥ 80%", "99%", "50 млн", "90%", "15 способностей",
                 "5 групп", "SWOT", "S→O", "W→T", "LMS_AsIs.archimate", "1/3", "3/3"],
        min_chars_per_page=180),
    "EA_KT2_LMS.pdf": dict(
        pages=7, max_pages=7,
        numbers=["To-Be", "20 SR", "SR-01", "SR-20", "SR-45", "24 разрыва",
                 "12 критических", "CG0", "CG9", "50 000 000", "33,6", "11,7", "4,7",
                 "R-03", "RPO", "RTO", "99%"],
        min_chars_per_page=180),
}

# ожидаемые аспекты встроенных картинок (w/h)
EXPECTED_IMAGES = {
    "01_context.png": 920 / 670,
    "02_infrastructure_security.png": 920 / 710,
    "03_roadmap.png": 920 / 550,
}


def main():
    ok = True
    report = []
    for fname, spec in CHECKS.items():
        path = os.path.join(DECK, fname)
        if not os.path.exists(path):
            print(f"FAIL {fname}: нет файла")
            ok = False
            continue
        info = pdfinfo(path)
        pages = int(info["Pages"])
        w, h = [float(x) for x in info["Page size"].split()[0:3:2]]
        lines = [f"=== {fname}"]
        lines.append(f"  pages={pages} (limit {spec['max_pages']})  size={w:.0f}x{h:.0f} pt  ratio={w/h:.3f}")
        if pages > spec["max_pages"] or abs(w / h - 16 / 9) > 0.01:
            ok = False
            lines.append("  FAIL: pages/ratio")
        texts = page_texts(path)
        for i, t in enumerate(texts, 1):
            n = len(t.strip())
            flag = "" if n >= spec["min_chars_per_page"] else "  <-- FAIL: пустая/обрезанная"
            if n < spec["min_chars_per_page"]:
                ok = False
            lines.append(f"  p{i}: {n} chars{flag}")
        full = "\n".join(texts)
        missing = [n for n in spec["numbers"] if n not in full]
        lines.append(f"  numbers: {len(spec['numbers']) - len(missing)}/{len(spec['numbers'])} найдено")
        if missing:
            ok = False
            lines.append("  MISSING: " + ", ".join(missing))
        fonts = run(["pdffonts", path])
        emb = [l for l in fonts.splitlines()[2:] if l.strip()]
        not_emb = [l.split()[0] for l in emb if len(l.split()) > 3 and l.split()[3] == "no"]
        lines.append(f"  fonts={len(emb)} not_embedded={len(not_emb)}")
        if not_emb:
            ok = False
            lines.append("  FAIL not embedded: " + ", ".join(not_emb))
        imgs = images(path)
        lines.append(f"  images={len(imgs)}")
        for pg, iw, ih in imgs:
            r = iw / ih
            match = min(EXPECTED_IMAGES.items(), key=lambda kv: abs(kv[1] - r))
            dist = abs(match[1] - r)
            lines.append(f"    p{pg}: {iw}x{ih} ratio={r:.3f} ~ {match[0]} ({match[1]:.3f}) dist={dist:.3f}")
            if dist > 0.05:
                ok = False
                lines.append("    FAIL: изображение растянуто")
        print("\n".join(lines))
        report.append("\n".join(lines))
    print("\nRESULT:", "OK" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
