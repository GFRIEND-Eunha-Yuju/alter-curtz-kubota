import ACK

/-! Cast compatibility with the public weak BSD statement. This file does not
import a rank theorem. Its explicit premise is discharged only in Native.Proof. -/
namespace ACK

theorem adapt_order
    (bsd : ∀ (E : WeierstrassCurve.Affine ℚ) [E.IsElliptic], ∃ M : ℂ → ℂ,
      (Meromorphic M ∧ ∀ s : ℂ, 3 / 2 < s.re → M s = E.LSeries s) ∧
      meromorphicOrderAt M 1 = Module.finrank ℤ E.Point) : UniversalRankFormula := by
  intro E hE
  obtain ⟨M, hM, ho⟩ := @bsd E hE
  refine ⟨M, hM, ?_⟩
  exact_mod_cast ho

end ACK
