import OAI.NumberTheory.BSD.WeakBSD
import Native.Adapter

/-! This module needs the actual OpenAI proof, not a challenge statement. -/
namespace ACK

theorem rank_formula : UniversalRankFormula :=
  adapt_order (@WeierstrassCurve.Affine.Rat.weakBSD)

/-- The Alter–Curtz–Kubota assertion with all the witnesses and no rank hypothesis. -/
theorem alter_curtz_kubota (n : ℕ) (h : n % 8 = 5 ∨ n % 8 = 6 ∨ n % 8 = 7) :
    ∃ a b c : ℚ, 0 < a ∧ 0 < b ∧ 0 < c ∧ a ^ 2 + b ^ 2 = c ^ 2 ∧ a * b / 2 = (n : ℚ) :=
  ack_from_universal rank_formula h

end ACK
