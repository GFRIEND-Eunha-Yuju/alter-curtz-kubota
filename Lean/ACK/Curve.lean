import Mathlib.AlgebraicGeometry.EllipticCurve.Affine.Point
import Mathlib.LinearAlgebra.Dimension.Finrank
import Mathlib.Tactic.Ring
import Mathlib.Tactic.NormNum

/-! The congruent-number curve and the passage from positive rank to an affine point. -/

namespace ACK

open WeierstrassCurve

/-- The model `y² = x³ - d²x` over the rationals. -/
def curve (d : ℕ) : WeierstrassCurve.Affine ℚ := ⟨0, 0, 0, -(d : ℚ) ^ 2, 0⟩

/-- The discriminant of the model is `64 d⁶`. -/
theorem curve_elliptic {d : ℕ} (hd : 0 < d) : (curve d).IsElliptic := by
  have hΔ : (curve d).Δ = 64 * (d : ℚ) ^ 6 := by
    simp only [curve, Δ, b₂, b₄, b₆, b₈]
    ring
  refine ⟨isUnit_iff_ne_zero.mpr ?_⟩
  rw [hΔ]
  exact mul_ne_zero (by norm_num) (pow_ne_zero _ (Nat.cast_ne_zero.mpr hd.ne'))

/-- Extract one independent element without assuming finite generation or torsion-freeness. -/
theorem infinite_of_rank {G : Type} [AddCommGroup G]
    (hr : 0 < Module.finrank ℤ G) : ∃ P : G, Function.Injective (fun a : ℤ ↦ a • P) := by
  have h : 0 < Module.rank ℤ G := by
    by_contra! hz
    have hzero := le_antisymm hz bot_le
    simp [Module.finrank, hzero] at hr
  rw [Module.rank] at h
  obtain ⟨⟨s, hs⟩, hcard⟩ := exists_lt_of_lt_ciSup h
  obtain ⟨i⟩ : Nonempty s := Cardinal.mk_ne_zero_iff.mp hcard.ne'
  exact ⟨i, hs.linearIndependent.smul_left_injective i⟩

private theorem double_ne_zero {G : Type} [AddCommGroup G] {P : G}
    (hinj : Function.Injective (fun a : ℤ ↦ a • P)) : P + P ≠ 0 := by
  intro he
  apply two_ne_zero (α := ℤ)
  apply hinj
  change (2 : ℤ) • P = (0 : ℤ) • P
  rw [two_smul ℤ, zero_smul, he]

/-- An infinite-order point is neither at infinity nor on the line `y = 0`. -/
theorem point_of_infinite {d : ℕ} {P : (curve d).Point}
    (hinj : Function.Injective (fun a : ℤ ↦ a • P)) :
    ∃ x y : ℚ, y ≠ 0 ∧ y ^ 2 = x ^ 3 - (d : ℚ) ^ 2 * x := by
  have hP : P + P ≠ 0 := double_ne_zero hinj
  cases P with
  | zero => exact (hP (zero_add 0)).elim
  | some x y h =>
    refine ⟨x, y, ?_, ?_⟩
    · intro hy
      apply hP
      apply Affine.Point.add_self_of_Y_eq
      simp [Affine.negY, curve, hy]
    · simpa [curve, sub_eq_add_neg] using ((curve d).equation_iff x y).mp h.1

/-- Positive rank supplies the required nonzero ordinate. -/
theorem point_of_rank {d : ℕ} (hr : 0 < Module.finrank ℤ (curve d).Point) :
    ∃ x y : ℚ, y ≠ 0 ∧ y ^ 2 = x ^ 3 - (d : ℚ) ^ 2 * x := by
  obtain ⟨P, hP⟩ := infinite_of_rank hr
  exact point_of_infinite hP

end ACK
