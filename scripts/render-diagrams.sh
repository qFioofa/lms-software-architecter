#!/usr/bin/env bash
# Пересобирает SVG и PNG рядом с каждым diagrams/*/*.puml
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

if ! command -v plantuml >/dev/null 2>&1; then
  echo "plantuml not found in PATH (нужен пакет plantuml)" >&2
  exit 1
fi

shopt -s nullglob
sources=("$ROOT"/diagrams/*/*.puml)
if [ ${#sources[@]} -eq 0 ]; then
  echo "No .puml files found under $ROOT/diagrams" >&2
  exit 1
fi

for src in "${sources[@]}"; do
  echo "rendering ${src#"$ROOT"/}"
  plantuml -charset UTF-8 -tsvg "$src"
  plantuml -charset UTF-8 -tpng "$src"
done
