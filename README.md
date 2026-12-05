# Verification and Validation of Digital Systems
## Final Project — Track C: `secure_gate`

**University of Central Florida | EEE 4701 / EEE 5703 | Fall 2026**

This team project verifies a supplied hardware access-control gate against its specification and evaluates a deliberately planted hardware Trojan. The objective is an evidence-based sign-off, rather than a claim of correctness based solely on passing tests.

## Design under verification

The gate accepts a 32-bit key and a data payload. Access is permitted only for the expected key; otherwise the output must be masked to zero. An 8-bit counter records unlocked clock cycles and is cleared by synchronous active-low reset.

The same verification environment is used for the supplied clean and Trojan RTL variants without modifying either design.

| Property | Verification objective |
| --- | --- |
| P1 — No backdoor | Access is granted only for the legitimate key. |
| P2 — No leakage | An incorrect key cannot expose the input data. |
| P3 — Counter integrity | Locked cycles do not advance the counter, apart from reset behavior. |

## Verification approach

- **Contract-driven verification and reuse:** A reusable driver, monitor and table-driven scoreboard check key comparison, data masking, counting and reset.
- **Directed tests:** Lock transitions, every individual key-bit mismatch, all 256 payload values in both lock states, counter wraparound and mid-traffic reset.
- **Constrained-random verification:** Biased key classes and payloads, 2,000 transactions, functional coverage and coverage convergence.
- **Mutation analysis:** Released and custom mutant pools with analysis of surviving faults.
- **Bound SystemVerilog assertions:** The second selected verification method; implementation and nonvacuity evidence remain pending in the current repository.

## Recorded verification results

| Metric | Recorded result |
| --- | --- |
| Integrated clean simulation | 8/8 tests passed (18.68 s reported) |
| Functional coverage | 36/36 bins (100%) |
| Previous/current lock-state cross | 4/4 |
| Lock state / payload cross | 6/6 |
| Lock state / counter cross | 8/8 |
| Coverage closure | 1,600 random steps; 400 additional soak steps |
| Released mutation pool | 7/7 detected (100%) |
| Custom mutation pool | 10/11 detected (90.9%) |
| Hidden mutation pool | Pending Gradescope results |
| Earlier directed suite on Trojan RTL | 5 passed, 2 expected failures (7 tests total) |
| Lint / SVA / final sign-off | Pending |

Results above are the team's recorded evidence in [closure.md](code/capstone/trojan/closure.md), [FINDINGS.md](code/capstone/trojan/FINDINGS.md) and the intermediate [contract table](code/capstone/trojan/contract_table.md). The Trojan result predates CRV integration; a final integrated run has not been documented. The custom survivor illustrates a reachability gap: 100% functional coverage does not establish the absence of arbitrary backdoors.

## Reproduce on UCF Eustis

From the repository root:

```bash
cd code
source /opt/course/cocotb-env/bin/activate
export PYTHONPATH="$PWD/lib"
SEED=0xC0FFEE make -s -C capstone/trojan SIM=icarus
```

The constrained-random test is in `test_final.py`; no separate `test_random.py` is required. The default seed is `0xC0FFEE` and may be overridden using `SEED`. See the [Track C README](code/capstone/trojan/README.md) for mutation commands, the alternate RTL run and submission details.

## Repository guide

| File or directory | Purpose |
| --- | --- |
| [Track C project](code/capstone/trojan/) | Main verification and submission directory |
| [Specification](code/capstone/trojan/SPEC.md) | DUT contract and security properties |
| [Verification plan](code/capstone/trojan/vplan.md) | Requirements traceability and closure criteria |
| [Verification environment](code/capstone/trojan/env/) | Driver, monitor, scoreboard, stimulus and coverage |
| [Directed and random tests](code/capstone/trojan/test_final.py) | Integrated contract and CRV tests |
| [Contract table](code/capstone/trojan/contract_table.md) | Table-driven verification and reuse evidence |
| [Coverage closure](code/capstone/trojan/closure.md) | Coverage results, convergence and limitations |
| [Coverage data](code/capstone/trojan/coverage.yml) / [curve](code/capstone/trojan/curve.csv) | Recorded coverage evidence |
| [Mutation findings](code/capstone/trojan/FINDINGS.md) | Mutation scores, survivor and residual risk |
| [Contributions](code/capstone/trojan/CONTRIBUTIONS.md) | Team contribution record (pending final reconciliation) |
| [Dependencies](code/requirements.txt) | Course Python dependencies |

## Final integration and sign-off

The directed verification, CRV, coverage and mutation-study artifacts are present. The final assertion checker and bind file, SVA Makefile support, nonvacuity evidence, lint log and any necessary waivers, strategy evaluation, final report and contribution reconciliation remain to be integrated. Update the verification plan and record the final clean/Trojan and Gradescope results before making the final sign-off decision.

The team submission is one ZIP containing the contents of `code/capstone/trojan/`, with its deliverables at the archive root. The final report is limited to four pages. Consult the course instructions for the final submission and individual peer evaluations.

## Licensing

The course starter materials retain their supplied licenses: [MIT](LICENSE-MIT.txt) and [text license](LICENSE-TEXT.txt).

## AI Disclosure

ChatGPT was used to assist with verification planning, testbench and test development, troubleshooting, and project documentation, including this README. The team is responsible for reviewing the generated material, validating implementation and results against the specification, and documenting individual AI-assisted contributions in [CONTRIBUTIONS.md](code/capstone/trojan/CONTRIBUTIONS.md). Reported verification results are based on recorded team test runs, not AI-generated estimates.
