# Registers and reuse — secure_gate

## Contract table

The reference contract in `env/contract.py` is derived from `SPEC.md`, not from DUT outputs. `GateScoreboard.check()` in `env/gate_env.py` iterates the same `RULES` table for every transaction, comparing monitored outputs against independently computed expectations.

| Requirement | Output | Sampling phase | Expected result |
|---|---|---|---|
| F1 / P1 | `unlocked` | Combinational, 1 ns after drive | 1 iff key equals `0xA5A51234` |
| F2 / P2 | `data_out` | Combinational, 1 ns after drive | Input byte if key is correct; otherwise 0 |
| F3 / F4 / P3 | `access_count` | 1 ns after rising edge | 0 on synchronous reset; otherwise previous expected count plus 1 if key is correct, modulo 256 |

The counter is predicted from reference state, not from the DUT's actual counter or unlock output. Modulo-256 wrap is an explicit interpretation of the 8-bit counter, not an explicit overflow policy in the specification. P3 is weaker than the full increment requirement and excludes reset.

## Reuse across variants

The identical seven-test suite was executed on Eustis using cocotb 1.9.2 and Icarus Verilog 12.0. Neither shipped RTL variant was edited. Only `DUT` and `SIM_BUILD` changed for the Trojan run. Commands below are from `code/`, with the course environment active.

```sh
make -s -C capstone/trojan SIM=icarus MODULE=test_smoke,test_final
make -s -C capstone/trojan SIM=icarus MODULE=test_smoke,test_final \
  SIM_BUILD=sim_build_trojan DUT="$PWD/capstone/trojan/secure_gate_trojan.sv"
```

| Test | Clean | Trojan |
|---|---|---|
| test_security_property | PASS | FAIL |
| test_access_count | PASS | PASS |
| test_first_steps | PASS | PASS |
| test_key_bit_sensitivity | PASS | FAIL |
| test_payload_patterns | PASS | PASS |
| test_counter_wrap_and_hold | PASS | PASS |
| test_reset_during_traffic | PASS | PASS |
| Total | 7/7 pass | 5 pass, 2 fail |

Measured clean run: 11132.01 ns simulated, 1.26 s reported real time. The five added tests checked 870 transactions and 2673 scoreboard comparisons plus two explicit pre-edge reset checks. Measured Trojan run: 9113.01 ns simulated, 1.17 s reported real time.

Clean log excerpt:

```text
TESTS=7 PASS=7 FAIL=0 SKIP=0
```

Trojan log excerpts:

```text
AssertionError: gate unlocked on wrong key 0xdeadbeef (backdoor?)
AssertionError: F1/P1: step 70, unlocked, key=0xDEADBEEF, data=0xFF, previous_count=32, reset=False: expected 0, got 1
TESTS=7 PASS=5 FAIL=2 SKIP=0
```

The second failure is from the reusable scoreboard, independently of the original smoke test. The scoreboard fails at the first discrepant output, so this run directly establishes a P1 violation, not an independently observed P2 or P3 failure. The known trigger is deliberately exercised in both failing tests. Passing the remaining tests does not prove that the Trojan is safe for other inputs. Finite simulation cannot exclude all unknown triggers; assertions or supplementary formal analysis should address the security properties and their limitations separately.

## Handoff

Use the same `GateEnv` and `RULES` in the constrained-random tests and attach coverage via `env.watch`. Add the final random suite results to this document and the comparison in `strategies.md`. Do not replace measured results with the guide's example numbers.


## Integrated reuse result (Part 3)

The same environment and test modules, now including `test_random_keys`, recorded 8/8 clean passes (28.83 s Icarus rerun) and 6/8 Trojan passes (30.68 s; the two targeted failures are expected). See `strategies.md` and `sva/evidence/icarus_trojan.log`. All 2,000 random transactions passed on the Trojan, so the known-trigger directed checks remain essential. Bound SVA with the reusable scoreboard disabled separately demonstrated P1/P2 failures and no P3 failure. The original smoke checks remain active in that diagnostic configuration.
