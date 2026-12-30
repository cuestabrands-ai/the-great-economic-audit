#!/bin/sh
set -eu
cd "$(dirname "$0")"
mkdir -p .tools .inputs
checkout() {
  dir=".tools/$1"
  if [ ! -d "$dir/.git" ]; then
    git init -q "$dir"
    git -C "$dir" fetch --depth 1 "https://github.com/$2.git" "$3"
    git -C "$dir" checkout -q --detach FETCH_HEAD
  fi
  test "$(git -C "$dir" rev-parse HEAD)" = "$3"
}
checkout editor MetaEconomics/AIDataEditorWorkflow 3ca2fa765dc796a9a55f42ce2b2f57ddba89ba77
checkout spec gsekeres/agentic-specification-search 6a19bf3c70357a21eaecb205bf1c29e56ed6d805
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.lock -e .tools/editor
curl -fsSL https://raw.githubusercontent.com/svmiller/reinhart-rogoff/df65a65598badf201efa358b882516204f64dc39/RR-processed.csv -o .inputs/data.csv
.venv/bin/python audit.py
