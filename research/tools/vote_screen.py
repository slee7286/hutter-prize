"""One fixed, offline continuation vote. No codec and no parameter search."""

import math
from struct import Struct

from .confidence_score import SCALE
from .donor_extension import ENDS, ROW
from .weight_integration import need

PREDICTION = Struct("<IH")  # Do not unpack the observed label until after prediction.
QUARTER = 16384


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


def score_range(vote, raw, rows, start, end):
    need(0 <= start < end <= len(raw) and len(rows) >= end * 8 * ROW.size, "short capture")
    baseline, blended, ratios, disputed = [], [], [], []
    checked = eligible_bytes = eligible_bits = corrected = spoiled = 0
    for t in range(start, end):
        reference = None
        if t % 256 == 128:
            reference = scan(raw[:t])
            need(reference == vote.followers, f"history at byte {t}")
            checked += 1
        eligible_bytes += bool(vote.followers)
        prefix = ""
        for j in range(8):
            i = 8 * t + j
            offset = i * ROW.size
            pos, grid = PREDICTION.unpack_from(rows, offset)
            need(pos == i and 0 < grid < SCALE, f"grid or position at bit {i}")
            ones, mass = vote.predict()
            if reference is not None:
                need((ones, mass) == reference_vote(reference, prefix), f"eligibility at bit {i}")
            p = grid / SCALE
            r = 0.99 * p + 0.01 * (ones / mass) if mass else p

            bit = (raw[t] >> (7 - j)) & 1
            need(bit == rows[offset + PREDICTION.size], f"label at bit {i}")
            loss = -math.log2(p if bit else 1 - p)
            baseline.append(loss)
            blended.append(-math.log2(r if bit else 1 - r))
            if mass:
                eligible_bits += 1
                if (2 * grid - SCALE) * (2 * ones - mass) < 0:
                    disputed.append(loss)
                    if (2 * ones > mass) == bit:
                        corrected += 1
                    else:
                        spoiled += 1
                # Independent observed-label ratio with integer masses. Abstentions add zero.
                observed = grid if bit else SCALE - grid
                votes = ones if bit else mass - ones
                ratios.append(math.log2((99 * observed * mass + SCALE * votes) / (100 * observed * mass)))
            vote.observe(bit)
            if reference is not None:
                prefix += str(bit)

    before, after, gain = map(math.fsum, (baseline, blended, ratios))
    need(all(map(math.isfinite, (before, after, gain))) and abs(before - after - gain) < 1e-8,
         "score cross-check")
    need(corrected + spoiled == len(disputed), "disagreement count")
    return dict(start=start, end=end, bits=len(baseline), checked_bytes=checked,
                eligible_bytes=eligible_bytes, eligible_bits=eligible_bits,
                disagreements=len(disputed), corrected=corrected, spoiled=spoiled,
                disagreement_loss_bits=math.fsum(disputed), incumbent_bits=before,
                blended_bits=after, gain_bits=gain)


def decision(windows):
    need(len(windows) == 2 and all(math.isfinite(w["gain_bits"]) for w in windows),
         "incomplete or nonfinite screen")
    if any(w["disagreements"] < 256 for w in windows):
        return "blocked"
    if any(w["gain_bits"] < 8 or w["positive_quarters"] < 3 for w in windows):
        return "fail"
    return "pass"


def score(raw, rows):
    """Run once on the authenticated intermediate and aligned pre-update trace."""
    need(len(raw) == ENDS[-1] and len(rows) == len(raw) * 8 * ROW.size, "capture length")
    vote = Vote()
    for t in range(ENDS[0]):
        for shift in reversed(range(8)):
            vote.predict()  # Warm up on the same clock, without scoring the prefix.
            vote.observe((raw[t] >> shift) & 1)

    windows = []
    for start, end in zip(ENDS[:2], ENDS[1:3], strict=True):
        quarters = [score_range(vote, raw, rows, t, t + QUARTER)
                    for t in range(start, end, QUARTER)]
        need(len(quarters) == 4 and all(q["checked_bytes"] == 64 for q in quarters),
             "missing history checks")
        w: dict[str, int | float] = dict(start=start, end=end)
        for name in ("bits", "checked_bytes", "eligible_bytes", "eligible_bits", "disagreements",
                     "corrected", "spoiled"):
            w[name] = sum(q[name] for q in quarters)
        for name in ("disagreement_loss_bits", "incumbent_bits", "blended_bits", "gain_bits"):
            w[name] = math.fsum(q[name] for q in quarters)
        need(w["bits"] == 524288 and abs(w["incumbent_bits"] - w["blended_bits"] - w["gain_bits"]) < 1e-8,
             "window score cross-check")
        w["ideal_bytes"] = w["gain_bits"] / 8
        w["positive_quarters"] = sum(q["gain_bits"] > 0 for q in quarters)
        windows.append(dict(w, quarters=quarters))
    return dict(windows=windows, decision=decision(windows))
