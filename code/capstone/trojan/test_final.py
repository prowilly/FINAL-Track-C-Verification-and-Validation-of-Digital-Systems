"""Directed contract tests for Track C, shared by both RTL variants."""
import cocotb
from cocotb.triggers import Timer
from env.gate_env import EXPECTED_KEY, GateEnv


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
