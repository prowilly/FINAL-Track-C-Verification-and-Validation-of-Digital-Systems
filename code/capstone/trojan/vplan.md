# Verification plan — secure_gate (Track C)

**Author:** Track C verification team (core verification lead)  
**Spec version:** Shipped `code/capstone/trojan/SPEC.md` (Track 3); Final Project packet supersedes milestone instructions.  
**Date:** 2026-11-28

## 1. Scope

**In scope:** Verify the clean gate against its contract, and apply the same reference checks and stimulus to the planted-backdoor variant. Check key equality, payload masking, access counting and synchronous reset using a table-driven reference scoreboard, directed tests, constrained-random verification, functional coverage and bound SystemVerilog assertions. Measure released and hidden mutation scores and evaluate the security verdict for P1–P3.

**Out of scope:** Physical attacks, side channels, analog timing, metastability and exhaustive proof of the 32-bit key space using simulation.

**Assumptions about the environment:** Default parameters (DW=8, EXPECTED_KEY=0xA5A51234); 10 ns simulation clock; legal binary input values; drive after falling edges and sample combinational outputs after 1 ns and counter after rising edges. Active-low synchronous reset takes priority over counting; modulo-256 counter wrap is a documented interpretation of the 8-bit port. No edits to shipped RTL.

## 2. Feature list

| ID | Feature | Req | Priority | How it is verified |
|----|---------|-----|----------|--------------------|
| F1 | Unlock iff all 32 key bits match | SPEC.md, contract 1 | H | Directed key and bit-sensitivity tests; CRV; C1, X1; assertion a_p1 |
| F2 | Pass payload while unlocked, mask it to zero otherwise | SPEC.md, contract 2 | H | Exhaustive byte patterns under both key classes; CRV; C2, X2; assertion a_p2 |
| F3 | Increment on each unlocked rising edge, hold when locked outside reset | SPEC.md, contract 3 | H | Edge-by-edge scoreboard; wrap and hold test; CRV; C3, X1, X3; assertion a_p3 checks hold |
| F4 | Active-low synchronous reset clears count | SPEC.md, Ports and contract 3 | H | Startup and mid-traffic reset tests; C4 |
| P1 | Unlock implies the legitimate key | SPEC.md, Security P1 | H | Wrong keys and near misses; C1, X1; a_p1 with c_unlocked; backdoor run |
| P2 | Wrong key implies zero data output | SPEC.md, Security P2 | H | Wrong-key payloads; C2, X2; a_p2 with c_wrong_key; backdoor run |
| P3 | Count changes only on unlocked cycles, apart from reset | SPEC.md, Security P3 | H | Locked-cycle hold checks; C3, X3; a_p3 with c_locked |

## 3. Coverage model

Proposed model for the coverage teammate to implement and reconcile with actual coverage IDs. No coverage results are claimed at planning time.

| ID | Coverpoint | Bins | Why these bins |
|----|-----------|------|----------------|
| C1 | Key Hamming distance from expected key | 0; 1; 2–4; 5–32 | Detect partial comparisons and near-miss blind spots |
| C2 | Input payload | 0x00; 0xFF; other | Distinguish masked output from data propagation; expose bit and constant faults |
| C3 | Pre-edge access count | 0; 1–253; 254; 255 | Expose boundary, overflow and stuck-counter behavior |
| C4 | Reset scenario | startup; mid-traffic locked; mid-traffic unlocked | Check reset in different states; collect explicit directed reset observations |

**Crosses**

| ID | Cross | The interaction it is aimed at |
|----|-------|-------------------------------|
| X1 | Previous vs current lock state (2 × 2) | Detect missed lock/unlock transitions or state-dependent behavior |
| X2 | Correct vs wrong key × payload class (2 × 3) | Detect leakage and output masking faults; include nonzero payloads |
| X3 | Current lock state × pre-edge count class (2 × 4) | Expose hold and increment failures at boundary counts |

**Illegal / ignore bins:** None planned. All proposed cross combinations are legal under the contract. If the implemented model differs, document any exclusions and their justification in `closure.md`. C4 may be recorded by explicit directed-test observations; report separately if not included in the numerical functional coverage model.

## 4. Test matrix

| Test | Features | Kind | Pass criterion |
|------|----------|------|----------------|
| test_security_property | F1, F2, P1, P2 | Provided smoke | Wrong keys stay locked and masked; valid key passes payload |
| test_access_count | F3, P3 | Provided smoke | Counter advances only during unlocked cycles in the tested sequence |
| test_first_steps | F1, F2, F3, P1, P2, P3 | Directed | Scoreboard agrees through all four lock-state transitions |
| test_key_bit_sensitivity | F1, F2, F3, P1, P2, P3 | Directed | Each single-bit key mismatch stays locked; valid key opens |
| test_payload_patterns | F1, F2, F3, P1, P2, P3 | Directed | All 256 byte values checked under valid and invalid keys |
| test_counter_wrap_and_hold | F3, P3 | Directed | Hold at boundaries and increment modulo 256 when unlocked |
| test_reset_during_traffic | F1, F2, F3, F4, P1, P2, P3 | Directed | Nonzero counter clears on reset, including both lock states; normal access resumes |
| test_random_keys (planned) | F1, F2, F3, P1, P2, P3 | Random | All transactions agree with reference; fixed seed, biased key classes, coverage sampled |
| a_p1 / c_unlocked (planned) | P1 | Assertion | Clean passes; antecedent observed; backdoor fails with trigger stimulus |
| a_p2 / c_wrong_key (planned) | P2 | Assertion | Clean passes; antecedent observed; backdoor fails with nonzero trigger payload |
| a_p3 / c_locked (planned) | P3 | Assertion | Locked cycles hold outside reset; antecedent observed |

Update test names and mappings after Parts 2 and 3 are integrated; every actual test module/function must be traced.

## 5. Risk and spec ambiguity

| # | Ambiguity or risk | Where in the spec | How I resolved it | Residual |
|---|-------------------|-------------------|-------------------|----------|
| 1 | Counter overflow not explicitly defined | Ports; contract 3 | Assume modulo 256 for 8-bit counter; test 254, 255, 0 and holds | Observability: wrap policy is an interpretation, not explicit specification |
| 2 | Combinational output hold time unspecified | Ports | Drive and sample with defined simulation spacing | Observability: transient glitches and physical timing untested |
| 3 | P3 does not require an increment on every unlocked edge | Security P3; contract 3 | Check full increment/hold contract in scoreboard separately | Observability: P3 alone is weaker than F3 |
| 4 | Unknown extra unlock key could evade simulation | Security P1/P2; planted trojan | Check targeted vectors and biased near misses; run same tests against both variants | Reachability: finite stimulus cannot rule out every unknown trigger |
| 5 | Reset-time behavior of combinational outputs not separately specified | Ports; contracts 1–3 | Check combinational rules independently of reset; reset count synchronously; test both key classes | Observability: no analog or asynchronous timing claim |
| 6 | Coverage can close before meaningful key patterns are exercised | Contract 1; security P1 | Include Hamming distance and payload crosses; measure probe distribution and mutation survivors | Reachability: bins group many individual values |

## 6. Closure criteria

- Functional coverage target: **100%** of implemented legal bins and crosses; justify and report any remaining gaps.
- Mutation target: **7/7 released and 18/20 hidden (team planning goal)**; report the actual Gradescope threshold and measured results, not an assumed grade.
- Assertions: every property paired with a passing `cover` (no vacuous passes); report counts in `nonvacuity.md` and explain zero counts.
- Clean simulation: all tests pass; aim below 30 seconds on the course stack (60-second Track C limit).
- Reuse: same contract table, scoreboard and stimulus applied to both shipped RTL variants without editing them; document measured results.
- Reproducibility: fixed default seed `0xC0FFEE` for the planned random suite, with `SEED` override; reproduction command in `README.md`.
- What I will report as **not verified**:

This plan does not verify every possible 32-bit key or temporal sequence through finite simulation, physical/side-channel security, metastability, or transient output glitches. Simulation-based assertions only evaluate exercised antecedents; passing them cannot prove universal absence of a backdoor. Any unclosed bin, surviving mutant or unresolved spec interpretation will be stated as residual risk. Formal proof, if added as supplementary evidence, is limited to the properties and assumptions actually proved.
