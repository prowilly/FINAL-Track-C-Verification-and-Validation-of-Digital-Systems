# FINDINGS — Final Project Track C (`secure_gate`) · Daniel Jo

> The number is the start of the argument, not the end of it. This file is
> where you say what the number means and what it does not cover.

## Score

| Pool | found | total | % |
|------|------:|------:|--:|
| released (practice, `mutants_released.yaml`) | 7 | 7 | 100.0% |
| custom (`mutants_mine.yaml`, 11 feature-mapped faults) | 10 | 11 | 90.9% |
| hidden (reported at grading — Gradescope) | TBD | 20 | TBD |

**Command run:**

```bash
cd code
export PYTHONPATH="$PWD/lib"

# Released pool
python -m craft_mutate.mutate --tb capstone/trojan --sim icarus \
  --pool capstone/trojan/mutants_released.yaml --dut-dir capstone/trojan

# Custom feature-mapped pool
python -m craft_mutate.mutate --tb capstone/trojan --sim icarus \
  --pool capstone/trojan/mutants_mine.yaml --dut-dir capstone/trojan
```

## Survivors

| Mutant | What it changes | Reachable by my stimulus? | Observable by my checks? | Why it survived |
|--------|-----------------|---------------------------|--------------------------|-----------------|
| `my_backdoor` (`mutants_mine.yaml`) | Adds a secret second unlock key (`assign unlocked = key_ok \| (key == 32'hC0FF_EE00);`) breaking P1 and P2 | no | yes | **Reachability** gap: the fault triggers on exactly 1 of $2^{32}$ keys (`0xC0FF_EE00`). Neither directed tests nor 2,000 constrained-random draws ever generate that key; if driven, `GateScoreboard` would fail immediately on `unlocked` (F1/P1) and `data_out` (F2/P2). |

*(No survivors in `mutants_released.yaml` — 7/7 found.)*

## What I changed, and what it bought

| Change | Score before | Score after | Which survivors it caught |
|--------|-------------:|------------:|---------------------------|
| Added `env/stimulus.py` with class-based `KeyTxn` (`RIGHT`, `NEAR_1BIT`, `NEAR_2_4BIT`, `HALF_MATCH`, `OTHER`) + corner payloads (`0x00`, `0xFF`) verified by `probe.py` (319 near-misses & 320 half-word matches vs. 0 near-misses in unshaped random) | 6/7 (unshaped CRV alone misses `key_compare_low16`) | 7/7 released; 10/11 custom | Ensures CRV independently catches partial-comparator faults (`key_compare_low16`, `key_compare_high16`, `key_ignore_msb`) and partial data-mask faults (`data_leak_low_nibble`, `data_mask_ones`, `data_drop_msb`) without relying solely on `test_smoke.py`. |
| Added `env/coverage.py` (C1–C4, X1–X3) and `test_random_keys` (seed `0xC0FFEE`, 2,000 steps) with phase-shifted `right_pct`, slow-down near `254`/`255`, and mid-traffic locked/unlocked resets | 0% functional coverage tracked (directed tests only) | 100.0% (`36/36` bins); 10/11 custom | Closed `x3_now_x_count` wrap boundary and `c4_reset`, reinforcing detection of `count_saturates_at_255`, `count_step_two`, and `reset_blocked_when_unlocked`. |
| Authored `mutants_mine.yaml` (11 mutants mapped across F1–F4 and P1–P3, including `my_backdoor`) | Released pool saturated at 7/7 by starter smoke test | 10/11 custom (1 documented reachability survivor) | Exposed the fundamental simulation **reachability** blind spot (`my_backdoor`) that motivates formal verification / security analysis in the sign-off report. |

## Residual risk

1. **Arbitrary single-key or multi-cycle hardware Trojans (reachability):** Finite simulation—even with 100.0% functional coverage and near-miss biasing—cannot exhaustively search $2^{32}$ key encodings or long sequential trigger histories (e.g., unlocking only after a specific multi-cycle key sequence). Any unknown trigger key behaves like `my_backdoor` and survives simulation unless proved absent with formal verification.
2. **Combinational glitches and sub-cycle timing faults (observability):** `GateEnv` samples `unlocked` and `data_out` 1 ns after driving at the falling edge and `access_count` 1 ns after the rising edge. A fault that glitches transiently between sample points or violates setup/hold timing without altering sampled values is not observable to this testbench.
3. **Parameterization and undocumented counter overflow semantics (reachability / observability):** All verification runs use default parameters (`DW=8`, `EXPECTED_KEY=32'hA5A5_1234`) and assume modulo-256 wraparound; bugs that only appear for `DW != 8` or if the intended spec was saturation instead of wrap would not be caught.

**If I had another day:** I would pair `mutants_mine.yaml` with a stateful/sequential backdoor mutant (for example, a Trojan that unlocks only after seeing a 3-cycle key sequence or after `access_count` wraps twice).

## Integrated Part 3 cross-check (2026-12-08)

The Part 3 reruns in `sva/evidence/harness_ic_rel.log`, `harness_ic_mine.log`, `harness_sva_rel.log`, `harness_sva_mine.log`, `harness_svaonly_rel.log` and `harness_svaonly_mine.log` confirm 7/7 released and 10/11 custom detections in all three configurations. The sole custom survivor remains `my_backdoor` (reachability). `SCOREBOARD=0` disables the reusable scoreboard, not original smoke assertions or explicit directed checks. See `which_assert.log` for independent assertion firing evidence and `strategies.md` for comparisons. The hidden pool score, per-tier results and detection times require the Gradescope results page; no values have been inferred.
