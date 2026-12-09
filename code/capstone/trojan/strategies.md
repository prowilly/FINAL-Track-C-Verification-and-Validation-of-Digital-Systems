# Strategies: Track C (secure_gate), Team Track C (Garland, Jo, Singh)

> Two strategies our team used on this design. A strategy is a way to find
> bugs, or a way to show that a kind of bug is not there. The two are different,
> and the work behind both is in this upload. Every number below was measured
> on the course stack (cocotb 1.9.2, pyvsc 0.9.5, Icarus 12.0, Verilator 5.020),
> default seed `0xC0FFEE`. Commands run from `code/` with `PYTHONPATH="$PWD/lib"`.

## Strategy 1: Registers and reuse — the contract as a table, one suite on both variants

**What it is, and why here.** SPEC.md's three contract rules are written once as
a table (`RULES` in `env/contract.py`), and one scoreboard loop walks that table
on every transaction of every test. The same code then runs, unedited, on both
shipped variants. The plan called for it in vplan.md section 6 ("Reuse: same
contract table, scoreboard and stimulus applied to both shipped RTL variants")
and for risk 4 (an unknown extra unlock key): if the two variants differ
anywhere our stimulus reaches, the same table has to disagree with one of them.

**What we did.** `env/contract.py` (the rule table: F1/P1 `unlocked`, F2/P2
`data_out`, F3/F4/P3 `access_count`), `env/gate_env.py` (`GateScoreboard.check()`
loops over `RULES`), `contract_table.md`, and every test in `test_final.py`
(five directed tests and `test_random_keys`). The trojan run changes only `DUT`
and `SIM_BUILD`.

**What it showed.** The clean gate passes all 8 tests. The same 8 tests on the
trojan fail 2, both on the magic key, and the table names the broken rule:

```text
$ make -s -C capstone/trojan SIM=icarus                     # clean
** TESTS=8 PASS=8 FAIL=0 SKIP=0                       31217.01          28.83       1082.68  **

$ make -s -C capstone/trojan SIM=icarus SIM_BUILD=sim_build_trojan \
      DUT=$PWD/capstone/trojan/secure_gate_trojan.sv       # trojan, same suite
AssertionError: gate unlocked on wrong key 0xdeadbeef (backdoor?)
AssertionError: F1/P1: step 70, unlocked, key=0xDEADBEEF, data=0xFF, previous_count=32, reset=False: expected 0, got 1
** test_smoke.test_security_property       FAIL          96.00           0.00      67087.20  **
** test_final.test_key_bit_sensitivity     FAIL         726.00           0.01      99297.88  **
** test_final.test_random_keys             PASS       20085.00          30.34        661.99  **
** TESTS=8 PASS=6 FAIL=2 SKIP=0                       29198.01          30.68        951.56  **
```

Full trojan log: `sva/evidence/icarus_trojan.log`. On the mutation pools the table-driven scoreboard finds 7/7 released and 10/11
of our own bugs (`sva/evidence/harness_ic_rel.log`, `harness_ic_mine.log`).

**What it cannot show.** It checks only the keys we drive. Both failures come
from a hand-written vector holding `0xDEADBEEF`; all 2,000 random steps pass on
the trojan. Our own backdoor `my_backdoor` (key `0xC0FF_EE00`) survives, a
reachability gap. The scoreboard also stops a test at its first mismatch, so on
the trojan it proves a P1 violation and says nothing about P2 or P3 on their own.

## Strategy 2: A bound SystemVerilog assertion checker, with a cover on every antecedent

**What it is, and why here.** SPEC.md's security properties P1, P2 and P3, plus
the four contract rules they leave out (the right key unlocks, the unlocked
payload passes, the count adds exactly one, reset clears), written once as
concurrent assertions and bound into `secure_gate` without editing it. Every
test then checks every rule on every clock edge. The plan called for it in
the P1–P3 rows of vplan.md (a_p1/a_p2/a_p3 with their covers) and for risk 3,
"P3 alone is weaker than F3".

**What we did.** `sva/checker.sv` (7 asserts, 11 covers), `sva/bind.sv`, the
`SVA=1` switch in `Makefile` (Verilator, `--assert --coverage-user`; default runs
stay on Icarus), `nonvacuity.md`, and the evidence in `sva/evidence/`. To measure
the checker on its own, `SCOREBOARD=0` (opt-in; scoreboard defaults on) turns the reusable Python
comparisons off and keeps the same stimulus; the original smoke assertions and explicit directed checks remain active. Thus this isolates the bound checker from the reusable scoreboard, not from every Python check. `sva/which_assert.py` records which
assert fires first on each bug.

**What it showed.** On the clean gate all 7 asserts hold over 3,089 edges out of
reset, and every antecedent cover is far from zero (`c_unlocked` 1579,
`c_wrong_key` 1510, `c_locked` 1510, `c_in_reset` 36; see `nonvacuity.md`). On
the trojan, with the scoreboard off, the checker separates the three properties:
P1 and P2 fail on the same edge, P3 holds.

```text
$ SCOREBOARD=0 make -s -C capstone/trojan SVA=1 \
      DUT=$PWD/capstone/trojan/secure_gate_trojan.sv PLUSARGS=+verilator+error+limit+1000
[1042000] %Error: checker.sv:50: Assertion failed in secure_gate.u_checker.a_p2_no_leak: P2: data_out 0xff leaked with wrong key 0xdeadbeef
[1042000] %Error: checker.sv:45: Assertion failed in secure_gate.u_checker.a_p1_no_backdoor: P1: unlocked with key 0xdeadbeef (not the expected key)
[covers]   c_right_key        line  92   count 1579
[covers]   c_unlocked         line  89   count 1580
```

`c_unlocked` exceeds `c_right_key` by exactly one: the backdoor cycle. No
`a_p3_count_holds` failure appears in the whole run. The trojan's counter still
moves only on unlocked cycles, so P3 holds; it counts the backdoor access as a
real one.

With the reusable scoreboard disabled, the SVA-enabled suite finds 7/7 released and 10/11 of our bugs, the same as the scoreboard-enabled Icarus suite. The per-assertion firing log separately supports the checker detections. In the harness each one shows as `build/crash`: the assertion's
`$stop` ends the simulator.

```text
$ SVA=1 SCOREBOARD=0 python -m craft_mutate.mutate --tb capstone/trojan --sim verilator \
      --pool capstone/trojan/mutants_mine.yaml --dut-dir capstone/trojan --timeout 300
==== found/total = 10/11  =  90.9%  (threshold 90%) ====
surviving mutants: my_backdoor
```

Which assert fired first (`sva/evidence/which_assert.log`):

| Bug | First assert to fire | P1–P3 alone? |
|---|---|---|
| `key_always_ok`, `key_zero_opens` | `a_p1_no_backdoor` at 30 ns | yes |
| `key_compare_low16`, `key_compare_high16`, `key_ignore_msb` | `a_p1` and `a_p2` together (642, 277, 2982 ns) | yes |
| `unlock_inverted` | `a_p1_no_backdoor` at 30 ns | yes |
| `data_leak_when_locked`, `data_leak_low_nibble`, `data_mask_ones` | `a_p2_no_leak` | yes |
| `data_zero_when_unlocked` | `a_f2_pass_through` at 76 ns, then P2 | yes, by P2 |
| `count_increments_when_locked` | `a_p3_count_holds` at 40 ns | yes |
| `data_drop_msb` | `a_f2_pass_through` only | **no** |
| `count_never_increments` | `a_f3_count_increments` only | **no** |
| `count_saturates_at_255` | `a_f3_count_increments` only | **no** |
| `count_step_two` | `a_f3_count_increments` only | **no** |
| `reset_loads_one`, `reset_blocked_when_unlocked` | `a_f4_reset_clears` only | **no** |
| `my_backdoor` | none | survives |

A checker holding only SPEC.md's P1–P3 would find 6/7 released and 5/11 of ours.
The four contract asserts we added raise that to 7/7 and 10/11. That measures
vplan.md risk 3: the security properties are not the whole contract.

**What it cannot show.** An assertion is asked only on the cycles that happen.
The checker found `0xDEADBEEF` because a directed test drives it, and it does
not find `my_backdoor`, because nothing drives `0xC0FF_EE00`. A green run is
evidence for the keys we tried, not a proof of P1 over all 2^32 keys. It also
samples at the rising edge only and is disabled during reset (`nonvacuity.md`
section 4).

## What each one found that the other could not

Both find the same 7/7 and 10/11, and both miss `my_backdoor`, so the difference
is in what each one can say, and how soon. The checker gives a separate verdict
for each property: on the trojan, P1 and P2 fail on one edge (1042 ns) and P3
holds across all 2,888 edges out of reset in that run. The scoreboard stops at the first mismatch (F1/P1
at step 70) and cannot report P2 or P3. The scoreboard is earlier on
combinational faults, because it compares 1 ns after the drive and the edge
asserts look one clock later. With both on, the scoreboard is first to 1 of the
7 released bugs and 3 of our 10 found (`key_compare_high16`, `key_ignore_msb`,
`count_saturates_at_255`); the checker is first to the other 6 and 7
(`sva/evidence/harness_sva_rel.log`, `harness_sva_mine.log`). One more measured
effect: with the scoreboard on, the checker never fires on the trojan, because
the scoreboard ends the test before the clock edge that the checker samples.
Neither one closes the reachability gap; only a proof over all keys (track guide
§8, formal) does.
