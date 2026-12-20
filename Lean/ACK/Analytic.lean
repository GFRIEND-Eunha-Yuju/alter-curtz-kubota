import ACK.Curve
import Mathlib.AlgebraicGeometry.EllipticCurve.LFunction
import Mathlib.Analysis.Meromorphic.Order
import Mathlib.Analysis.Complex.CauchyIntegral

/-! Relating an entire continuation of the congruent-number L-series to the weak BSD order. -/

namespace ACK

open Filter Topology

/-- The defining series is used only on its right half-plane of absolute convergence. -/
def IsContinuation (d : ℕ) (L : ℂ → ℂ) : Prop :=
  Differentiable ℂ L ∧ ∀ s : ℂ, 3 / 2 < s.re → L s = (curve d).LSeries s

/-- The meromorphic weak BSD rank formula restricted to the congruent-number family. -/
def RankFormula : Prop :=
  ∀ d : ℕ, 0 < d → (curve d).IsElliptic → ∃ M : ℂ → ℂ, Meromorphic M ∧
    (∀ s : ℂ, 3 / 2 < s.re → M s = (curve d).LSeries s) ∧
    meromorphicOrderAt M 1 = ((Module.finrank ℤ (curve d).Point : ℤ) : WithTop ℤ)

/-- Agreement near `2` propagates through the complex plane as equality of punctured germs.
No equality of the chosen values at isolated singularities is needed. -/
theorem IsContinuation.eventuallyEq_nhdsNE {d : ℕ} {L M : ℂ → ℂ} (hL : IsContinuation d L)
    (hM : Meromorphic M) (hseries : ∀ s : ℂ, 3 / 2 < s.re → M s = (curve d).LSeries s)
    (z : ℂ) : M =ᶠ[𝓝[≠] z] L := by
  have hdiff : MeromorphicOn (M - L) Set.univ :=
    hM.meromorphicOn.sub (fun x _ ↦ (hL.1.analyticAt x).meromorphicAt)
  have htwo : meromorphicOrderAt (M - L) 2 = ⊤ := by
    apply meromorphicOrderAt_eq_top_iff.mpr
    have hre : ∀ᶠ s : ℂ in 𝓝 (2 : ℂ), 3 / 2 < s.re :=
      (Complex.continuous_re.tendsto (2 : ℂ)).eventually (lt_mem_nhds (by norm_num))
    filter_upwards [hre.filter_mono nhdsWithin_le_nhds] with s hs
    exact sub_eq_zero.mpr ((hseries s hs).trans (hL.2 s hs).symm)
  have hz := hdiff.meromorphicOrderAt_eq_top_of_isPreconnected isPreconnected_univ
    (Set.mem_univ 2) (Set.mem_univ z) htwo
  filter_upwards [meromorphicOrderAt_eq_top_iff.mp hz] with s hs
  exact sub_eq_zero.mp hs

/-- A central zero of the entire continuation forces positive rank under the rank formula. -/
theorem rank_of_zero (hBSD : RankFormula) {d : ℕ} (hd : 0 < d) {L : ℂ → ℂ}
    (hL : IsContinuation d L) (hz : L 1 = 0) : 0 < Module.finrank ℤ (curve d).Point := by
  obtain ⟨M, hM, hseries, hr⟩ := hBSD d hd (curve_elliptic hd)
  have hlim : Tendsto L (𝓝[≠] 1) (𝓝 0) := by
    rw [← hz]
    exact (hL.1.continuous.continuousAt.tendsto).mono_left nhdsWithin_le_nhds
  have hpos := (tendsto_zero_iff_meromorphicOrderAt_pos (hM 1)).mp
    (hlim.congr' (hL.eventuallyEq_nhdsNE hM hseries 1).symm)
  rw [hr] at hpos
  exact_mod_cast hpos

end ACK
