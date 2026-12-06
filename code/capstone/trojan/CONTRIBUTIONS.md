# Contributions — Track C · secure_gate

**Members:** William Garland, Daniel Jo, Banmeet Singh  
**Repo:** https://github.com/prowilly/FINAL-Track-C-Verification-and-Validation-of-Digital-Systems  
**Track:** secure_gate (Track C)  
**Last updated:** 2026-12-06 — Parts 1 and 2 integrated; Part 3 pending

## Whole-project summary

| Member | Principal contributions | Overall share |
|---|---|---|
| William Garland | Part 1 — repository initialization and Eustis setup; baseline smoke and released mutation runs; verification plan; reusable driver, monitor, independent table-driven scoreboard and five directed contract tests; clean/Trojan comparison; contract table and README documentation. Prepared the interim sign-off report and this contribution record; owns final report, plan reconciliation and submission preparation. Evidence: `vplan.md`, `env/contract.py`, `env/gate_env.py`, directed tests in `test_final.py`, `contract_table.md`, both READMEs. | Pending team agreement |
| Daniel Jo | Part 2 — constrained-random stimulus and probe, integrated `test_random_keys`, six coverpoints and three crosses, coverage convergence and closure, custom mutation pool and survivor analysis. Reported 8/8 clean tests, 36/36 coverage bins, 7/7 released mutants and 10/11 custom mutants. Evidence: `env/stimulus.py`, `env/coverage.py`, `probe.py`, `test_final.py`, `coverage.yml`, `curve.csv`, `closure.md`, `mutants_mine.yaml`, `FINDINGS.md`. | Pending team agreement |
| Banmeet Singh | Part 3 — assigned bound SystemVerilog assertions and covers, SVA Makefile integration, clean/Trojan assertion runs, lint and justified waivers, nonvacuity evidence and strategy evaluation. Expected artifacts: `sva/checker.sv`, `sva/bind.sv`, `Makefile`, `nonvacuity.md`, `lint.log`, conditional `lint_waivers.vlt`, `strategies.md`. Work not yet present on main as of this update; completion and measured results remain pending. | Pending completion and team agreement |

Contribution percentages will be agreed by all three members after Part 3 is integrated; the final shares must total 100%.

**The three things this team did (or will demonstrate after integration) that we would each defend in an interview:**

1. William's reusable reference contract and directed suite: 7/7 clean tests, 870 checked transactions, 2,673 scoreboard comparisons and two intentional Trojan failures.
2. Daniel's constrained-random coverage closure and mutation analysis: 36/36 bins by step 1,600, 400 additional soak steps, 7/7 released and 10/11 custom mutants detected; one documented reachability gap.
3. Banmeet's bound assertions, antecedent covers and lint/security evidence — pending implementation and measured results.

## Non-code contributions

| Member | Contribution | Where it shows |
|---|---|---|
| William Garland | Repository setup, collaborator coordination, Eustis bring-up, verification planning, documentation, integration review and interim sign-off preparation | Repository history, `vplan.md`, `contract_table.md`, README files and report draft |
| Daniel Jo | Coverage convergence argument, mutation survivor classification and residual-risk documentation | `closure.md`, `FINDINGS.md` |
| Banmeet Singh | Assigned lint waiver rationale, assertion nonvacuity analysis and strategy comparison | Pending Part 3 documentation |

## AI assistance

| Where | Used for | Verified by | Where the verification shows |
|---|---|---|---|
| William — Part 1 plan and code | ChatGPT assisted with the plan, reference contract, layered environment and directed tests | William Garland | Recorded Eustis runs: 3/3 then 7/7 clean tests pass; Trojan run: 5 pass, 2 expected failures |
| William — documentation and report | ChatGPT assisted with Makefile/handoff documentation, README revisions, this contribution record and the interim report based on repository evidence | William Garland — final document review pending | `contract_table.md`, `closure.md`, `FINDINGS.md`, README files and report draft; results are team-recorded, not newly executed by AI |
| Daniel — Part 2 | AI use, if any, to be disclosed by Daniel | Pending confirmation | Pending individual disclosure and verification details |
| Banmeet — Part 3 | AI use, if any, to be disclosed by Banmeet | Pending completion and confirmation | Pending individual disclosure and verification details |

## Attestation

- [ ] Every claim above can be traced to the repo history and measured evidence.
- [ ] This record has been maintained during the project and reconciled with the final work.
- [ ] Every member has read this file and agrees it is accurate.
- [ ] Each member has separately submitted the confidential individual peer evaluation as required by the course.

Before submission, record Banmeet's actual contributions, agree overall shares, confirm Daniel's and Banmeet's individual AI disclosures, and complete the attestation only when each statement is true.
