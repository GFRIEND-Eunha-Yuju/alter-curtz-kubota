import Mathlib.Data.Int.Interval
import Mathlib.Data.Set.Card
import Mathlib.Data.ZMod.Basic
import Mathlib.Tactic.NormNum

/-! Integer representation counts for the two parity cases of Tunnell's criterion. -/

namespace ACK

/-- For even `d`, halve the target in the natural numbers and use coefficient four. -/
def triples (d u : ℕ) : Set (ℤ × ℤ × ℤ) :=
  {p | p.1 ^ 2 + (if d % 2 = 0 then (4 : ℤ) else 2) * p.2.1 ^ 2 +
    (u : ℤ) * p.2.2 ^ 2 = ↑(if d % 2 = 0 then d / 2 else d)}

/-- The number of ordered, signed representations. -/
noncomputable def R (d u : ℕ) : ℕ := (triples d u).ncard

private theorem mem_box {x : ℤ} {d : ℕ} (h : x ^ 2 ≤ (d : ℤ)) :
    x ∈ Set.Icc (-(d : ℤ)) (d : ℤ) := by
  have hn := Int.le_self_sq (-x)
  rw [neg_sq] at hn
  exact ⟨by omega, (Int.le_self_sq x).trans h⟩

/-- Positive coefficients bound all three coordinates in the finite box `[-d,d]^3`. -/
theorem triples_finite (d u : ℕ) (hu : 0 < u) : (triples d u).Finite := by
  have box := Set.finite_Icc (-(d : ℤ)) (d : ℤ)
  apply (box.prod (box.prod box)).subset
  rintro ⟨x, y, z⟩ h
  let t : ℤ := if d % 2 = 0 then 4 else 2
  let m : ℕ := if d % 2 = 0 then d / 2 else d
  change x ^ 2 + t * y ^ 2 + (u : ℤ) * z ^ 2 = (m : ℤ) at h
  have ht : 1 ≤ t := by unfold t; split <;> decide
  have hm : m ≤ d := by unfold m; split <;> omega
  have hy := le_mul_of_one_le_left (sq_nonneg y) ht
  have hz := le_mul_of_one_le_left (sq_nonneg z) (show 1 ≤ (u : ℤ) by omega)
  have hx0 := sq_nonneg x
  have hy0 := sq_nonneg y
  have hz0 := sq_nonneg z
  exact ⟨mem_box (x := x) (by omega), mem_box (x := y) (by omega),
    mem_box (x := z) (by omega)⟩

private theorem odd_obstruction (x y : ZMod 8) :
    x ^ 2 + 2 * y ^ 2 ≠ 5 ∧ x ^ 2 + 2 * y ^ 2 ≠ 7 := by
  revert x y
  decide

private theorem even_obstruction (x y : ZMod 4) : x ^ 2 + 4 * y ^ 2 ≠ 3 := by
  revert x y
  decide

/-- The last term vanishes modulo eight; for even `d` only modulo four is needed. -/
theorem triples_empty {d u : ℕ} (hd : d % 8 = 5 ∨ d % 8 = 6 ∨ d % 8 = 7)
    (hu : 8 ∣ u) : triples d u = ∅ := by
  apply Set.eq_empty_of_forall_notMem
  rintro ⟨x, y, z⟩ h
  change x ^ 2 + (if d % 2 = 0 then (4 : ℤ) else 2) * y ^ 2 + (u : ℤ) * z ^ 2 =
    ↑(if d % 2 = 0 then d / 2 else d) at h
  by_cases he : d % 2 = 0
  · rw [ite_eq_left he, ite_eq_left he] at h
    generalize hm : d / 2 = m at h
    have hc := congrArg (fun v : ℤ ↦ (v : ZMod 4)) h
    push_cast at hc
    rw [← ZMod.natCast_mod u 4, show u % 4 = 0 by omega, Nat.cast_zero, zero_mul,
      add_zero, ← ZMod.natCast_mod m 4, show m % 4 = 3 by omega] at hc
    exact even_obstruction x y (by simpa using hc)
  · rw [ite_eq_right he, ite_eq_right he] at h
    have hc := congrArg (fun v : ℤ ↦ (v : ZMod 8)) h
    push_cast at hc
    rw [← ZMod.natCast_mod u 8, Nat.mod_eq_zero_of_dvd hu, Nat.cast_zero, zero_mul,
      add_zero, ← ZMod.natCast_mod d 8] at hc
    rcases (show d % 8 = 5 ∨ d % 8 = 7 by omega) with h5 | h7
    · rw [h5] at hc
      exact (odd_obstruction x y).1 (by simpa using hc)
    · rw [h7] at hc
      exact (odd_obstruction x y).2 (by simpa using hc)

/-- Both representation counts vanish on the three target residue classes. -/
theorem counts_zero {d : ℕ} (hd : d % 8 = 5 ∨ d % 8 = 6 ∨ d % 8 = 7) :
    R d 8 = 0 ∧ R d 32 = 0 := by
  unfold R
  rw [triples_empty hd (by decide : 8 ∣ 8), triples_empty hd (by decide : 8 ∣ 32),
    Set.ncard_empty]
  exact ⟨rfl, rfl⟩

end ACK
