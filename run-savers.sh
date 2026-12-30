#!/bin/sh
# Uses the public inputs for 004 and 005. For noncommercial research only.
set -eu
cd "$(dirname "$0")"
mkdir -p .inputs
if [ ! -f .inputs/pink.xlsx ] || [ ! -f .inputs/btc.csv ] || [ ! -f .inputs/jst.dta ] || [ ! -f .inputs/cpi.csv ]; then
    sh run-extensions.sh
fi
fetch() {
    if [ ! -f ".inputs/$1" ]; then
        curl -fsSL "$2" -o ".inputs/$1.partial"
        mv ".inputs/$1.partial" ".inputs/$1"
    fi
}
for id in CPIUFDNS CUUR0000SEHA SNDR; do
    fetch "$id.csv" "https://fred.stlouisfed.org/graph/fredgraph.csv?id=$id"
done
fetch ff.zip https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/F-F_Research_Data_Factors_CSV.zip
fetch ds.pdf https://faculty.wcas.northwestern.edu/mdo738/research/Doepke_Schneider_JPE_06.pdf
fetch rs.pdf https://www.imf.org/external/pubs/ft/wp/2015/wp1507.pdf
.venv/bin/python savers.py
.venv/bin/python saver_charts.py
.venv/bin/python verify_savers.py
