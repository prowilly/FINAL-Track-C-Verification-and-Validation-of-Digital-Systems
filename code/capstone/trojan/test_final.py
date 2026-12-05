"""Directed contract tests for Track C, shared by both RTL variants."""
import cocotb
from cocotb.triggers import Timer
from env.gate_env import EXPECTED_KEY, GateEnv

import os
import random
from cocotb_coverage.coverage import coverage_db
from env.coverage import pct, reset_tracker, sample, sample_reset
from env.stimulus import KeyTxn

HERE = os.path.dirname(os.path.abspath(__file__))
SEED = int(os.environ.get("SEED", "0xC0FFEE"), 0)
STEPS = 2000


@cocotb.test()
async def test_first_steps(dut):
    """F1-F3/P1-P3: all four lock-state transitions."""
    env = GateEnv(dut)
    await env.reset()
    for key, data in ((0, 0x5A), (EXPECTED_KEY, 0x5A),
                      (EXPECTED_KEY, 0xC3), (EXPECTED_KEY ^ 0x10, 0x5A),
                      (0, 0xFF)):
        await env.step(key, data)
    dut._log.info(f"checked {env.steps} steps; {env.scoreboard.comparisons} comparisons")


@cocotb.test()
async def test_key_bit_sensitivity(dut):
    """F1-F3/P1-P3: each individual key bit must participate in comparison."""
    env = GateEnv(dut)
    await env.reset()
    for bit in range(32):
        await env.step(EXPECTED_KEY, 0xA5)
        await env.step(EXPECTED_KEY ^ (1 << bit), 0xA5)
    # Representative half-word matches and multi-bit near misses.
    for key in (0x00001234, 0xA5A50000, 0, 0xFFFFFFFF,
                EXPECTED_KEY ^ 0x3, EXPECTED_KEY ^ 0xF, 0xDEADBEEF):
        await env.step(key, 0xFF)
    dut._log.info(f"checked all 32 single-bit mismatches; {env.steps} steps; "
                  f"{env.scoreboard.comparisons} comparisons")


@cocotb.test()
async def test_payload_patterns(dut):
    """F1-F3/P1-P3: every byte is passed or masked according to the key."""
    env = GateEnv(dut)
    await env.reset()
    for data in range(256):
        await env.step(EXPECTED_KEY, data)
        await env.step(EXPECTED_KEY ^ 0x80000000, data)
    dut._log.info(f"checked 256 payloads in both lock states; {env.steps} steps; "
                  f"{env.scoreboard.comparisons} comparisons")


@cocotb.test()
async def test_counter_wrap_and_hold(dut):
    """F3/P3: increment, hold at 254/255/0, and wrap modulo 256."""
    env = GateEnv(dut)
    await env.reset()
    for _ in range(254):
        await env.step(EXPECTED_KEY, 0x55)
    for boundary, next_count in ((254, 255), (255, 0), (0, 1)):
        assert env.count == boundary
        for _ in range(3):
            await env.step(0, 0xFF)
        assert env.count == boundary
        await env.step(EXPECTED_KEY, 0xAA)
        assert env.count == next_count
    dut._log.info(f"counter held at 254, 255 and 0; wrapped 255 to 0; "
                  f"{env.steps} steps; {env.scoreboard.comparisons} comparisons")


@cocotb.test()
async def test_reset_during_traffic(dut):
    """F1-F4/P1-P3: synchronous reset while locked and unlocked."""
    env = GateEnv(dut)
    await env.reset()
    for key in (0, EXPECTED_KEY):
        for _ in range(5):
            await env.step(EXPECTED_KEY, 0xC3)
        await env.step(key, 0xAB)
        previous_count = env.count
        assert previous_count > 0
        # step() returns at the falling edge. Assert reset between rising edges
        # and verify that a synchronous counter does not clear immediately.
        dut.rst_n.value = 0
        await Timer(1, units="ns")
        assert int(dut.access_count.value) == previous_count, (
            "counter changed before the rising edge of synchronous reset"
        )
        # reset() checks the combinational contract and zero counter at each
        # reset edge, releases at a falling edge, and reuses the running clock.
        await env.reset(key=key, data=0xAB)
        assert env.count == 0
        await env.step(0, 0xFF)
        assert env.count == 0
        await env.step(EXPECTED_KEY, 0x5A)
        assert env.count == 1
    dut._log.info(f"reset verified in both lock states; {env.steps} steps; "
                  f"{env.scoreboard.comparisons} comparisons plus 2 pre-edge reset checks")

@cocotb.test()
async def test_random_keys(dut):
    """F1-F4/P1-P3: constrained-random keys, payloads, wraps, and mid-traffic resets."""
    random.seed(SEED)
    env = GateEnv(dut)
    t = KeyTxn()
    curve = []
    did_mid_locked = False
    did_mid_unlocked = False

    env.watch = sample
    await env.reset()
    reset_tracker()
    sample_reset("startup")

    for s in range(STEPS):
        # Phase-shift unlock rate to climb through 255 wrap, and linger near 254/255
        # so X3 captures both locked-hold and unlocked-wrap boundary cells.
        if env.count in (254, 255):
            t.right_pct = 35
        else:
            t.right_pct = (70, 30)[(s // 200) % 2]

        t.randomize()
        await env.step(t.key(), int(t.data))

        # Trigger mid-traffic resets after multiple full counter wraps to close C4
        if not did_mid_locked and env.steps >= 1200 and env.count > 0:
            await env.reset(key=0, data=int(t.data))
            reset_tracker()
            sample_reset("mid_locked")
            did_mid_locked = True
        elif not did_mid_unlocked and env.steps >= 1600 and env.count > 0:
            await env.reset(key=EXPECTED_KEY, data=int(t.data))
            reset_tracker()
            sample_reset("mid_unlocked")
            did_mid_unlocked = True

        if env.steps in (1, 2, 5, 10, 20, 50) or env.steps % 100 == 0:
            curve.append(
                f"{env.steps},{pct('gate'):.1f},{pct('gate.x1_before_x_now'):.1f},"
                f"{pct('gate.x2_now_x_payload'):.1f},{pct('gate.x3_now_x_count'):.1f}"
            )

    dut._log.info(
        f"SEED=0x{SEED:X}: checked {env.steps} random steps; "
        f"{env.scoreboard.comparisons} comparisons; final count={env.count}"
    )
    with open(os.path.join(HERE, "curve.csv"), "w") as fh:
        fh.write("steps,total,x1_before_x_now,x2_now_x_payload,x3_now_x_count\n")
        fh.write("\n".join(curve) + "\n")
    coverage_db.report_coverage(dut._log.info, bins=True)
    coverage_db.export_to_yaml(filename=os.path.join(HERE, "coverage.yml"))
