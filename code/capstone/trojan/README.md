# Track C — secure_gate verification

EEE 4701 / EEE 5703, Fall 2026. Team verification of the supplied clean and planted-backdoor secure_gate RTL. Methods selected: table-driven registers and reuse, and bound SystemVerilog assertions. This README describes the validated Part 1 configuration; update it when Parts 2 and 3 are integrated.

## Reproduce

From the repository root on Eustis:

```sh
cd code
source /opt/course/cocotb-env/bin/activate
export PYTHONPATH="$PWD/lib"
make -s -C capstone/trojan SIM=icarus
```

Current expected result: seven passing tests on the clean RTL. The original smoke test uses a fixed local RNG seed `0x5EC`; the five added tests are deterministic. Planned CRV default seed is `0xC0FFEE`, with a `SEED` override; the random test is not implemented in this portion. Update the reproduction command and seed description after CRV integration.

Run the released mutation pool from `code/`:

```sh
python -m craft_mutate.mutate --tb capstone/trojan --sim icarus --pool capstone/trojan/mutants_released.yaml --dut-dir capstone/trojan
```

The original two smoke tests found 7/7 released mutants. The expanded suite's mutation result must be measured again with the updated Makefile.

Run the same test suite on the deliberately defective RTL:

```sh
make -s -C capstone/trojan SIM=icarus SIM_BUILD=sim_build_trojan DUT="$PWD/capstone/trojan/secure_gate_trojan.sv"
```

The two backdoor failures are intentional. Use separate simulator build directories for variants; the default clean build must not be replaced with a Trojan build.

## Part 1 measured evidence (2026-11-28)

| Run | Result | Reported real time |
|---|---|---|
| Original smoke suite, clean | 2/2 pass | 0.78 s |
| Original released pool | 7/7 found | Not recorded |
| Expanded directed suite, clean | 7/7 pass | 1.26 s |
| Expanded directed suite, Trojan | 5 pass / 2 fail | 1.17 s |

Five added tests: 870 checked transactions, 2673 scoreboard comparisons and two explicit pre-edge reset checks on clean RTL. See `contract_table.md` for the evidence and limitations. These are intermediate results, not a final sign-off.

## Files kept, changed, or added

- Kept: `SPEC.md`, `test_smoke.py`, `secure_gate_clean.sv`, `secure_gate_trojan.sv`, `mutants_released.yaml` and required course support files.
- Changed: `Makefile` lists both test modules by default; `vplan.md` fills the course template.
- Added: `env/__init__.py`, `env/contract.py`, `env/gate_env.py`, `test_final.py`, `contract_table.md`, this README and `.gitignore`. The guide's environment concept was adapted into distinct driver, monitor and table-driven scoreboard components; its directed example was expanded into five tests.
- Remaining: CRV, functional coverage, own mutations, mutation findings, lint, assertions, nonvacuity, strategies, contributions and final report. Supplementary formal work is optional under the chosen methods unless separately required by the instructor.

## Team integration

Part 2: create `test_random.py`, `env/stimulus.py`, `env/coverage.py`, `probe.py`, `closure.md`, `mutants_mine.yaml` and `FINDINGS.md`. Use `GateEnv(dut)`, `await env.reset()`, `await env.step(key, data)`, `env.count`, `env.steps`, and `env.watch = sample`, where `sample(key, data, count)` receives the pre-edge reference count. Update `MODULE` to `test_smoke,test_final,test_random` once that module exists. Reconcile coverage IDs, bins, reset observations and test names with `vplan.md`.

Part 3: implement bound assertions with antecedent covers, lint both supplied variants, analyze the security results, and prepare `nonvacuity.md`, `strategies.md`, `CONTRIBUTIONS.md` and `REPORT.pdf`. Extend the Makefile with the course `SVA=1` switch; preserve the default Icarus path for mutation grading. Merge the Part 1 evidence and Part 2 measured results into the report. Do not treat a passing simulation or covered assertion as an exhaustive proof.

All teammates: preserve the original DUT files, commit only relevant source and evidence, disclose AI assistance accurately, and update this document for the final integrated suite. Submit one ZIP of the contents of `code/capstone/trojan/` to Gradescope as a group, not the entire repository. Preserve required evidence and any saved counterexample trace when excluding simulation artifacts.
