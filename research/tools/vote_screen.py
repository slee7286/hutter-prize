"""One fixed, offline continuation vote. No codec and no parameter search."""

from .weight_integration import need


class Vote:
    """A prediction depends only on completed followers and bits already observed."""

    def __init__(self):
        self.slots = [None] * 65536
        self.key = b""
        self.followers = b""
        self.prefix = 0
        self.shift = 7

    def predict(self):
        ones = mass = 0
        for byte, weight in zip(self.followers, (8, 4, 2, 1)):
            if byte >> (self.shift + 1) == self.prefix:
                mass += weight
                if (byte >> self.shift) & 1:
                    ones += weight
        return ones, mass

    def observe(self, bit):
        need(bit in (0, 1), "invalid label")
        self.prefix = 2 * self.prefix + bit
        if self.shift:
            self.shift -= 1
            return
        # Install under the old key. On a collision followers was empty.
        byte = bytes([self.prefix])
        if len(self.key) == 8:
            self.slots[self.slot] = (self.key, byte + self.followers[:3])
        self.key = self.key[-7:] + byte
        self.prefix, self.shift = 0, 7
        if len(self.key) == 8:
            self.slot = int.from_bytes(self.key[-2:], "big")
            entry = self.slots[self.slot]
            self.followers = entry[1] if entry and entry[0] == self.key else b""


def scan(history):
    """Reconstruct one slot backwards from completed bytes without using the table."""
    followers = bytearray()
    for t in range(len(history) - 1, 7, -1):
        if history[t - 2:t] != history[-2:]:
            continue
        if history[t - 8:t] != history[-8:]:
            break  # A different key occupied this slot; all older votes were lost.
        followers.append(history[t])
        if len(followers) == 4:
            break
    return bytes(followers)


def reference_vote(followers, prefix):
    mass = [0, 0]
    for rank, byte in enumerate(followers):
        bits = f"{byte:08b}"
        if bits.startswith(prefix):
            mass[int(bits[len(prefix)])] += 1 << (3 - rank)
    return mass[1], sum(mass)
