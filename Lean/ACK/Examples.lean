import ACK.Reduction

/-! Explicit, unconditional checks, independent of the analytic hypotheses. -/
namespace ACK

theorem congruent_six : Congruent 6 :=
  of_point (x := 12) (y := 36) (by norm_num) (by norm_num) (by norm_num)

theorem congruent_seven : Congruent 7 :=
  of_point (x := 25) (y := 120) (by norm_num) (by norm_num) (by norm_num)

/-- These three families require no external number-theoretic hypothesis. -/
theorem three_families {k : ℕ} (hk : 0 < k) :
    Congruent (k ^ 2 * 5) ∧ Congruent (k ^ 2 * 6) ∧ Congruent (k ^ 2 * 7) :=
  ⟨scale hk congruent_five, scale hk congruent_six, scale hk congruent_seven⟩

theorem example_45 : Congruent 45 := by
  exact ⟨9 / 2, 20, 41 / 2, by norm_num, by norm_num, by norm_num, by norm_num, by norm_num⟩

end ACK
