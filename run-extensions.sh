#!/bin/sh
# Local research only. See the data licenses and acknowledgments in audits/004.md and 005.md.
set -eu
cd "$(dirname "$0")"
mkdir -p .inputs
fetch() {
    if [ ! -f ".inputs/$1" ]; then
        curl -fsSL "$2" -o ".inputs/$1.partial"
        mv ".inputs/$1.partial" ".inputs/$1"
    fi
}
fetch jst.dta 'https://www.macrohistory.net/app/download/9834512469/JSTdatasetR6.dta?t=1720600177'
fetch pink.xlsx 'https://thedocs.worldbank.org/en/doc/5d903e848db1d1b83e0ec8f744e55570-0350012021/related/CMO-Historical-Data-Monthly.xlsx'
fetch btc.csv 'https://fred.stlouisfed.org/graph/fredgraph.csv?id=CBBTCUSD'
fetch cpi.csv 'https://fred.stlouisfed.org/graph/fredgraph.csv?id=CPIAUCNS'
.venv/bin/python extensions.py
.venv/bin/python crosscheck.py
.venv/bin/python charts.py
