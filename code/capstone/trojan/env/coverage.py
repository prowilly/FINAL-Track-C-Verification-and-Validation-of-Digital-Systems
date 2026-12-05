"""Functional coverage model for secure_gate (vplan.md C1-C4, X1-X3)."""
from cocotb_coverage.coverage import CoverCross, CoverPoint, coverage_db
from env.gate_env import EXPECTED_KEY

STATE_LABELS = ["unlocked", "locked"]
last = {"key": 0}


def _hamming_bin(key):
    dist = bin(key ^ EXPECTED_KEY).count("1")
    if dist == 0:
        return "0"
    if dist == 1:
        return "1"
    if dist <= 4:
        return "2-4"
    return "5-32"


def _payload_bin(data):
    if data == 0x00:
        return "0x00"
    if data == 0xFF:
        return "0xFF"
    return "other"


def _count_bin(count):
    if count == 0:
        return "0"
    if count == 254:
        return "254"
    if count == 255:
        return "255"
    return "1-253"


def reset_tracker():
    """Reset the previous-key tracker at test startup or after reset."""
    last["key"] = 0


@CoverPoint("gate.now", xf=lambda key, before, data, count: key == EXPECTED_KEY,
            bins=[True, False], bins_labels=STATE_LABELS)
@CoverPoint("gate.before", xf=lambda key, before, data, count: before == EXPECTED_KEY,
            bins=[True, False], bins_labels=STATE_LABELS)
@CoverPoint("gate.c1_key_hamming", xf=lambda key, before, data, count: _hamming_bin(key),
            bins=["0", "1", "2-4", "5-32"])
@CoverPoint("gate.c2_payload", xf=lambda key, before, data, count: _payload_bin(data),
            bins=["0x00", "0xFF", "other"])
@CoverPoint("gate.c3_count", xf=lambda key, before, data, count: _count_bin(count),
            bins=["0", "1-253", "254", "255"])
@CoverCross("gate.x1_before_x_now", items=["gate.before", "gate.now"])
@CoverCross("gate.x2_now_x_payload", items=["gate.now", "gate.c2_payload"])
@CoverCross("gate.x3_now_x_count", items=["gate.now", "gate.c3_count"])
def sample_step(key, before, data, count):
    """Sample C1-C3 and crosses X1-X3 before each rising clock edge."""


@CoverPoint("gate.c4_reset", bins=["startup", "mid_locked", "mid_unlocked"])
def sample_reset(scenario):
    """Sample C4 reset scenarios."""


def sample(key, data, count):
    """GateEnv.watch callback invoked every step before the rising edge."""
    sample_step(key, last["key"], data, count)
    last["key"] = key


def pct(name):
    return coverage_db[name].cover_percentage