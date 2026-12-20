import Native.Proof

#check @WeierstrassCurve.Affine.Rat.weakBSD
#check @ACK.rank_formula
#check @ACK.alter_curtz_kubota

-- Check against a separately written, fully expanded type.
example : ∀ n : ℕ, (n % 8 = 5 ∨ n % 8 = 6 ∨ n % 8 = 7) →
    ∃ a b c : ℚ, 0 < a ∧ 0 < b ∧ 0 < c ∧ a^2 + b^2 = c^2 ∧ a*b/2 = (n : ℚ) :=
  @ACK.alter_curtz_kubota

#print axioms WeierstrassCurve.Affine.Rat.weakBSD
#print axioms ACK.adapt_order
#print axioms ACK.rank_formula
#print axioms ACK.central_zero
#print axioms ACK.alter_curtz_kubota
