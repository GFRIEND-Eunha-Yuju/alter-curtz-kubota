import Mathlib.Algebra.Order.Field.Rat
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

/-! Rational right triangles and affine points with nonzero ordinate. -/

namespace ACK

/-- A positive rational right triangle of area `n` exists. -/
def Congruent (n : ℕ) : Prop :=
  ∃ a b c : ℚ, 0 < a ∧ 0 < b ∧ 0 < c ∧ a ^ 2 + b ^ 2 = c ^ 2 ∧ a * b / 2 = (n : ℚ)

/-- Absolute values give positive sides even when the abscissa is negative. -/
theorem of_point {d : ℕ} (hd : 0 < d) {x y : ℚ} (hy : y ≠ 0)
    (he : y ^ 2 = x ^ 3 - (d : ℚ) ^ 2 * x) : Congruent d := by
  have hdq : 0 < (d : ℚ) := Nat.cast_pos.mpr hd
  have hprod : (x ^ 2 - (d : ℚ) ^ 2) * x = y ^ 2 := by rw [he]; ring
  have hn : (x ^ 2 - (d : ℚ) ^ 2) * x ≠ 0 := hprod ▸ pow_ne_zero 2 hy
  have hu := abs_pos.mpr (left_ne_zero_of_mul hn)
  have hx := abs_pos.mpr (right_ne_zero_of_mul hn)
  have hv := abs_pos.mpr hy
  refine ⟨|x ^ 2 - (d : ℚ) ^ 2| / |y|, 2 * (d : ℚ) * |x| / |y|,
    (x ^ 2 + (d : ℚ) ^ 2) / |y|, div_pos hu hv, ?_, ?_, ?_, ?_⟩
  · positivity
  · positivity
  · simp only [div_pow, mul_pow, sq_abs]
    ring
  · calc
      _ = (d : ℚ) * (|x ^ 2 - (d : ℚ) ^ 2| * |x|) / |y| ^ 2 := by ring
      _ = (d : ℚ) := by
        rw [← abs_mul, hprod, abs_sq, sq_abs, mul_div_cancel_right₀ _ (pow_ne_zero 2 hy)]

/-- The point `(-4, 6)` gives a triangle of area five. -/
theorem congruent_five : Congruent 5 := by
  exact of_point (x := -4) (y := 6) (by norm_num) (by norm_num) (by norm_num)

/-- For positive `d`, congruence is equivalent to a point off the horizontal axis. -/
theorem congruent_iff_point {d : ℕ} (hd : 0 < d) :
    Congruent d ↔ ∃ x y : ℚ, y ≠ 0 ∧ y ^ 2 = x ^ 3 - (d : ℚ) ^ 2 * x := by
  constructor
  · rintro ⟨a, b, c, ha, hb, hc, hpyth, harea⟩
    have hdq : 0 < (d : ℚ) := Nat.cast_pos.mpr hd
    let x := (d : ℚ) * (c + a) / b
    have hx : 0 < x := by unfold x; positivity
    have hbx : b * x = (d : ℚ) * (c + a) := by unfold x; field_simp
    have hrel : (b * x) ^ 2 - (b * (d : ℚ)) ^ 2 = 2 * (d : ℚ) * (b * x) * a := by
      rw [hbx]
      linear_combination -(d : ℚ) ^ 2 * hpyth
    have hab : a * b = (d : ℚ) * 2 := (div_eq_iff (by norm_num : (2 : ℚ) ≠ 0)).mp harea
    refine ⟨x, 2 * (d : ℚ) * x / b, by positivity, ?_⟩
    apply (mul_right_cancel₀ (pow_ne_zero 2 hb.ne'))
    rw [← mul_pow, div_mul_cancel₀ _ hb.ne']
    linear_combination -x * hrel - 2 * (d : ℚ) * x ^ 2 * hab
  · rintro ⟨x, y, hy, he⟩
    exact of_point hd hy he

end ACK
