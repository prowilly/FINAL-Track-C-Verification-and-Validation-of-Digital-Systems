"""Initial directed smoke test of the reusable environment."""
import cocotb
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
