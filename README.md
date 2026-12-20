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

## Verification status
- **Clean-start rerun (20 Dec 2026):** the pipeline in `scripts/run_all.sh` was rerun from a fresh copy of this repository (kernels recompiled, pinned libraries, same seeds, 2 CPU cores, about 40 minutes) by the AI assistant in its sandbox (timings in the author's own log differ, as expected on other hardware). Every rerun result file matched the archived one exactly (maximum absolute difference 0): balanced hosting capacity, rating variants, ILR cases, zero-sequence envelope, realism checks, screening-versus-exact check (48/48), OpenDSS comparison, unbalance diagnostic and snapshot. Details and logs: `results/rerun_2026-12-20/`. This shows repeatability on one platform; it is not an independent test of the method. The author then repeated the run on his own computer; his log is in `results/author_rerun_2026-12-20/rerun_log.txt`. It shows the same pipeline running to completion, with the printed validation table, OpenDSS rows and unbalance diagnostic equal to the assistant's run (the log holds printed output only; the author's result CSV files were not committed or compared file by file).
- **Not rerun:** `exp3.py`/`anal3.py` (earlier experiments with nameplate-rated inverters, files `results/main/u_*.csv`, superseded) and the phase-selection experiment (`results/not_in_manuscript/`, not in the paper).
- pandapower validation: max difference 1.7e-5 pu.
- OpenDSS Volt-VAR comparison (18 steps, six grids): voltage differences about 1e-6 pu. The original check showed active-power differences up to 2% of rating in two steps; this came from the check ignoring reactive priority. With the corrected expectation (`x3b.py`) all 18 steps agree within 1.0e-5 of rating.
- Unbalance diagnostic (`diag_vuf.py`, 36 cases): voltage unbalance factor at hosting capacity 0.3-1.2%; the 1.05 pu limit binds first in 34 of 36 cases.
- Unverified assumptions: zero-sequence impedance (Z0 = 4 Z1, derived; envelope varied), the Volt-VAR curve (checked against a secondary source quoting IEEE 1547-2018 Table 8, not the standard) and the ILR 1.2 base case. No IEEE 1547-2018 compliance is claimed.

## AI use and authorship
The initial topic, plan, literature search, code, first simulations, figures, tables and drafts were produced by the AI system Claude (Anthropic); the author modified the code, ran simulations and reruns, analysed results and drafted parts of the manuscript. See `docs/AI_USE_DISCLOSURE.md`. Claude is not an author.

## Licences
Code: MIT (see `LICENSE`). Result files and figures: intended CC BY 4.0 (author to confirm). SimBench data: ODbL.
