# Track C — secure_gate verification

**EEE 4701 / EEE 5703 | Fall 2026 | University of Central Florida**

Team verification of the supplied clean and planted-Trojan RTL. Selected methods: table-driven registers and reuse, and bound SystemVerilog assertions. This document describes the integrated directed and CRV suite; assertion and final sign-off evidence remains pending.

## Reproduce

From the repository root on Eustis:

```sh
cd code
source /opt/course/cocotb-env/bin/activate
export PYTHONPATH="$PWD/lib"
SEED=0xC0FFEE make -s -C capstone/trojan SIM=icarus
```

The Makefile runs `test_smoke,test_final`, including the CRV test `test_random_keys` within `test_final.py`. The CRV default seed is `0xC0FFEE` (override with `SEED`); it runs 2,000 steps and writes `coverage.yml` and `curve.csv`. The original smoke test uses its own fixed local RNG seed `0x5EC`.

From `code/`, run the released and custom mutation pools:

```sh
python -m craft_mutate.mutate --tb capstone/trojan --sim icarus --pool capstone/trojan/mutants_released.yaml --dut-dir capstone/trojan
python -m craft_mutate.mutate --tb capstone/trojan --sim icarus --pool capstone/trojan/mutants_mine.yaml --dut-dir capstone/trojan
```

Run the same integrated suite against the deliberately defective RTL (from `code/`):

```sh
make -s -C capstone/trojan SIM=icarus SIM_BUILD=sim_build_trojan DUT="$PWD/capstone/trojan/secure_gate_trojan.sv"
```

Failures on the planted backdoor are expected. Keep separate simulator build directories for the two variants. Record final integrated Trojan results after rerunning; the earlier seven-test result below predates CRV.

## Recorded evidence

| Run | Result |
| --- | --- |
| Original smoke, clean | 2/2 passed (0.78 s) |
| Expanded directed suite, clean | 7/7 passed (1.26 s) |
| Expanded directed suite, Trojan | 5 passed / 2 expected failures (1.17 s) |
| Integrated directed + CRV suite, clean | 8/8 passed (18.68 s) |
| Functional coverage | 36/36 bins; 100% by step 1,600, followed by 400 soak steps |
| Released mutation pool | 7/7 detected |
| Custom mutation pool | 10/11 detected |
| Hidden mutation pool | Pending Gradescope evidence |

Part 1's five added tests recorded 870 checked transactions, 2,673 scoreboard comparisons and two explicit pre-edge reset checks. See [contract_table.md](contract_table.md), [closure.md](closure.md), [coverage.yml](coverage.yml), [curve.csv](curve.csv) and [FINDINGS.md](FINDINGS.md) for team-reported measurements and limitations.

The custom survivor is a reachability gap. Finite simulation, even with all functional bins closed, cannot prove that every unauthorized key or temporal trigger is rejected.

## Files kept, changed or added

- Kept: `SPEC.md`, `test_smoke.py`, `secure_gate_clean.sv`, `secure_gate_trojan.sv`, `mutants_released.yaml` and course support files.
- Changed: `Makefile` selects both test modules; `vplan.md` adapts the course template; `test_final.py` now contains five directed tests and one CRV test.
- Added: `env/` (contract, driver/monitor/scoreboard, stimulus and coverage), `contract_table.md`, `probe.py`, `closure.md`, `coverage.yml`, `curve.csv`, `mutants_mine.yaml`, `FINDINGS.md`, `CONTRIBUTIONS.md`, this README and `.gitignore`.

## Final integration checklist

- Implement `sva/checker.sv` and `sva/bind.sv`, with P1–P3 and antecedent covers; enable the Verilator assertion flow using `SVA=1` without breaking default Icarus mutation runs.
- Record clean and Trojan assertion results in `nonvacuity.md`, including cover counts and limitations.
- Lint both RTL variants separately and retain `lint.log`; provide `lint_waivers.vlt` if necessary.
- Complete `strategies.md` comparing the measured results of reuse and assertions; formal verification is supplementary under the selected methods.
- Reconcile `vplan.md` and `CONTRIBUTIONS.md` with actual tests, team names, shares, work and AI disclosures.
- Record hidden-pool Gradescope results, rerun the final integrated suite and complete `REPORT.pdf` (maximum four pages) with verdict, dashboard and residual risks.

## Submission

Submit one ZIP of the contents of this directory to Gradescope as a group, not the entire repository. From `code/`:

```sh
cd capstone/trojan
zip -r ../track-c-upload.zip . -x 'sim_build*' '*__pycache__*' 'results.xml' '*.vcd' '*.fst' '*.pyc'
```

Preserve required evidence and any intentionally saved trace when excluding generated simulator artifacts. Confirm the archive contains all required deliverables at its root. The last Gradescope upload is the graded submission; complete individual peer evaluations separately.

Passing simulation and exercised assertions are not an exhaustive security proof. Do not declare final sign-off until the evidence has been reconciled and reviewed.
