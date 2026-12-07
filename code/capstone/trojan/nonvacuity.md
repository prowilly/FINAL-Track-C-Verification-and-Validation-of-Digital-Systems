# Non-vacuity evidence — secure_gate (Track C) · Banmeet Singh

> An assertion whose antecedent never fired did not pass. It was never asked.
> This file is the evidence that each property in `sva/checker.sv` was put to
> the question on the clean gate, and how often.

**Checker:** `sva/checker.sv` (module `gate_checker`), attached by `sva/bind.sv`
(`bind secure_gate gate_checker ... u_checker (.*)`). The RTL is not edited.
**Run:** Verilator 5.020 with `--assert --coverage-user`, cocotb 1.9.2, the full
integrated suite (`test_smoke` + `test_final`, 8 tests) in one simulation, so
every count below is summed over all 8 tests.

```sh
# from code/, course env active, PYTHONPATH="$PWD/lib"
make -s -C capstone/trojan SVA=1
python demos/wk07-s1-sva/show_covers.py capstone/trojan/coverage.dat
```

## 1. Per-property evidence

Evidence kind is a `cover property` on the assert's antecedent for every row,
counted by Verilator on the clean gate. Every assert held for the whole run
(8/8 tests passed, no `%Error` from the checker).

| # | Property (assert) | Rule (SPEC.md) | The bug it catches | Antecedent | Evidence (cover) | Hits | Non-vacuous? |
|---|---|---|---|---|---|---:|---|
| 1 | `a_p1_no_backdoor` | P1: `unlocked \|-> key == EXPECTED_KEY` | a second key that unlocks (backdoor, partial comparator) | `unlocked` | `c_unlocked` | 1579 | yes |
| 2 | `a_p2_no_leak` | P2: `key != EXPECTED_KEY \|-> data_out == 0` | payload leaking while locked | `!right_key` | `c_wrong_key` | 1510 | yes |
| 3 | `a_p3_count_holds` | P3: locked cycle leaves count alone | counter moving on locked cycles | `!unlocked` (then next edge) | `c_locked` | 1510 | yes |
| 4 | `a_f1_right_key_unlocks` | Contract 1, the "if" half P1 omits | right key fails to unlock | `right_key` | `c_right_key` | 1579 | yes |
| 5 | `a_f2_pass_through` | Contract 2, the unlocked half P2 omits | payload corrupted while unlocked | `unlocked` | `c_unlocked` | 1579 | yes |
| 6 | `a_f3_count_increments` | Contract 3: +1 mod 256 per unlocked edge (P3 does not require this) | stuck, double-step, or saturating counter | `unlocked` (then next edge) | `c_unlocked` | 1579 | yes |
| 7 | `a_f4_reset_clears` | Contract 3 / Ports: sync reset clears count | reset that loads non-zero or is blocked | `!rst_n` (then next edge) | `c_in_reset` | 36 | yes |

Rows 1–3 are disabled while `rst_n` is low (`disable iff (!rst_n)`), as SPEC.md's
P3 excludes reset; row 7 is not disabled, because reset is its antecedent.

**Raw evidence (clean gate):**

```text
** TESTS=8 PASS=8 FAIL=0 SKIP=0                       31217.01          32.15        971.10  **
[covers] what each `cover property` counted this run:
[covers]   c_hold_at_255      line 106   count 6
[covers]   c_in_reset         line  93   count 36
[covers]   c_locked           line  91   count 1510
[covers]   c_mid_reset        line 108   count 9
[covers]   c_near_1bit        line  99   count 456
[covers]   c_near_2to4        line 100   count 153
[covers]   c_right_key        line  92   count 1579
[covers]   c_unlocked         line  89   count 1579
[covers]   c_wrap             line 104   count 4
[covers]   c_wrong_key        line  90   count 1510
[covers]   c_wrong_key_data   line 102   count 1422
```

Full log: `sva/evidence/sva_clean.log`.

On the clean gate `c_unlocked == c_right_key` (1579) and `c_locked == c_wrong_key`
(1510), as contract 1 requires: 3,089 sampled edges out of reset, every one of
them either right-key-and-unlocked or wrong-key-and-locked.

## 2. Corner coverage

An antecedent that fires only on easy values is barely a test. These covers
record whether the stimulus reached the corners that make each rule hard to pass.

| Corner | Driven? | Times reached | Which properties it arms |
|---|---|---:|---|
| Wrong key, 1 bit from the right key (`c_near_1bit`) | yes | 456 | P1, P2 against partial comparators |
| Wrong key, 2–4 bits from the right key (`c_near_2to4`) | yes | 153 | P1, P2 |
| Wrong key with a non-zero payload (`c_wrong_key_data`) | yes | 1422 | P2: a leak of a zero byte is invisible |
| Unlocked edge at count 255, the wrap (`c_wrap`) | yes | 4 | F3 at the 255 → 0 boundary |
| Locked edge at count 255 (`c_hold_at_255`) | yes | 6 | P3 at the wrap boundary |
| Reset with a non-zero count (`c_mid_reset`) | yes | 9 | F4 for a mid-traffic reset |

**Seeds used:** `SEED=0xC0FFEE` for `test_random_keys` (the default); the smoke
test's fixed local seed `0x5EC`.

## 3. Antecedents that never fired

Every antecedent and corner cover above is non-zero on the clean gate. None was
dropped.

Three corners are reached but thin: `c_wrap` (4), `c_hold_at_255` (6) and
`c_mid_reset` (9). They come almost entirely from the directed tests
`test_counter_wrap_and_hold` and `test_reset_during_traffic` plus the two
scheduled resets in `test_random_keys`. They are closed, not soaked.

## 4. What the bound checker does not watch

**It only checks the keys the tests drive.** An assertion is evaluated on the
cycles that happen. `my_backdoor` (second key `0xC0FF_EE00`) survives the checker
exactly as it survives the scoreboard (10/11 on our pool, both ways), because no
test drives that key, so `a_p1_no_backdoor` is never asked about it. The checker
caught the shipped trojan (`0xDEADBEEF`) only because a directed test drives
that exact key. A passing simulation of P1 is not a proof of P1.

**It samples at the rising edge.** The testbench drives at the falling edge, so
`unlocked` and `data_out` are stable when the checker samples. A glitch between
edges, or a value that is wrong only between drive and edge, is not seen.

**It does not watch reset-time combinational outputs.** P1–P3 are disabled while
`rst_n` is low; the scoreboard still compares `unlocked` and `data_out` during
reset (`GateEnv.reset()`).

**Where each mechanism wins** (from `sva/evidence/`, our 11-mutant pool and the
released 7):

| Bug | Caught by | Why the other one misses it, or is slower |
|---|---|---|
| `count_step_two` (+2 per unlocked edge) | `a_f3_count_increments` (the only one of the 7 asserts that fires); the scoreboard also catches it | P3 alone (`a_p3_count_holds`) never fires: the count does not move on locked cycles. A checker with only P1–P3 misses it. |
| `data_drop_msb` (bit 7 cleared while unlocked) | `a_f2_pass_through` (the only assert that fires); the scoreboard also catches it | P2 only watches wrong keys. |
| `key_compare_high16`, `key_ignore_msb`, `count_saturates_at_255` | scoreboard first | The scoreboard checks combinational outputs 1 ns after the drive, before the edge; `\|=>` asserts look one edge later. |
| The shipped trojan: P1 **and** P2 fail, P3 holds | checker, with the scoreboard off | The scoreboard stops the test at its first mismatch (F1/P1), so it cannot report P2 or P3 separately. With the scoreboard on, it stops the test before the edge and the checker never samples the bad cycle. |

**Still watched by neither:** keys that no test drives (the 2^32 key space minus
the few thousand we try), multi-cycle or sequence-triggered backdoors, sub-cycle
glitches, and non-default parameters (`DW`, `EXPECTED_KEY`). Formal proof of
P1–P3 (track guide §8) is the method that covers the first two; it is not part
of this upload.

---

- [x] Every property in `sva/checker.sv` has a row in section 1.
- [x] Every row carries a hit count from a real run, not an expectation.
- [x] Any zero-hit antecedent appears in section 3 rather than being dropped (there are none).
- [x] On clean RTL, every assertion holds.
