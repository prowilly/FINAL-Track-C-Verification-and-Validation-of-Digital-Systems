"""Independent reference contract derived from the Track C field guide.

No DUT output is used to compute an expected value. The same rule table is
used for both RTL variants and all directed/random transactions.
"""
from dataclasses import dataclass
from typing import Callable

EXPECTED_KEY = 0xA5A51234
COUNTER_MASK = 0xFF

@dataclass(frozen=True)
class Transaction:
    key: int
    data: int
    previous_count: int
    in_reset: bool = False

    @property
    def right(self):
        return self.key == EXPECTED_KEY

@dataclass(frozen=True)
class Rule:
    feature: str
    signal: str
    phase: str
    expected: Callable[[Transaction], int]

# Counter wrap is an explicit assumption based on the clean variant measured
# in the guide and shipped clean RTL; SPEC.md does not explicitly define overflow.
RULES = (
    Rule("F1/P1", "unlocked", "comb", lambda t: int(t.right)),
    Rule("F2/P2", "data_out", "comb", lambda t: t.data if t.right else 0),
    Rule("F3/F4/P3", "access_count", "edge",
         lambda t: 0 if t.in_reset else (t.previous_count + int(t.right)) & COUNTER_MASK),
)

def expected_count(txn):
    return RULES[2].expected(txn)
