#!/usr/bin/env bash
# Пересобирает SVG и PNG рядом с каждым diagrams/*/*.puml
#
# Использование:
#   ./scripts/render-diagrams.sh                # пересобрать .svg/.png на месте (рядом с .puml)
#   ./scripts/render-diagrams.sh --out DIR      # собрать в DIR/diagrams/<группа>/ (репозиторий не трогаем)
#   ./scripts/render-diagrams.sh --check        # пересобрать во временный каталог и сверить с репозиторием
#   ./scripts/render-diagrams.sh --quiet        # без строк «rendered ...»
#
# Что гарантирует скрипт:
#   * plantuml вызывается с -charset UTF-8 и -failfast2; plantuml умеет вернуть 0 при
#     части ошибок, поэтому после рендера проверяется, что выход существует, непустой и
#     новее источника;
#   * имя блока @startuml/@startgantt должно быть пустым или совпадать с именем файла —
#     иначе plantuml молча запишет файл с другим именем (раньше совпадало случайно);
#   * печатается таблица «файл → WxH → шрифт → эффективный кегль на слайде 16:9»:
#     eff_pt = font_px * min(864/W, 486/H) — кегль текста, если вставить картинку в блок
#     12 × 6,75 дюйма. Диаграммы с пометкой «' intent: slide» обязаны уложиться в
#     W <= 1350, H <= 760 и eff >= 9 pt, иначе скрипт падает (регрессия читаемости видна
#     в логе). Диаграммы «' intent: appendix» — детальные (Приложение / КТ-2), порог к ним
#     не применяется; помечается только «<9 pt — не для слайда».
#
# Зависимости: plantuml (обязательно), python3 (таблица и проверка читаемости; без python3
# рендер выполняется, таблица пропускается).
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

OUT=""      # не задан → рендер рядом с .puml
CHECK=0
QUIET=0

usage() { sed -n '2,27p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//'; }

while [ $# -gt 0 ]; do
  case "$1" in
    --out)
      [ $# -ge 2 ] || { echo "--out требует каталог" >&2; exit 2; }
      OUT="$2"; shift 2 ;;
    --out=*) OUT="${1#*=}"; shift ;;
    --check) CHECK=1; shift ;;
    --quiet|-q) QUIET=1; shift ;;
    -h|--help) usage; exit 0 ;;
    *) echo "неизвестный аргумент: $1 (см. --help)" >&2; exit 2 ;;
  esac
done

if [ -n "$OUT" ] && [ "$CHECK" = 1 ]; then
  echo "--out и --check несовместимы" >&2; exit 2
fi

if ! command -v plantuml >/dev/null 2>&1; then
  echo "plantuml not found in PATH (нужен пакет plantuml)" >&2
  exit 1
fi

if [ -n "$OUT" ]; then
  mkdir -p "$OUT"
  # абсолютный путь: относительный plantuml отсчитывает от каталога .puml
  OUT="$(cd "$OUT" && pwd)"
fi

shopt -s nullglob
sources=("$ROOT"/diagrams/*/*.puml)
if [ ${#sources[@]} -eq 0 ]; then
  echo "No .puml files found under $ROOT/diagrams" >&2
  exit 1
fi

# --- корень рендеров: <root>/diagrams/<группа>/<имя>.{svg,png} ---
if [ "$CHECK" = 1 ]; then
  RENDER_ROOT="$(mktemp -d)"
  trap 'rm -rf "$RENDER_ROOT"' EXIT
elif [ -n "$OUT" ]; then
  RENDER_ROOT="$OUT"
else
  RENDER_ROOT="$ROOT"
fi

# --- контракт имени: @start... без имени либо имя == имени файла ---
for src in "${sources[@]}"; do
  name="$(basename "${src%.puml}")"
  block="$(sed -n 's/^@start[a-z]\{1,\}[[:space:]]\{1,\}\([^[:space:]]*\).*/\1/p' "$src" | head -1)"
  if [ -n "$block" ] && [ "$block" != "$name" ]; then
    echo "ERROR: ${src#"$ROOT"/}: имя блока @start = '$block' ≠ имени файла '$name' — plantuml запишет другой файл" >&2
    exit 1
  fi
done

# --- рендер по группам (одна группа = один каталог diagrams/<группа>) ---
declare -A seen=()
for src in "${sources[@]}"; do
  rel_dir="$(dirname "${src#"$ROOT"/diagrams/}")"
  [ -n "${seen[$rel_dir]:-}" ] && continue
  seen[$rel_dir]=1

  outdir="$RENDER_ROOT/diagrams/$rel_dir"
  mkdir -p "$outdir"

  group_sources=()
  for s in "${sources[@]}"; do
    [ "$(dirname "${s#"$ROOT"/diagrams/}")" = "$rel_dir" ] && group_sources+=("$s")
  done

  for fmt in svg png; do
    if ! plantuml -charset UTF-8 -failfast2 "-t$fmt" -o "$outdir" "${group_sources[@]}"; then
      echo "ERROR: plantuml -t$fmt упал на diagrams/$rel_dir" >&2
      exit 1
    fi
  done

  for s in "${group_sources[@]}"; do
    base="$(basename "${s%.puml}")"
    for ext in svg png; do
      out="$outdir/$base.$ext"
      if [ ! -s "$out" ]; then
        echo "ERROR: нет выхода $out (проверьте имя блока @start и синтаксис)" >&2
        exit 1
      fi
      if [ ! "$out" -nt "$s" ]; then
        echo "ERROR: $out не обновился (старше источника $s)" >&2
        exit 1
      fi
    done
    [ "$QUIET" = 1 ] || echo "rendered diagrams/$rel_dir/$base.{svg,png}"
  done
done

# --- --check: свежие рендеры против репозитория ---
drift=0
if [ "$CHECK" = 1 ]; then
  for src in "${sources[@]}"; do
    rel="${src#"$ROOT"/diagrams/}"
    rel_dir="$(dirname "$rel")"
    base="$(basename "${rel%.puml}")"
    for ext in svg png; do
      fresh="$RENDER_ROOT/diagrams/$rel_dir/$base.$ext"
      committed="$ROOT/diagrams/$rel_dir/$base.$ext"
      if [ ! -f "$committed" ]; then
        echo "DRIFT: нет закоммиченного diagrams/$rel_dir/$base.$ext" >&2
        drift=1
      elif ! cmp -s "$fresh" "$committed"; then
        echo "DRIFT: diagrams/$rel_dir/$base.$ext отличается от свежего рендера — запустите ./scripts/render-diagrams.sh" >&2
        drift=1
      fi
    done
  done
fi

# --- таблица WxH / шрифт / эффективный кегль на слайде + порог для 'intent: slide' ---
if command -v python3 >/dev/null 2>&1; then
  if ! python3 - "$ROOT" "$RENDER_ROOT" <<'PY'
import glob, os, re, struct, sys
from collections import Counter

root, render_root = sys.argv[1], sys.argv[2]
SLIDE_W, SLIDE_H, SLIDE_MIN_PT = 1350, 760, 9.0


def svg_metrics(path):
    with open(path, encoding="utf-8", errors="replace") as fh:
        head = fh.read(4000)
        rest = fh.read()
    svg = head + rest
    m = re.search(r'width="([\d.]+)px" height="([\d.]+)px"', head)
    if not m:
        m = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', head)
    if not m:
        return None
    w, h = float(m.group(1)), float(m.group(2))
    sizes = Counter(re.findall(r'font-size="([\d.]+)"', svg)).most_common(1)
    font = float(sizes[0][0]) if sizes else 0.0
    return w, h, font


def png_size(path):
    try:
        with open(path, "rb") as fh:
            data = fh.read(24)
        if data[:8] != b"\x89PNG\r\n\x1a\n":
            return None
        return struct.unpack(">II", data[16:24])
    except OSError:
        return None


rows, failures = [], 0
for src in sorted(glob.glob(os.path.join(root, "diagrams", "*", "*.puml"))):
    rel = os.path.relpath(src, root)
    rel_dir = os.path.dirname(os.path.relpath(src, os.path.join(root, "diagrams")))
    base = os.path.splitext(os.path.basename(src))[0]
    with open(src, encoding="utf-8", errors="replace") as fh:
        text = fh.read(4000)
    m = re.search(r"^'[ \t]*intent:[ \t]*(slide|appendix)\b", text, re.M)
    intent = m.group(1) if m else "appendix"

    svg_path = os.path.join(render_root, "diagrams", rel_dir, base + ".svg")
    png_path = os.path.join(render_root, "diagrams", rel_dir, base + ".png")
    metrics = svg_metrics(svg_path) if os.path.exists(svg_path) else None
    if not metrics:
        rows.append((rel, "нет SVG", "-", "-", "-", intent, "FAIL: SVG не найден"))
        failures += 1
        continue
    w, h, font = metrics
    png = png_size(png_path)
    eff = font * min(864.0 / w, 486.0 / h) if w and h else 0.0

    notes = []
    slide = intent == "slide"
    # plantuml отдаёт PNG на 1 px уже/ниже SVG (округление) — это норма; ловим только
    # реальное расхождение (упор в предел 4096 px по ширине, как у старого ToBe_Roadmap)
    if png and (abs(png[0] - round(w)) > 2 or abs(png[1] - round(h)) > 2):
        notes.append("PNG %dx%d ≠ SVG (сжат?)" % png)
        if slide:
            notes.append("FAIL")
    if slide:
        if w > SLIDE_W:
            notes.append("FAIL W>%d" % SLIDE_W)
        if h > SLIDE_H:
            notes.append("FAIL H>%d" % SLIDE_H)
        if eff < SLIDE_MIN_PT:
            notes.append("FAIL eff<%.1f pt" % SLIDE_MIN_PT)
        if not any(n.startswith("FAIL") for n in notes):
            notes.append("ok")
    else:
        notes.append("приложение, <9 pt — не для слайда" if eff < 9.0 else "приложение")
    if any(n.startswith("FAIL") for n in notes):
        failures += 1
    rows.append((rel, "%dx%d" % (round(w), round(h)),
                 ("%dx%d" % png) if png else "-", "%g" % font,
                 "%.1f" % eff, intent, "; ".join(notes)))

w0 = max([len(r[0]) for r in rows] + [len("файл")])
w2 = max([len(r[2]) for r in rows] + [len("SVG WxH")])
print()
print("Таблица рендеров (слайд 16:9, блок 12 × 6,75 дюйма: eff_pt = font × min(864/W, 486/H)):")
print("  %-*s  %-*s  %-11s %-5s %-7s %-9s %s" % (w0, "файл", w2, "SVG WxH", "PNG WxH",
                                                "шрифт", "eff pt", "intent", "статус"))
for r in rows:
    print("  %-*s  %-*s  %-11s %-5s %-7s %-9s %s" % (w0, r[0], w2, r[1], r[2], r[3], r[4], r[5], r[6]))
print()
sys.exit(1 if failures else 0)
PY
  then
    echo "FAIL: порог читаемости слайд-версии нарушен (W>1350 / H>760 / eff<9 pt) — см. таблицу выше" >&2
    exit 1
  fi
else
  echo "python3 не найден — таблица WxH/кегль пропущена" >&2
fi

if [ "$CHECK" = 1 ] && [ "$drift" != 0 ]; then
  echo "FAIL: рендеры в репозитории не совпадают со свежими (см. DRIFT выше)" >&2
  exit 1
fi
