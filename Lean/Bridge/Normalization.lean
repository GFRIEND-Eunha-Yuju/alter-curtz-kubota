import ACK.Main
import Mathlib.Analysis.SpecialFunctions.Pow.Real
import Mathlib.NumberTheory.LegendreSymbol.JacobiSymbol

/-! The Mellin-transform normalization and the real residue signs in weight two. -/
namespace ACK
open Real

/-- For positive real scaling, passing between the two formulas introduces no root of unity. -/
theorem completed_eq_ratio {A : ℝ} {N : ℕ} (hA : 0 < A) (hN : (N : ℝ) = A ^ 2)
    (L : ℂ → ℂ) (s : ℂ) : completed N L s =
      ((A / (2 * π) : ℝ) : ℂ) ^ s * Complex.Gamma s * L s := by
  have hfirst : (N : ℂ) ^ (s / 2) = (A : ℂ) ^ s := by
    have hs : s / 2 = ((1 / 2 : ℝ) : ℂ) * s := by push_cast; ring
    rw [← Complex.ofReal_natCast, hs, Complex.cpow_mul_ofReal_nonneg (Nat.cast_nonneg N),
      ← Real.sqrt_eq_rpow, hN, Real.sqrt_sq hA.le]
  have hsecond : (2 * (π : ℂ)) ^ (-s) = (((2 * π : ℝ)⁻¹ : ℝ) : ℂ) ^ s := by
    have hpos : 0 ≤ 2 * π := by positivity
    have hh := Complex.cpow_mul_ofReal_nonneg hpos (-1) s
    simpa [Real.rpow_neg_one] using hh
  rw [completed, hfirst, hsecond, div_eq_mul_inv, Complex.ofReal_mul,
    Complex.mul_cpow_ofReal_nonneg hA.le (by positivity)]

/-- No primality hypothesis: the Jacobi symbol is evaluated for every odd argument. -/
theorem sign_odd {d : ℕ} (ho : Odd d) :
    ((ZMod.χ₄ (d : ZMod 4) : ℤ) : ℂ) * (jacobiSym 2 d : ℂ) = signAt d := by
  have h : d % 2 = 1 := Nat.odd_iff.mp ho
  rw [signAt, jacobiSym.at_two ho, ZMod.χ₄_nat_eq_if_mod_four, ZMod.χ₈_nat_eq_if_mod_eight]
  split_ifs <;> first | omega | norm_num

theorem sign_twice_odd {m : ℕ} (ho : Odd m) :
    ((ZMod.χ₄ (m : ZMod 4) : ℤ) : ℂ) = signAt (2*m) := by
  have h : m % 2 = 1 := Nat.odd_iff.mp ho
  rw [signAt, ZMod.χ₄_nat_eq_if_mod_four]
  split_ifs <;> first | omega | norm_num

/-- Reverse the reflected equation on the regular strip, by substituting the reflected argument. -/
theorem reflected {A : ℝ} {N d : ℕ} {L Λ : ℂ → ℂ} (hA : 0 < A) (hN : (N : ℝ) = A ^ 2)
    (hc : ∀ s : ℂ, 0 < s.re → Λ s = ((A / (2 * π) : ℝ) : ℂ) ^ s * Complex.Gamma s * L s)
    (hf : ∀ s : ℂ, Λ (2 - s) = signAt d * Λ s)
    (s : ℂ) (h : 0 < s.re) (h' : s.re < 2) :
    completed N L s = signAt d * completed N L (2 - s) := by
  have hp : 0 < (2 - s).re := by simp; linarith
  rw [completed_eq_ratio hA hN, completed_eq_ratio hA hN, ← hc s h, ← hc (2 - s) hp,
    ← hf, sub_sub_cancel]

end ACK
