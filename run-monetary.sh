#!/bin/sh
set -eu
cd "$(dirname "$0")"
mkdir -p .inputs
if [ ! -f .inputs/money.pdf ]; then
    curl -fsSL 'https://drphilipshaw.com/Protected/Some%20Monetary%20Facts.pdf' -o .inputs/money.pdf
fi
.venv/bin/python monetary.py
