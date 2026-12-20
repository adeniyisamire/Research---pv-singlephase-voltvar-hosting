#!/usr/bin/env bash
# FULL RERUN. Several hours on one CPU. Keep the log: bash scripts/run_all.sh 2>&1 | tee ../rerun_log.txt
# Status: this order was executed end-to-end from a clean copy on 20 Dec 2026 (see README, "Verification status" and results/rerun_2026-12-20/).
# Some experiment scripts are resumable (they count rows in their output CSV); do not edit partial CSVs.
set -e
cd "$(dirname "$0")/../src"; mkdir -p stage4
gcc -O3 -ffast-math -shared -fPIC kern.c -o kern.so -lm
gcc -O3 -march=native -shared -fPIC kern3.c -o kern3.so -lm
python val.py                      # pandapower check -> validation.csv
python main.py && cp hc.csv hc_all.csv   # balanced hosting capacity
python x1.py 100000                # inverter rating variants
python s4_ilr.py 100000            # ILR 1.1, 1.2, 1.3
python s4_zs.py 100000             # zero-sequence envelope
python x7.py 100000                # 4.6 kW cap, single-phase loads, 2% unbalance limit
python x3.py                       # OpenDSS Volt-VAR comparison (original check)
python x3b.py                      # corrected active-power expectation (see docs)
python x6.py 100000                # exact full-year verification of the 400-step screening
python x2.py                       # snapshot analysis (contains hard-coded strict values; see change log)
python diag_vuf.py                 # unbalance diagnostic
