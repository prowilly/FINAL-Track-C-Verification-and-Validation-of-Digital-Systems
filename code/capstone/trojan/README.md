# Track C — secure_gate verification

**EEE 4701 / EEE 5703 | Fall 2026 | University of Central Florida**

Team verification of the supplied clean and planted-Trojan RTL. Selected methods: table-driven registers and reuse, and bound SystemVerilog assertions. This document describes the integrated directed and CRV suite, the bound assertion checker and lint; hidden-pool results and the final sign-off report remain pending.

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

Failures on the planted backdoor are expected. Keep separate simulator build directories for the two variants.

Run the bound SVA checker (Verilator; default runs stay on Icarus), from `code/`:

```sh
make -s -C capstone/trojan SVA=1                                                  # clean gate
python demos/wk07-s1-sva/show_covers.py capstone/trojan/coverage.dat             # cover counts
SCOREBOARD=0 make -s -C capstone/trojan SVA=1 DUT="$PWD/capstone/trojan/secure_gate_trojan.sv" \
    PLUSARGS=+verilator+error+limit+1000                                          # checker alone, trojan
SVA=1 python -m craft_mutate.mutate --tb capstone/trojan --sim verilator --timeout 300 \
    --pool capstone/trojan/mutants_mine.yaml --dut-dir capstone/trojan            # harness with checker
```

`SCOREBOARD=0` (default on) turns the Python comparisons off so the checker is measured alone on the same stimulus. Lint, from `capstone/trojan/`: `verilator --lint-only -Wall --top-module secure_gate lint_waivers.vlt secure_gate_clean.sv` (and the same for the Trojan file); results in `lint.log`.

## Recorded evidence

| Run | Result |
| --- | --- |
| Original smoke, clean | 2/2 passed (0.78 s) |
| Expanded directed suite, clean | 7/7 passed (1.26 s) |
| Expanded directed suite, Trojan | 5 passed / 2 expected failures (1.17 s) |
| Integrated directed + CRV suite, clean | 8/8 passed (18.68 s team-recorded; 26–29 s in the Part 3 rerun) |
| Integrated suite, Trojan (Icarus) | 6 passed / 2 expected failures, both on key `0xDEADBEEF` |
| Bound SVA checker, clean (`SVA=1`) | 8/8 passed; 7 asserts hold; all 11 covers non-zero (`nonvacuity.md`) |
| Bound SVA checker alone, Trojan | P1 and P2 fail at 1042 ns on `0xDEADBEEF`; P3 holds |
| Released pool, checker alone (`SVA=1 SCOREBOARD=0`) | 7/7 detected |
| Custom pool, checker alone | 10/11 detected (`my_backdoor` survives) |
| Lint (`-Wall`) | 3 DECLFILENAME warnings, all waived with reasons; 0 left |
| Functional coverage | 36/36 bins; 100% by step 1,600, followed by 400 soak steps |
| Released mutation pool | 7/7 detected |
| Custom mutation pool | 10/11 detected |
| Hidden mutation pool | Pending Gradescope evidence |

Part 1's five added tests recorded 870 checked transactions, 2,673 scoreboard comparisons and two explicit pre-edge reset checks. See [contract_table.md](contract_table.md), [closure.md](closure.md), [coverage.yml](coverage.yml), [curve.csv](curve.csv) and [FINDINGS.md](FINDINGS.md) for team-reported measurements and limitations.

The custom survivor is a reachability gap. Finite simulation, even with all functional bins closed, cannot prove that every unauthorized key or temporal trigger is rejected.

## Files kept, changed or added

- Kept: `SPEC.md`, `test_smoke.py`, `secure_gate_clean.sv`, `secure_gate_trojan.sv`, `mutants_released.yaml` and course support files.
- Changed: `Makefile` selects both test modules and adds the `SVA=1` switch; `vplan.md` adapts the course template; `test_final.py` now contains five directed tests and one CRV test; `env/gate_env.py` adds the opt-in `SCOREBOARD=0` switch (default unchanged).
- Added: `env/` (contract, driver/monitor/scoreboard, stimulus and coverage), `contract_table.md`, `probe.py`, `closure.md`, `coverage.yml`, `curve.csv`, `mutants_mine.yaml`, `FINDINGS.md`, `CONTRIBUTIONS.md`, this README and `.gitignore`; Part 3: `sva/checker.sv`, `sva/bind.sv`, `sva/which_assert.py`, `sva/evidence/`, `nonvacuity.md`, `strategies.md`, `lint.log`, `lint_waivers.vlt`.

## Final integration checklist

- [x] `sva/checker.sv` and `sva/bind.sv` with P1–P3, F1–F4 and antecedent covers; `SVA=1` Verilator flow; default Icarus runs unchanged.
- [x] Clean and Trojan assertion results in `nonvacuity.md`, with cover counts and limitations.
- [x] Lint of both RTL variants in `lint.log`, with `lint_waivers.vlt`.
- [x] `strategies.md` comparing the measured results of reuse and assertions.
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
