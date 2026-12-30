#!/bin/sh
set -eu
cd "$(dirname "$0")"
for file in jst.dta cpi.csv btc.csv pink.xlsx; do
    if [ ! -f ".inputs/$file" ]; then
        sh run-extensions.sh
        break
    fi
done
.venv/bin/python cycles.py
.venv/bin/python check_cycles.py
.venv/bin/python cycle_report.py
