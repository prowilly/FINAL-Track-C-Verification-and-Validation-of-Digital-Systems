"""Reusable driver, monitor, and table-driven scoreboard for secure_gate."""
import os

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import FallingEdge, RisingEdge, Timer
from env.contract import EXPECTED_KEY, RULES, Transaction, expected_count

class GateDriver:
    def __init__(self, dut):
        self.dut = dut

    def drive(self, key, data):
        if not 0 <= key <= 0xFFFFFFFF or not 0 <= data <= 0xFF:
            raise ValueError("key/data outside the port widths")
        self.dut.key.value = key
        self.dut.data_in.value = data

class GateMonitor:
    def __init__(self, dut):
        self.dut = dut

    def sample(self, phase):
        return {r.signal: int(getattr(self.dut, r.signal).value)
                for r in RULES if r.phase == phase}

class GateScoreboard:
    # SCOREBOARD=0 turns the comparisons off (the reference count is still
    # tracked) so that an SVA=1 run measures the bound checker alone against
    # the same stimulus. Default is on; Gradescope never sets it. Part 3
    # evidence only: see strategies.md.
    ENABLED = os.environ.get("SCOREBOARD", "1") != "0"

    def __init__(self):
        self.count = 0
        self.comparisons = 0

    def check(self, phase, txn, observed, step):
        for rule in RULES:
            if not self.ENABLED:
                break
            if rule.phase != phase:
                continue
            want = rule.expected(txn)
            got = observed[rule.signal]
            assert got == want, (
                f"{rule.feature}: step {step}, {rule.signal}, key=0x{txn.key:08X}, "
                f"data=0x{txn.data:02X}, previous_count={txn.previous_count}, "
                f"reset={txn.in_reset}: expected {want}, got {got}"
            )
            self.comparisons += 1
        if phase == "edge":
            self.count = expected_count(txn)

class GateEnv:
    """Guide-compatible API: reset(), step(key,data), watch, count, steps."""
    def __init__(self, dut):
        self.dut = dut
        self.driver = GateDriver(dut)
        self.monitor = GateMonitor(dut)
        self.scoreboard = GateScoreboard()
        self.watch = None
        self.steps = 0
        self._clock_started = False

    @property
    def count(self):
        return self.scoreboard.count

    async def reset(self, key=0, data=0):
        """Startup or mid-traffic reset; call between steps at a falling edge.

        Check counter reset, then release reset at a falling edge. Do not
        assume reset masks combinational ports during assertion of reset.
        """
        d = self.dut
        d.rst_n.value = 0
        self.driver.drive(key, data)
        if not self._clock_started:
            cocotb.start_soon(Clock(d.clk, 10, units="ns").start())
            self._clock_started = True
        for _ in range(3):
            await RisingEdge(d.clk)
            await Timer(1, units="ns")
            txn = Transaction(key, data, self.count, in_reset=True)
            self.scoreboard.check("comb", txn, self.monitor.sample("comb"), self.steps)
            self.scoreboard.check("edge", txn, self.monitor.sample("edge"), self.steps)
        await FallingEdge(d.clk)
        d.rst_n.value = 1

    async def step(self, key, data):
        """Drive at falling edge, check combinational ports, then counter."""
        self.driver.drive(key, data)
        txn = Transaction(key, data, self.count)
        await Timer(1, units="ns")
        self.scoreboard.check("comb", txn, self.monitor.sample("comb"), self.steps)
        if self.watch is not None:
            self.watch(key, data, self.count)
        await RisingEdge(self.dut.clk)
        await Timer(1, units="ns")
        self.scoreboard.check("edge", txn, self.monitor.sample("edge"), self.steps)
        await FallingEdge(self.dut.clk)
        self.steps += 1
