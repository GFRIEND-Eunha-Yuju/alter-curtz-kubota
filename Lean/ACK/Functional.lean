import Mathlib.Analysis.SpecialFunctions.Gamma.Basic

/-! Central vanishing from a supplied signed functional equation. -/

namespace ACK

/-- Completion with the conductor and archimedean factors for the weight-two normalization. -/
noncomputable def completed (N : ℕ) (L : ℂ → ℂ) (s : ℂ) : ℂ :=
  (N : ℂ) ^ (s / 2) * (2 * (Real.pi : ℂ)) ^ (-s) * Complex.Gamma s * L s

/-- A residue-class sign convention, not a computation of any curve's root number. -/
def signAt (d : ℕ) : ℂ :=
  if d % 8 = 5 ∨ d % 8 = 6 ∨ d % 8 = 7 then -1 else 1

/-- A negative sign forces vanishing at the fixed point of `s ↦ 2 - s`.
Only the open strip where both gamma factors are regular is used.
The signed functional equation is an explicit hypothesis. -/
theorem zero_of_sign {d N : ℕ} {L : ℂ → ℂ}
    (hd : d % 8 = 5 ∨ d % 8 = 6 ∨ d % 8 = 7) (hN : 0 < N)
    (hfe : ∀ s : ℂ, 0 < s.re → s.re < 2 →
      completed N L s = signAt d * completed N L (2 - s)) : L 1 = 0 := by
  have hcenter := hfe 1 (by norm_num) (by norm_num)
  rw [signAt, ite_eq_left hd, neg_one_mul, show (2 : ℂ) - 1 = 1 by norm_num] at hcenter
  have htwo : (2 : ℂ) ≠ 0 := by norm_num
  have hzero : completed N L 1 = 0 := by
    have h : 2 * completed N L 1 = 0 := by
      rw [two_mul, ← eq_neg_iff_add_eq_zero]
      exact hcenter
    exact (mul_eq_zero.mp h).resolve_left htwo
  have hcond : (N : ℂ) ^ ((1 : ℂ) / 2) ≠ 0 :=
    Complex.cpow_ne_zero_iff.mpr (.inl (Nat.cast_ne_zero.mpr hN.ne'))
  have hpi : (2 * (Real.pi : ℂ)) ^ (-(1 : ℂ)) ≠ 0 :=
    Complex.cpow_ne_zero_iff.mpr
      (.inl (mul_ne_zero htwo (Complex.ofReal_ne_zero.mpr Real.pi_ne_zero)))
  rw [completed, Complex.Gamma_one, mul_one] at hzero
  exact (mul_eq_zero.mp hzero).resolve_left (mul_ne_zero hcond hpi)

end ACK
