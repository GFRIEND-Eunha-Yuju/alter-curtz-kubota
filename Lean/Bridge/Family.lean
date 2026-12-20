import Bridge.Normalization
import BSDTrackA.BSDFamilyEven

/-! Family functional equations and the central zero, with no rank input. -/
namespace ACK
open Real

theorem curve_eq_ecn (d : ℕ) : curve d = (BsdB.ECN d).toAffine := rfl

/-- The odd case has conductor scale `32*d^2`; the even case `d=2*m` has scale `64*m^2`.
The scales are proved to work in the equation, not independently identified as minimal conductors. -/
theorem family_equation : SignedEquation := by
  intro d hd hs
  rcases Nat.even_or_odd d with he | ho
  · obtain ⟨m, heq⟩ := he
    rw [← two_mul] at heq
    subst d
    obtain ⟨hc, _, hm⟩ := Nat.squarefree_mul_iff.mp hs
    have ho := Nat.coprime_two_left.mp hc
    have hpos : 0 < m := ho.pos
    obtain ⟨L, Λ, hl, _, ha, hΛ, hf⟩ := BSDTrackA.ECN_even_analytic hm ho
    refine ⟨64 * m^2, by positivity, L, ⟨hl, fun s h ↦ (ha s h).symm⟩, ?_⟩
    apply reflected (A := 8 * m) (Λ := Λ) (by positivity) (by push_cast; ring) hΛ
    intro s
    rw [hf, sign_twice_odd ho]
  · obtain ⟨L, Λ, hl, _, ha, hΛ, hf⟩ := BSDTrackA.ECN_analytic hs ho
    refine ⟨32 * d^2, by positivity, L, ⟨hl, fun s h ↦ (ha s h).symm⟩, ?_⟩
    apply reflected (A := √32 * d) (Λ := Λ) (by positivity) ?_ hΛ
    · intro s
      rw [hf, sign_odd ho]
    · push_cast
      rw [mul_pow, Real.sq_sqrt (by norm_num)]

/-- Unconditional central vanishing for every squarefree argument in the three classes. -/
theorem central_zero {d : ℕ} (hs : Squarefree d) (ht : Target d) :
    ∃ L : ℂ → ℂ, IsContinuation d L ∧ L 1 = 0 := by
  have hd : 0 < d := by unfold Target at ht; omega
  obtain ⟨N, hN, L, hL, hf⟩ := family_equation d hd hs
  exact ⟨L, hL, zero_of_sign ht hN hf⟩

/-- The one-point consequence alone now suffices. -/
theorem ack_from_points (pts : PointsFromVanishing) {n : ℕ} (h : Target n) : Congruent n :=
  ack_of_points pts family_equation h

/-- Only a rank formula remains, with no separate root-number or continuation input. -/
theorem ack_from_rank (bsd : RankFormula) {n : ℕ} (h : Target n) : Congruent n :=
  ack_of_bsd bsd family_equation h

/-- The exact universal rank-formula input, displayed in expanded form. -/
theorem ack_from_universal
    (bsd : ∀ E : WeierstrassCurve.Affine ℚ, E.IsElliptic → ∃ M : ℂ → ℂ,
      (Meromorphic M ∧ ∀ s : ℂ, 3 / 2 < s.re → M s = E.LSeries s) ∧
      meromorphicOrderAt M 1 = ((Module.finrank ℤ E.Point : ℤ) : WithTop ℤ))
    {n : ℕ} (h : n % 8 = 5 ∨ n % 8 = 6 ∨ n % 8 = 7) :
    ∃ a b c : ℚ, 0 < a ∧ 0 < b ∧ 0 < c ∧ a ^ 2 + b ^ 2 = c ^ 2 ∧ a * b / 2 = (n : ℚ) :=
  ack_from_rank (specialize_rank bsd) h

end ACK
