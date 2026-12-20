#!/usr/bin/env bash
# about 1 minute. Compiles the C kernels and reproduces the pandapower validation.
# Expected: max_abs_err_pu about 1.2e-5 to 1.7e-5 for all six grids (see results/main/validation.csv).
set -e
cd "$(dirname "$0")/../src"
gcc -O3 -ffast-math -shared -fPIC kern.c -o kern.so -lm
gcc -O3 -march=native -shared -fPIC kern3.c -o kern3.so -lm
python val.py
python -c "import pandas as pd; v=pd.read_csv('validation.csv'); print(v[['grid','max_abs_err_pu']]); assert v.max_abs_err_pu.max()<5e-5"
echo SMOKE TEST PASSED
