# Contributions — Track C · secure_gate

**Members:** William Garland, Daniel Jo, Banmeet Singh  
**Repo:** https://github.com/prowilly/FINAL-Track-C-Verification-and-Validation-of-Digital-Systems  
**Track:** secure_gate (Track C)  
**Last updated:** 2026-12-06 — Parts 1, 2 and 3 integrated; report and shares pending

## Whole-project summary

| Member | Principal contributions | Overall share |
|---|---|---|
| William Garland | Part 1 — repository initialization and Eustis setup; baseline smoke and released mutation runs; verification plan; reusable driver, monitor, independent table-driven scoreboard and five directed contract tests; clean/Trojan comparison; contract table and README documentation. Prepared the interim sign-off report and this contribution record; owns final report, plan reconciliation and submission preparation. Evidence: `vplan.md`, `env/contract.py`, `env/gate_env.py`, directed tests in `test_final.py`, `contract_table.md`, both READMEs. | Pending team agreement |
| Daniel Jo | Part 2 — constrained-random stimulus and probe, integrated `test_random_keys`, six coverpoints and three crosses, coverage convergence and closure, custom mutation pool and survivor analysis. Reported 8/8 clean tests, 36/36 coverage bins, 7/7 released mutants and 10/11 custom mutants. Evidence: `env/stimulus.py`, `env/coverage.py`, `probe.py`, `test_final.py`, `coverage.yml`, `curve.csv`, `closure.md`, `mutants_mine.yaml`, `FINDINGS.md`. | Pending team agreement |
| Banmeet Singh | Part 3 — bound SystemVerilog checker (7 asserts: P1–P3 plus contract rules F1–F4; 11 covers), `SVA=1` Makefile flow, opt-in `SCOREBOARD=0` switch to measure the checker alone, clean/Trojan assertion runs, mutation runs with the checker bound, per-mutant first-firing analysis, lint with waivers, nonvacuity evidence and the two-strategy comparison. Reported 8/8 clean with all covers non-zero; P1 and P2 fail and P3 holds on the Trojan; checker alone 7/7 released and 10/11 custom; lint 3 warnings waived, 0 left. Evidence: `sva/checker.sv`, `sva/bind.sv`, `sva/which_assert.py`, `sva/evidence/`, `Makefile`, `env/gate_env.py` (switch only), `nonvacuity.md`, `lint.log`, `lint_waivers.vlt`, `strategies.md`. | Pending team agreement |

Contribution percentages will be agreed by all three members after Part 3 is integrated; the final shares must total 100%.

**The three things this team did (or will demonstrate after integration) that we would each defend in an interview:**

1. William's reusable reference contract and directed suite: 7/7 clean tests, 870 checked transactions, 2,673 scoreboard comparisons and two intentional Trojan failures.
2. Daniel's constrained-random coverage closure and mutation analysis: 36/36 bins by step 1,600, 400 additional soak steps, 7/7 released and 10/11 custom mutants detected; one documented reachability gap.
3. Banmeet's bound checker: all 11 covers non-zero on the clean gate; on the Trojan it separates the verdicts (P1 and P2 fail on one edge, P3 holds), and it shows that P1–P3 alone would find only 6/7 released and 5/11 custom bugs, against 7/7 and 10/11 with the added contract asserts.

## Non-code contributions

| Member | Contribution | Where it shows |
|---|---|---|
| William Garland | Repository setup, collaborator coordination, Eustis bring-up, verification planning, documentation, integration review and interim sign-off preparation | Repository history, `vplan.md`, `contract_table.md`, README files and report draft |
| Daniel Jo | Coverage convergence argument, mutation survivor classification and residual-risk documentation | `closure.md`, `FINDINGS.md` |
| Banmeet Singh | Lint waiver rationale, assertion nonvacuity analysis, the scoreboard-versus-checker timing finding, and the strategy comparison | `lint_waivers.vlt`, `nonvacuity.md`, `strategies.md` |

## AI assistance

| Where | Used for | Verified by | Where the verification shows |
|---|---|---|---|
| William — Part 1 plan and code | ChatGPT assisted with the plan, reference contract, layered environment and directed tests | William Garland | Recorded Eustis runs: 3/3 then 7/7 clean tests pass; Trojan run: 5 pass, 2 expected failures |
| William — documentation and report | ChatGPT assisted with Makefile/handoff documentation, README revisions, this contribution record and the interim report based on repository evidence | William Garland — final document review pending | `contract_table.md`, `closure.md`, `FINDINGS.md`, README files and report draft; results are team-recorded, not newly executed by AI |
| Daniel — Part 2 | AI use, if any, to be disclosed by Daniel | Pending confirmation | Pending individual disclosure and verification details |
| Banmeet — Part 3 | AI assistant used to help draft the SVA checker, Makefile switch and Part 3 docs | Banmeet Singh: reran all checks on Eustis and reviewed every file | `sva/evidence/` logs; numbers in `nonvacuity.md` and `strategies.md` |

## Attestation

- [ ] Every claim above can be traced to the repo history and measured evidence.
- [ ] This record has been maintained during the project and reconciled with the final work.
- [ ] Every member has read this file and agrees it is accurate.
- [ ] Each member has separately submitted the confidential individual peer evaluation as required by the course.

Before submission, agree overall shares, confirm Daniel's individual AI disclosure and Banmeet's Eustis rerun, and complete the attestation only when each statement is true.
