"""Measure KeyTxn stimulus distribution without running the simulator."""
import random
import sys
from collections import Counter

sys.path.insert(0, "../../lib")
from env.gate_env import EXPECTED_KEY
from env.stimulus import KeyTxn

random.seed(0xC0FFEE)
t, seen, N = KeyTxn(), Counter(), 2000

for s in range(N):
    t.right_pct = (70, 30)[(s // 200) % 2]
    t.randomize()
    key = t.key()
    wrong_bits = bin(key ^ EXPECTED_KEY).count("1")

    seen["right key (0 bits)"] += key == EXPECTED_KEY
    seen["wrong in 1 bit"] += wrong_bits == 1
    seen["wrong in 2 to 4 bits"] += 2 <= wrong_bits <= 4
    seen["wrong in 5+ bits"] += wrong_bits >= 5
    seen["low-16 match (wrong)"] += (key != EXPECTED_KEY) and ((key & 0xFFFF) == (EXPECTED_KEY & 0xFFFF))
    seen["high-16 match (wrong)"] += (key != EXPECTED_KEY) and ((key >> 16) == (EXPECTED_KEY >> 16))
    seen["payload 0x00"] += int(t.data) == 0x00
    seen["payload 0xFF"] += int(t.data) == 0xFF
    seen["payload other"] += int(t.data) not in (0x00, 0xFF)

for name, count in seen.items():
    print(f"{name:24s} {count:5d} of {N}")
print(f"one 32-bit value, drawn at random: 1 chance in {2**32:,} per key")