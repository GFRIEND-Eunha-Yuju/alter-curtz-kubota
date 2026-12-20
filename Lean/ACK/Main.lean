import ACK.Analytic
import ACK.Functional
import ACK.Criterion
import ACK.Parity

/-! Two routes from explicit analytic inputs to the rational triangle. -/
namespace ACK

/-- The universal weak BSD signature, expanded without importing an upstream proof. -/
def UniversalRankFormula : Prop :=
  ∀ E : WeierstrassCurve.Affine ℚ, E.IsElliptic → ∃ M : ℂ → ℂ,
    (Meromorphic M ∧ ∀ s : ℂ, 3 / 2 < s.re → M s = E.LSeries s) ∧
    meromorphicOrderAt M 1 = ((Module.finrank ℤ E.Point : ℤ) : WithTop ℤ)

/-- Specialize the universal formulation to the actual curves, rearranging the conjunctions. -/
theorem specialize_rank (bsd : UniversalRankFormula) : RankFormula := by
  intro d _ he
  obtain ⟨M, ⟨hm, hs⟩, ho⟩ := bsd (curve d) he
  exact ⟨M, hm, hs, ho⟩

/-- The m = 1 consequence of points from vanishing on positive squarefree twists. -/
def PointsFromVanishing : Prop :=
  ∀ d : ℕ, 0 < d → Squarefree d → ∀ L : ℂ → ℂ, IsContinuation d L → L 1 = 0 →
    ∃ P : (curve d).Point, Function.Injective (fun a : ℤ ↦ a • P)

/-- The rank formula implies the weaker input, without any restriction on the order of the zero. -/
theorem points_of_bsd (bsd : RankFormula) : PointsFromVanishing := by
  intro d hd _ L hL hz
  exact infinite_of_rank (rank_of_zero bsd hd hL hz)

/-- The two gamma factors are regular on this strip. We do not evaluate a pointwise
product at gamma poles, where it need not equal the continued completed function. -/
def SignedEquation : Prop :=
  ∀ d : ℕ, 0 < d → Squarefree d → ∃ N : ℕ, 0 < N ∧ ∃ L : ℂ → ℂ,
    IsContinuation d L ∧ ∀ s : ℂ, 0 < s.re → s.re < 2 →
      completed N L s = signAt d * completed N L (2 - s)

/-- A central zero gives a triangle under the rank identity, even without squarefreeness. -/
theorem triangle_of_zero (bsd : RankFormula) {d : ℕ} (hd : 0 < d) {L : ℂ → ℂ}
    (hl : IsContinuation d L) (hz : L 1 = 0) : Congruent d := by
  exact (congruent_iff_point hd).mpr (point_of_rank (rank_of_zero bsd hd hl hz))

/-- Direct use of one infinite-order point from the central zero. -/
theorem triangle_of_points (pts : PointsFromVanishing) {d : ℕ} (hd : 0 < d)
    (hsf : Squarefree d) {L : ℂ → ℂ} (hl : IsContinuation d L) (hz : L 1 = 0) :
    Congruent d := by
  obtain ⟨P, hP⟩ := pts d hd hsf L hl hz
  exact (congruent_iff_point hd).mpr (point_of_infinite hP)

/-- The root-number route only needs the m = 1 case of points from vanishing. -/
theorem ack_of_points (pts : PointsFromVanishing) (fe : SignedEquation)
    {n : ℕ} (h : Target n) : Congruent n := by
  apply reduce_to_squarefree _ h
  intro d hd hsf hres
  obtain ⟨N, hN, L, hL, hfe⟩ := fe d hd hsf
  exact triangle_of_points pts hd hsf hL (zero_of_sign hres hN hfe)

/-- The rank-formula version for all n in the three residue classes. -/
theorem ack_of_bsd (bsd : RankFormula) (fe : SignedEquation) {n : ℕ} (h : Target n) :
    Congruent n := ack_of_points (points_of_bsd bsd) fe h

/-- The central-value implication needed for the second proof. -/
def CoefficientVanishing : Prop :=
  ∀ d : ℕ, 0 < d → Squarefree d → balance d = 0 →
    ∃ L : ℂ → ℂ, IsContinuation d L ∧ L 1 = 0

/-- The counting criterion also only needs a single infinite-order point. -/
theorem sufficiency_of_points (pts : PointsFromVanishing) (cf : CoefficientVanishing) :
    TunnellSufficiency := by
  intro d hd hsf heq
  have hb : balance d = 0 := by rw [balance_eq, heq]; push_cast; ring
  obtain ⟨L, hL, hz⟩ := cf d hd hsf hb
  exact triangle_of_points pts hd hsf hL hz

theorem sufficiency_of_bsd (bsd : RankFormula) (cf : CoefficientVanishing) :
    TunnellSufficiency := sufficiency_of_points (points_of_bsd bsd) cf

/-- Tunnell's central-value route, with the rank implication separately visible. -/
theorem ack_of_coefficient (bsd : RankFormula) (cf : CoefficientVanishing)
    {n : ℕ} (h : Target n) : Congruent n :=
  ack_of_tunnell (sufficiency_of_bsd bsd cf) h

end ACK
