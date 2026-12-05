# Coverage closure — secure_gate (Track C) · Daniel Jo

> Coverage is a measure of what you *looked at*, never of what is *correct*.
> A closed model with a weak checker reports 100% and proves nothing. This file
> is the argument that your number means something — and the honest list of
> what it still cannot mean.

## 1. The number

| Metric | Value |
|---|---|
| Coverpoints closed | 6 / 6 (18 / 18 bins: `before`, `now`, `c1_key_hamming`, `c2_payload`, `c3_count`, `c4_reset`) |
| Cross `gate.x1_before_x_now` closed | 4 / 4 bins (closed by step 20) |
| Cross `gate.x2_now_x_payload` closed | 6 / 6 bins (closed by step 100) |
| Cross `gate.x3_now_x_count` closed | 8 / 8 bins (closed by step 500) |
| Overall model (`gate`) | 36 / 36 bins |
| Target declared in vplan | 100% |
| Reached | 100.0% |
| Vectors to closure | 1,600 random steps (seed `0xC0FFEE`) |
| Vectors soaked past closure | 400 random steps (steps 1,601–2,000) |

**How the report was produced:**

```bash
cd code
export PYTHONPATH="$PWD/lib"
SEED=0xC0FFEE make -s -C capstone/trojan SIM=icarus
# test_random_keys calls coverage_db.report_coverage(..., bins=True)
# and exports coverage.yml and curve.csv
```

## 2. The convergence argument

**Shape of the curve (from `curve.csv`, seed `0xC0FFEE`):**

| Step | Total (`gate`) | `x1_before_x_now` | `x2_now_x_payload` | `x3_now_x_count` | Milestone |
|-----:|---------------:|------------------:|-------------------:|-----------------:|-----------|
| 1 | 25.0% | 25.0% | 16.7% | 12.5% | Initial step and startup reset sampled |
| 2 | 41.7% | 50.0% | 33.3% | 25.0% | Rapid early climb on basic states |
| 5 | 52.8% | 75.0% | 33.3% | 37.5% | Near-miss and general wrong keys hit |
| 20 | 63.9% | 100.0% | 50.0% | 50.0% | `x1_before_x_now` (4/4) closes |
| 50 | 75.0% | 100.0% | 83.3% | 50.0% | Most payload corners covered |
| 100 | 77.8% | 100.0% | 100.0% | 50.0% | `x2_now_x_payload` (6/6) closes; plateau begins |
| 400 | 77.8% | 100.0% | 100.0% | 50.0% | Counter still climbing toward 254/255 |
| 500 | 94.4% | 100.0% | 100.0% | 100.0% | Counter hits 254, 255, and wraps; `x3` (8/8) closes |
| 1,100 | 94.4% | 100.0% | 100.0% | 100.0% | Plateau waiting for scheduled mid-traffic resets |
| 1,200 | 97.2% | 100.0% | 100.0% | 100.0% | `c4_reset: mid_locked` hit (35/36 bins) |
| 1,600 | 100.0% | 100.0% | 100.0% | 100.0% | `c4_reset: mid_unlocked` hit (36/36 bins) |
| 2,000 | 100.0% | 100.0% | 100.0% | 100.0% | 400 soak steps completed |

Coverage rose quickly to 77.8% (28/36 bins) by step 100 because lock-state transitions, Hamming-distance classes, and weighted `0x00`/`0xFF` payload corners are single-cycle events with high constrained weights (`probe.py` verified 166 1-bit mismatches, 153 2–4-bit mismatches, 169 low-16 matches, 151 high-16 matches, and 400 corner payloads across 2,000 draws). The curve then flatlined at 77.8% from step 100 to step 400 while `access_count` accumulated the 254 unlocked cycles required to reach the upper counter boundary. Between steps 400 and 500, crossing 254 and 255 closed `c3_count` and all remaining `x3_now_x_count` bins, jumping overall coverage to 94.4% (34/36). The final two bins (`c4_reset: mid_locked` and `mid_unlocked`) closed at steps 1,200 and 1,600 after multiple wraps.

**The last bins to close, and what it took:**

| Bin | Why it was rare | What I changed to hit it |
|-----|-----------------|--------------------------|
| `gate.c1_key_hamming` (`1`, `2-4`) | Uniform 32-bit random keys have probability $\approx 10^{-8}$ of differing by 1–4 bits (0 of 2,000 in an unshaped generator). | Added explicit `NEAR_1BIT`, `NEAR_2_4BIT`, and `HALF_MATCH` classes in `env/stimulus.py` with `vsc.solve_order(self.roll, self.kind)` and verified counts with `probe.py` before simulating. |
| `gate.x3_now_x_count` at `254` and `255` (both locked and unlocked) | Reaching `254`/`255` requires $\ge 254$ unlocked cycles, and staying locked at `254`/`255` is easily skipped when `right_pct` is high. | Alternated `right_pct` between 70% and 30% every 200 steps to climb past 255, and temporarily lowered `right_pct` to 35% whenever `env.count in (254, 255)` so both locked-hold and unlocked-wrap bins closed cleanly (`locked/254`: 5 hits, `locked/255`: 2 hits, `unlocked/254`: 2 hits, `unlocked/255`: 2 hits). |
| `gate.c4_reset` (`mid_locked`, `mid_unlocked`) | Startup reset alone never checks clearing a nonzero counter while traffic is active. | Triggered mid-traffic `env.reset(key=0, ...)` at step 1,200 and `env.reset(key=EXPECTED_KEY, ...)` at step 1,600 while `env.count > 0`, resetting `last["key"]` and sampling `c4_reset`. |

**Why I stopped where I stopped:**

Stopping at 2,000 steps keeps the entire 8-test suite at `18.68 s` total (`18.05 s` for `test_random_keys`), while providing 400 soak steps after 100.0% closure (steps 1,601–2,000). Soaking past closure lets `access_count` resume from 0 after the step-1,600 mid-traffic unlocked reset and accumulate roughly 200 more unlocked increments with mixed key classes and payloads, ensuring post-reset recovery and delayed state-corruption faults remain observable.

## 3. Bin justification

| Bin | illegal / ignore | The claim | Authority (spec line, or the argument) |
|-----|------------------|-----------|----------------------------------------|
| None | N/A | No bins were marked `illegal` or `ignore`. All 36 bins across the 6 coverpoints and 3 crosses are legal under `SPEC.md`. | `SPEC.md` Contracts 1–3 and Ports: every combination of previous/current lock state, key Hamming class, payload value, pre-edge count (`0..255`), and synchronous reset state is reachable and permitted. |

**Corner bins that are legal and must be covered, not excluded:**

* `(locked, 255)` and `(unlocked, 255)` in `gate.x3_now_x_count`: holding at 255 while locked and wrapping from 255 to 0 while unlocked are both legal behaviors and catch counter-saturation and lock-hold faults (`count_saturates_at_255`).
* `(locked, 0xFF)` and `(unlocked, 0x00)` in `gate.x2_now_x_payload`: driving nonzero data while locked tests masking (`P2`), while driving `0x00` while unlocked confirms zero payloads are not confused with locked state.
* `mid_unlocked` in `gate.c4_reset`: asserting synchronous `rst_n = 0` while `key == EXPECTED_KEY` is legal and catches reset-priority faults (`reset_blocked_when_unlocked`).

## 4. What the cross is aimed at

Our model implements three crosses from `vplan.md`:

* **`gate.x1_before_x_now` (4 bins):** targets state-dependent lock/unlock bugs such as sticky unlock latches, missed lock transitions after an unlocked cycle, or failure to re-unlock on consecutive valid keys.
* **`gate.x2_now_x_payload` (6 bins):** targets data-masking and data-path faults such as leaking nonzero bytes (`0xFF`, `other`) while locked (`P2`) or dropping bits/forcing `0x00` while unlocked (`F2`).
* **`gate.x3_now_x_count` (8 bins):** targets counter boundary faults—saturating at 255 instead of wrapping, failing to hold at `0`/`254`/`255` when locked (`P3`), or skipping increments across wraparound (`F3`).

**A bug these crosses would *not* see, even fully closed:**

A secret single-key backdoor such as `key == 32'hC0FF_EE00` (or `0xDEADBEEF`) falls inside the coarse `5-32` Hamming-distance bin alongside $\sim 4.29 \times 10^9$ other wrong keys. Hitting 671 samples in `5-32` closes every coverpoint and cross to 100.0% while still having a $1$-in-$2^{32}$ chance per draw of ever exercising the backdoor key.

## 5. Coverage vs. correctness — the blind spots

My model is closed at 100.0% (36/36 bins) and my 8-test suite is green. That still establishes nothing about:

1. **Exhaustive absence of arbitrary 32-bit backdoor keys (reachability):** `gate.c1_key_hamming` partitions $2^{32}$ keys into four coarse buckets. A hidden key like `0xC0FF_EE00` (`my_backdoor`) or an unknown multi-cycle trigger sequence can pass every directed and random test while coverage reads 100.0%. Closing this gap requires formal proof of P1/P2 (or exhaustive state exploration), not more random seeds.
2. **Scoreboard correctness / observability:** Coverage only counts what `GateEnv.watch` observed before the rising clock edge—it does not verify `unlocked`, `data_out`, or `access_count`. If `GateScoreboard` omitted a check on `data_out` or `access_count`, `coverage.yml` would still report 100.0%.
3. **Counter overflow contract ambiguity:** `gate.x3_now_x_count` verifies our chosen modulo-256 wrap interpretation at `255 -> 0`, but `SPEC.md` does not explicitly specify wrap versus saturation. Coverage cannot confirm that an undocumented spec assumption matches customer intent.
4. **Non-default parameters and physical timing:** All runs use `DW=8` and `EXPECTED_KEY=32'hA5A5_1234` with clean synchronous stimulus; parameterized widths (`DW != 8`), setup/hold violations, and metastability on `rst_n` or `key` are unverified.

**Transients in particular:** `GateEnv.step()` samples combinational ports (`unlocked`, `data_out`) once at 1 ns after driving inputs and samples `access_count` once at 1 ns after the rising clock edge. A brief combinational glitch or single-cycle hazard occurring outside those sampling instants—or a transient mismatch during reset assertion between clock edges—ticks no error bin and is invisible to this coverage model. Catching glitches requires gate-level timing simulation or continuous-time assertions, while catching arbitrary single-key backdoors requires formal proof.

## 6. Correlation with mutation

Cross-referencing `FINDINGS.md`:

| Suite / Pool | found / total | Notes |
|---|---:|---|
| Full suite (`test_smoke` + `test_final` incl. CRV) on released pool | 7 / 7 (100.0%) | All 7 released bugs found |
| Full suite on custom pool (`mutants_mine.yaml`, 11 faults) | 10 / 11 (90.9%) | Caught all partial-key, partial-leak, saturation, step-by-2, and reset-priority faults; only `my_backdoor` survived |
| Hidden pool (Gradescope) | TBD / 20 | Reported at grading (Gradescope) |

**Did closing holes raise the score?**

* **Where it helped:** Shaping `env/stimulus.py` to close `c1_key_hamming` (`1`, `2-4`) and half-word matches, `x3_now_x_count` (`254`/`255` locked and unlocked), and `c4_reset` (`mid_locked`, `mid_unlocked`) closed the holes that catch partial-key checks (`key_compare_low16`, `key_compare_high16`, `key_ignore_msb`), counter saturation (`count_saturates_at_255`), and unlocked mid-traffic reset bugs (`reset_blocked_when_unlocked`)—bringing our custom pool score to 10/11.
* **Where 100.0% coverage still diverged from mutation:** `my_backdoor` (`key == 32'hC0FF_EE00` unlocks) survived despite 100.0% functional coverage. This is a pure **reachability** gap: our checks (`GateScoreboard`) would flag the wrong `unlocked` and `data_out` immediately if that key were ever driven, but finite simulation stimulus never generates that 1-in-$2^{32}$ key.

---

- [x] Every `illegal` and `ignore` bin in section 3 cites an authority.
- [x] Section 5 names blind spots of this design, not of coverage in general.
- [x] The numbers here agree with `coverage.yml` and `FINDINGS.md`.