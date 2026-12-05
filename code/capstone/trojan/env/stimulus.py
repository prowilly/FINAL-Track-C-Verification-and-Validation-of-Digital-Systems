"""Constrained-random keys and payloads for secure_gate (pyvsc)."""
import vsc
from env.gate_env import EXPECTED_KEY

RIGHT = 0
NEAR_1BIT = 1
NEAR_2_4BIT = 2
HALF_MATCH = 3
OTHER = 4


@vsc.randobj
class KeyTxn:
    """One 32-bit key and one 8-bit payload, shaped by class and corner weights."""

    def __init__(self):
        self.kind = vsc.rand_uint8_t()
        self.roll = vsc.rand_uint8_t()
        self.other = vsc.rand_bit_t(32)

        # Distinct bit positions for 1-bit and 2..4-bit near-miss keys
        self.b0 = vsc.rand_uint8_t()
        self.b1 = vsc.rand_uint8_t()
        self.b2 = vsc.rand_uint8_t()
        self.b3 = vsc.rand_uint8_t()
        self.n_flips = vsc.rand_uint8_t()

        # Half-word match fields (matches low 16 bits or high 16 bits)
        self.half_sel = vsc.rand_bit_t(1)
        self.half_val = vsc.rand_bit_t(16)

        # Payload and corner-shaping roll
        self.data_roll = vsc.rand_uint8_t()
        self.data = vsc.rand_bit_t(8)

        # Non-rand test-controlled weight for RIGHT keys (keep <= 75)
        self.right_pct = vsc.uint8_t(30)

    @vsc.constraint
    def legal_c(self):
        self.kind <= OTHER
        self.other != EXPECTED_KEY

        self.b0 < 32
        self.b1 < 32
        self.b2 < 32
        self.b3 < 32
        self.b0 != self.b1
        self.b0 != self.b2
        self.b0 != self.b3
        self.b1 != self.b2
        self.b1 != self.b3
        self.b2 != self.b3
        self.n_flips >= 2
        self.n_flips <= 4

        # Ensure HALF_MATCH never accidentally equals EXPECTED_KEY
        self.half_val != (EXPECTED_KEY >> 16)
        self.half_val != (EXPECTED_KEY & 0xFFFF)

    @vsc.constraint
    def shape_c(self):
        self.roll < 100
        vsc.solve_order(self.roll, self.kind)

        with vsc.if_then(self.roll < self.right_pct):
            self.kind == RIGHT
        with vsc.else_if(self.roll < self.right_pct + 8):
            self.kind == NEAR_1BIT
        with vsc.else_if(self.roll < self.right_pct + 16):
            self.kind == NEAR_2_4BIT
        with vsc.else_if(self.roll < self.right_pct + 22):
            self.kind == HALF_MATCH
        with vsc.else_then():
            self.kind == OTHER

        # Weight payload corners 0x00 and 0xFF at 10% each for C2/X2
        self.data_roll < 100
        vsc.solve_order(self.data_roll, self.data)
        with vsc.if_then(self.data_roll < 10):
            self.data == 0x00
        with vsc.else_if(self.data_roll < 20):
            self.data == 0xFF
        with vsc.else_then():
            self.data != 0x00
            self.data != 0xFF

    def key(self):
        """Return the concrete 32-bit key to drive."""
        k = int(self.kind)
        if k == RIGHT:
            return EXPECTED_KEY
        if k == NEAR_1BIT:
            return EXPECTED_KEY ^ (1 << int(self.b0))
        if k == NEAR_2_4BIT:
            bits = (int(self.b0), int(self.b1), int(self.b2), int(self.b3))
            mask = 0
            for idx in bits[:int(self.n_flips)]:
                mask |= 1 << idx
            return EXPECTED_KEY ^ mask
        if k == HALF_MATCH:
            hv = int(self.half_val)
            if int(self.half_sel) == 0:
                return (hv << 16) | (EXPECTED_KEY & 0xFFFF)
            return (EXPECTED_KEY & 0xFFFF0000) | hv
        return int(self.other)