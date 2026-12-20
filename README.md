# Research---pv-singlephase-voltvar-hosting
[README.md](https://github.com/user-attachments/files/36604756/README.md)
# Single-phase PV connections and Volt-VAR control: hosting capacity on six SimBench LV grids

Code, results and documentation for the manuscript *Single-Phase Photovoltaic Connections and Volt-VAR Control: A Hosting-Capacity Assessment Across Six Low-Voltage Benchmark Grids* (draft, not yet published). Author: Samuel I. Adeniyi (ORCID 0009-0005-3090-1787).

**Status: research code accompanying an unpublished draft. No DOI yet.** Results are simulations on benchmark grids without field validation.

## Question
Does the benefit of Volt-VAR inverter control, judged with a balanced three-phase model, still hold when rooftop PV is connected on random single phases?

## Layout
| Folder | Content |
|---|---|
| `src/` | Python and C code (three-phase backward/forward sweep solver `kern3.c`, balanced solver `kern.c`, experiment scripts). Run scripts from inside `src/`. |
| `results/main/` | Result CSV files behind the main tables and figures |
| `results/stage4/` | Inverter loading ratio, zero-sequence envelope and realism-check results |
| `results/diagnostics/` | Unbalance diagnostic and the OpenDSS comparison with the corrected active-power expectation |
| `results/not_in_manuscript/` | An earlier phase-selection experiment, removed from the paper (prior work exists; unreviewed) |
| `figures/` | Figures used in the manuscript |
| `docs/` | Change log, reference-verification record, AI-use disclosure, library versions used |
| `scripts/` | `smoke_test.sh` (about a minute) and `run_all.sh` (hours) |

The SimBench grids are not copied here. They download through the `simbench` Python package (grid codes `1-LV-rural1--0-sw` etc., Open Database Licence).

## Quick start
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
bash scripts/smoke_test.sh        # compile + pandapower validation
bash scripts/run_all.sh 2>&1 | tee rerun_log.txt   # full rerun, several hours
```
Needs a C compiler (gcc). Random draws use fixed seeds (0-9; 0-4 for the zero-sequence study).

## Definitions
alpha = total PV array rating / transformer rating. Hosting capacity = largest alpha with every daylight 15-minute step at or below 1.05 pu and thermal loading at or below 100% ("strict" rule). ILR = array DC rating / inverter AC rating (base case 1.2). Cables: zero-sequence impedance Z0 = 4 Z1 is a derived assumption, not measured data.

## Verification status (honest summary)
- On 2026-12-20, in a fresh Python 3.12 virtual environment, I ran `pip install -r requirements.txt`, `bash scripts/smoke_test.sh`, and `bash scripts/run_all.sh 2>&1 | tee rerun_log.txt`. The smoke test ended with `SMOKE TEST PASSED`. The full rerun exited with status 0; the complete output is in `rerun_log.txt`.
- Compilation and pandapower validation reproduced from the archived code (max difference 1.7e-5 pu).
- OpenDSS Volt-VAR comparison: voltage differences about 1e-6 pu. A 2% active-power difference in the original check came from the check's expectation ignoring reactive priority; with the corrected expectation (rural1, semiurb4 only) it is below 2e-5 of rating.
- Rerun CSV comparison against `results/`: 10 of 13 regenerated files matched exactly: `validation.csv`, `hc_all.csv`, `x1_rating.csv`, `x2_snapshot.csv`, `x6_exact.csv`, `x3b_opendss_rural1_semiurb4.csv`, `diag_vuf.csv`, `s4_real.csv`, `s4_zs.csv`, and `s4_ilr.csv`. The remaining differences are: `fixed.csv` has 24 extra rows and `hc.csv` has 48 extra rows for `semiurb5` and `urban6`, while all rows shared with the archived files match; `x3_opendss_all.csv` has the same 18 rows and values when matched by grid/step/alpha (the archived row order is different), with differences below floating-point tolerance.
- Zero-sequence data, the Volt-VAR curve (taken from a secondary source, not from the standard's table) and the ILR base case are unverified assumptions. No IEEE 1547-2018 compliance is claimed.

## AI use and authorship
The initial topic, plan, literature search, code, first simulations, figures, tables and drafts were produced by the AI system Claude (Anthropic); the author modified the code, ran simulations and reruns, analysed results and drafted parts of the manuscript. See `docs/AI_USE_DISCLOSURE.md`. Claude is not an author.

## Licences
Code: MIT (see `LICENSE`). Result files and figures: intended CC BY 4.0 (author to confirm). SimBench data: ODbL.

