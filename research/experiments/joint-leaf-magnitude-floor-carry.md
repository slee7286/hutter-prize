# Why five final shifts suffice

[Joint-leaf magnitude floor](joint-leaf-magnitude-floor.md) · 25 December 2026 · local proof, not a codec replay.

In [`Encoder::shift`](../tools/weight_tables/transcode.hpp#L10-L30), the initial cache counts as one pending byte. A drain appends the cache byte and then `pending − 1` further bytes, with the carry added modulo 256, before leaving one new cache byte. Otherwise no bytes settle and pending increases by one. Either way the sum of settled and pending grows by one. For example two deferrals followed by a carry release three bytes, including two `0xff` bytes that wrap to zero. The example below checks the count for those three drain decisions, not reachability of a specific history.

[`main.cpp`](../tools/weight_tables/main.cpp#L21-L30) calls `shift` five times with no intervening updates. The low part is truncated to 32 bits after each left shift. Four such shifts clear it; the fifth must drain. For **any** normalization history and first four drain decisions, the number of bytes written is therefore the number of normalization shifts plus five. The last pending byte is not written. Apply once per stream, not per tensor.

The proof models counts as naturals. There is room: at most 23,218,749 original matrix decisions (fewer folded) plus 1,520,440 other decisions. A positive interval needs at most three radix-256 shifts to reach 2²⁴. Even 74,217,572 shifts including flush leave pending below 2³². The power-of-two modulus models the local cast; high bits of the left shift cannot affect its low 32 bits. The proof does not verify the C++ compiler, probability calculation, actual output contents or a new inverse.

## Lean 4.37.1

From the repository root, read this single block on stdin. No packages beyond the installed toolchain. `#print axioms` reported only `propext`, `Classical.choice`, `Quot.sound`.

```sh
python3 -B -c 'from pathlib import Path; print(Path("research/experiments/joint-leaf-magnitude-floor-carry.md").read_text().split("```lean\n")[1].split("```")[0])' | elan run leanprover/lean4:v4.37.1 lean -DwarningAsError=true --stdin
```

```lean
import Std

namespace Packed11

-- State: settled byte count, pending count (cache included).
def step (s : Nat × Nat) (drain : Bool) : Nat × Nat :=
  if drain then (s.1 + s.2, 1) else (s.1, s.2 + 1)

theorem tally (s : Nat × Nat) (ds : List Bool) :
    (ds.foldl step s).1 + (ds.foldl step s).2 = s.1 + s.2 + ds.length := by
  induction ds generalizing s with
  | nil => simp
  | cons d ds ih =>
    simp only [List.foldl_cons, List.length_cons, ih]
    cases d <;> simp [step] <;> omega

def shift (x : Nat) := (x * 256) % 4294967296

def drains (x : Nat) : Bool := decide (x < 4278190080 ∨ x ≥ 4294967296)

theorem zero4 (x : Nat) : shift (shift (shift (shift x))) = 0 := by
  unfold shift
  omega

theorem finished (norm firstFour : List Bool) (h : firstFour.length = 4) (x : Nat) :
    step ((norm ++ firstFour).foldl step (0, 1))
      (drains (shift (shift (shift (shift x))))) = (norm.length + 5, 1) := by
  rw [zero4]
  have t := tally (0, 1) (norm ++ firstFour)
  rw [List.length_append, h] at t
  change (((norm ++ firstFour).foldl step (0, 1)).1 +
          ((norm ++ firstFour).foldl step (0, 1)).2, 1) = _
  rw [t]
  simp [Nat.add_left_comm]

example : ([0xfffffff0, 0xfffff000, 0x100000000].map drains).foldl step (0, 1) =
    (3, 1) := by decide
#print axioms Packed11.finished
end Packed11
```
