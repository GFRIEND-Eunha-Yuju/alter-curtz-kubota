import ACK.Triangle
import Mathlib.Data.Nat.Squarefree

/-! Scaling rational triangles and passing to the squarefree part. -/

namespace ACK

/-- The residue classes in the Alter–Curtz–Kubota conjecture. -/
def Target (n : ℕ) : Prop := n % 8 = 5 ∨ n % 8 = 6 ∨ n % 8 = 7

/-- A nonzero integral dilation multiplies the area by the square of the factor. -/
theorem scale {k d : ℕ} (hk : 0 < k) (h : Congruent d) : Congruent (k ^ 2 * d) := by
  obtain ⟨a, b, c, ha, hb, hc, hpyth, harea⟩ := h
  have hkq : 0 < (k : ℚ) := Nat.cast_pos.mpr hk
  refine ⟨k * a, k * b, k * c, by positivity, by positivity, by positivity, ?_, ?_⟩
  · rw [mul_pow, mul_pow, mul_pow, ← mul_add, hpyth]
  · push_cast
    rw [← harea]
    ring

/-- Dividing all sides by the same positive rational gives the converse. -/
theorem scale_iff {k d : ℕ} (hk : 0 < k) : Congruent (k ^ 2 * d) ↔ Congruent d := by
  refine ⟨?_, scale hk⟩
  rintro ⟨a, b, c, ha, hb, hc, hpyth, harea⟩
  have hkq : 0 < (k : ℚ) := Nat.cast_pos.mpr hk
  refine ⟨a / k, b / k, c / k, by positivity, by positivity, by positivity, ?_, ?_⟩
  · rw [div_pow, div_pow, div_pow, ← add_div, hpyth]
  · push_cast at harea
    calc
      _ = a * b / 2 / (k : ℚ) ^ 2 := by ring
      _ = _ := by rw [harea, mul_div_cancel_left₀ _ (pow_ne_zero _ hkq.ne')]

/-- Only an odd square can occur, and it leaves the residue unchanged. -/
theorem residue_of_square {k d : ℕ} (h : Target (k ^ 2 * d)) :
    k % 2 = 1 ∧ k ^ 2 % 8 = 1 ∧ d % 8 = (k ^ 2 * d) % 8 := by
  have table : ∀ i j : Fin 8,
      Target (i.val ^ 2 * j.val) → i.val % 2 = 1 ∧ i.val ^ 2 % 8 = 1 := by
    unfold Target
    decide
  have hs : k ^ 2 % 8 = (k % 8) ^ 2 % 8 := Nat.pow_mod k 2 8
  have hm : (k ^ 2 * d) % 8 = ((k % 8) ^ 2 * (d % 8)) % 8 := by
    rw [Nat.mul_mod, hs, Nat.mod_mul_mod]
  unfold Target at h
  rw [hm] at h
  obtain ⟨h₁, h₂⟩ := table ⟨k % 8, by omega⟩ ⟨d % 8, by omega⟩ h
  change k % 8 % 2 = 1 at h₁
  change (k % 8) ^ 2 % 8 = 1 at h₂
  have hsq := hs.trans h₂
  refine ⟨by omega, hsq, ?_⟩
  rw [Nat.mul_mod, hsq, one_mul, Nat.mod_mod]

/-- Reduction to a positive squarefree argument without a restriction on the original integer. -/
theorem reduce_to_squarefree
    (step : ∀ d : ℕ, 0 < d → Squarefree d → Target d → Congruent d)
    {n : ℕ} (h : Target n) : Congruent n := by
  have hn : 0 < n := by unfold Target at h; omega
  obtain ⟨d, k, hd, hk, he, hsf⟩ := Nat.sq_mul_squarefree_of_pos hn
  subst n
  have hres := (residue_of_square h).2.2
  apply scale hk
  apply step d hd hsf
  unfold Target
  rw [hres]
  exact h

end ACK
