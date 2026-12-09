# Verification plan — secure_gate (Track C)

**Authors:** William Garland, Daniel Jo, Banmeet Singh  
**Spec version:** Shipped `code/capstone/trojan/SPEC.md` (Track 3); Final Project packet supersedes milestone instructions.  
**Date:** 2026-12-08 (integrated revision)

## 1. Scope

**In scope:** Verify the clean gate against its contract, and apply the same reference checks and stimulus to the planted-backdoor variant. Check key equality, payload masking, access counting and synchronous reset using a table-driven reference scoreboard, directed tests, constrained-random verification, functional coverage and bound SystemVerilog assertions. Measure released and hidden mutation scores and evaluate the security verdict for P1–P3.

**Out of scope:** Physical attacks, side channels, analog timing, metastability and exhaustive proof of the 32-bit key space using simulation.

**Assumptions about the environment:** Default parameters (DW=8, EXPECTED_KEY=0xA5A51234); 10 ns simulation clock; legal binary input values; drive after falling edges and sample combinational outputs after 1 ns and counter after rising edges. Active-low synchronous reset takes priority over counting; modulo-256 counter wrap is a documented interpretation of the 8-bit port. No edits to shipped RTL.

## 2. Feature list

| ID | Feature | Req | Priority | How it is verified |
|----|---------|-----|----------|--------------------|
| F1 | Unlock iff all 32 key bits match | SPEC.md, contract 1 | H | Directed key and bit-sensitivity tests; CRV; C1, X1; assertion a_p1_no_backdoor |
| F2 | Pass payload while unlocked, mask it to zero otherwise | SPEC.md, contract 2 | H | Exhaustive byte patterns under both key classes; CRV; C2, X2; assertion a_p2_no_leak |
| F3 | Increment on each unlocked rising edge, hold when locked outside reset | SPEC.md, contract 3 | H | Edge-by-edge scoreboard; wrap and hold test; CRV; C3, X1, X3; assertions a_p3_count_holds and a_f3_count_increments |
| F4 | Active-low synchronous reset clears count | SPEC.md, Ports and contract 3 | H | Startup and mid-traffic reset tests; C4 |
| P1 | Unlock implies the legitimate key | SPEC.md, Security P1 | H | Wrong keys and near misses; C1, X1; a_p1_no_backdoor with c_unlocked; backdoor run |
| P2 | Wrong key implies zero data output | SPEC.md, Security P2 | H | Wrong-key payloads; C2, X2; a_p2_no_leak with c_wrong_key; backdoor run |
| P3 | Count changes only on unlocked cycles, apart from reset | SPEC.md, Security P3 | H | Locked-cycle hold checks; C3, X3; a_p3_count_holds with c_locked |

## 3. Coverage model

Implemented model in `env/coverage.py`: 18 coverpoint bins and 18 cross bins. Recorded closure: 36/36 at step 1,600; 400 additional soak steps. See `closure.md` and `coverage.yml`.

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

**Illegal / ignore bins:** None; all 36 bins are legal. C4 is included in numerical functional coverage. Additional coverpoints `before` and `now` each have locked/unlocked bins. Implemented crosses are `x1_before_x_now` (4/4, step 20), `x2_now_x_payload` (6/6, step 100) and `x3_now_x_count` (8/8, step 500).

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
| test_random_keys | F1, F2, F3, F4, P1, P2, P3 | Random | All transactions agree with reference; fixed seed, biased key classes, coverage sampled |
| a_p1_no_backdoor / c_unlocked | P1 | Assertion | Clean passes; antecedent observed; backdoor fails with trigger stimulus |
| a_p2_no_leak / c_wrong_key | P2 | Assertion | Clean passes; antecedent observed; backdoor fails with nonzero trigger payload |
| a_p3_count_holds / c_locked | P3 | Assertion | Locked cycles hold outside reset; antecedent observed |

| a_f1_right_key_unlocks / c_right_key | F1 | Assertion | Legitimate key unlocks |
| a_f2_pass_through / c_unlocked | F2 | Assertion | Unlocked payload passes unchanged |
| a_f3_count_increments / c_unlocked | F3 | Assertion | Exactly one increment modulo 256 |
| a_f4_reset_clears / c_in_reset | F4 | Assertion | Synchronous reset clears count |

Additional covers: `c_near_1bit`, `c_near_2to4`, `c_wrong_key_data`, `c_wrap`, `c_hold_at_255`, `c_mid_reset`. All 11 distinct covers were nonzero in the clean run; shared antecedent covers serve multiple assertions.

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
- Reproducibility: fixed default seed `0xC0FFEE` for the implemented random suite, with `SEED` override; reproduction command in `README.md`.
- What I will report as **not verified**:

This plan does not verify every possible 32-bit key or temporal sequence through finite simulation, physical/side-channel security, metastability, or transient output glitches. Simulation-based assertions only evaluate exercised antecedents; passing them cannot prove universal absence of a backdoor. Any unclosed bin, surviving mutant or unresolved spec interpretation will be stated as residual risk. Formal proof, if added as supplementary evidence, is limited to the properties and assumptions actually proved.

## 7. Integrated closure status

| Criterion | Recorded result | Evidence |
|---|---|---|
| Clean simulation | 8/8 Icarus (28.83 s Part 3 rerun); 8/8 Verilator SVA (32.15 s) | `strategies.md`, `sva/evidence/sva_clean.log` |
| Trojan simulation | 6/8 Icarus; two expected failures | `sva/evidence/icarus_trojan.log` |
| Coverage | 36/36; all crosses closed | `closure.md` |
| Released/custom mutants | 7/7 and 10/11, both scoreboard and SVA-enabled configurations | `FINDINGS.md`, `sva/evidence/` |
| Hidden pool | Pending Gradescope; planning target 18/20 not a measured result | Gradescope results required |
| Assertions | 7 hold on clean; 11/11 covers nonzero; Trojan P1/P2 fail, P3 holds | `nonvacuity.md`, `sva/evidence/` |
| Lint | 3 filename warnings waived, 0 remaining | `lint.log`, `lint_waivers.vlt` |

`SCOREBOARD=0` disables only the reusable Python comparison loop; original smoke assertions and explicit directed checks remain active. It is an opt-in diagnostic, not the grading default. The clean sign-off is qualified by finite stimulus, untested parameters, reset/timing limitations, the custom survivor and the pending hidden pool. The planted variant is NO-GO. No formal proof is claimed.
