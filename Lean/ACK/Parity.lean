import ACK.Counts
import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Tactic.Ring

/-! The parity split of the signed, ordered representations with coefficient eight. -/

namespace ACK

/-- Representations with an even last coordinate, including zero. -/
def evenTriples (d : ℕ) : Set (ℤ × ℤ × ℤ) :=
  {p ∈ triples d 8 | Even p.2.2}

/-- Representations with an odd last coordinate. -/
def oddTriples (d : ℕ) : Set (ℤ × ℤ × ℤ) :=
  {p ∈ triples d 8 | Odd p.2.2}

/-- Take the difference in the integers, before any cancellation. -/
noncomputable def balance (d : ℕ) : ℤ :=
  ((evenTriples d).ncard : ℤ) - ((oddTriples d).ncard : ℤ)

/-- Double only the last coordinate, preserving its sign. -/
def doubleZ (p : ℤ × ℤ × ℤ) : ℤ × ℤ × ℤ := (p.1, p.2.1, 2 * p.2.2)

private theorem doubleZ_mem_iff (d : ℕ) (p : ℤ × ℤ × ℤ) :
    doubleZ p ∈ triples d 8 ↔ p ∈ triples d 32 := by
  have h : (↑(8 : ℕ) : ℤ) * (2 * p.2.2) ^ 2 = (↑(32 : ℕ) : ℤ) * p.2.2 ^ 2 := by
    push_cast
    ring
  simp only [doubleZ, triples, Set.mem_ofPred_eq, h]

/-- The inverse on the even slice is exact halving, also for negative coordinates. -/
theorem doubleZ_bijOn (d : ℕ) : Set.BijOn doubleZ (triples d 32) (evenTriples d) := by
  refine ⟨?_, ?_, ?_⟩
  · intro p hp
    exact ⟨(doubleZ_mem_iff d p).2 hp, even_iff_two_dvd.mpr ⟨p.2.2, rfl⟩⟩
  · rintro ⟨x, y, z⟩ _ ⟨a, b, c⟩ _ h
    simp only [doubleZ, Prod.mk.injEq] at h
    exact Prod.ext h.1 (Prod.ext h.2.1 (by change z = c; omega))
  · rintro ⟨x, y, z⟩ ⟨hp, hz⟩
    change Even z at hz
    obtain ⟨w, rfl⟩ := even_iff_two_dvd.mp hz
    exact ⟨(x, y, w), (doubleZ_mem_iff d (x, y, w)).1 hp, rfl⟩

/-- Doubling gives the even count without a factor of two. -/
theorem evenTriples_ncard (d : ℕ) : (evenTriples d).ncard = R d 32 :=
  (doubleZ_bijOn d).ncard_eq.symm

private theorem even_finite (d : ℕ) : (evenTriples d).Finite :=
  (triples_finite d 8 (by decide)).sep (fun p => Even p.2.2)

private theorem odd_finite (d : ℕ) : (oddTriples d).Finite :=
  (triples_finite d 8 (by decide)).sep (fun p => Odd p.2.2)

/-- The two disjoint finite slices account for every representation. -/
theorem parity_partition (d : ℕ) :
    (evenTriples d).ncard + (oddTriples d).ncard = R d 8 := by
  have hd : Disjoint (evenTriples d) (oddTriples d) := by
    exact Set.disjoint_left.mpr fun _ he ho => (Int.not_even_iff_odd.mpr ho.2) he.2
  have hu : evenTriples d ∪ oddTriples d = triples d 8 := by
    ext p
    simp only [evenTriples, oddTriples, Set.mem_union, Set.mem_ofPred_eq, ← Int.not_even_iff_odd]
    exact ⟨fun h => h.elim And.left And.left, fun hp =>
      (em (Even p.2.2)).imp (And.intro hp) (And.intro hp)⟩
  rw [← Set.ncard_union_eq hd (even_finite d) (odd_finite d), hu]
  rfl

theorem balance_eq (d : ℕ) : balance d = 2 * (R d 32 : ℤ) - (R d 8 : ℤ) := by
  have h := parity_partition d
  unfold balance
  rw [evenTriples_ncard d] at h ⊢
  omega

/-- Summing a sign for each triple recovers the difference of the two counts. -/
theorem signed_sum_eq_balance (d : ℕ) :
    (∑ p ∈ (triples_finite d 8 (by decide)).toFinset,
      if Even p.2.2 then (1 : ℤ) else -1) = balance d := by
  let s := (triples_finite d 8 (by decide)).toFinset
  have he : s.filter (fun p => Even p.2.2) = (even_finite d).toFinset := by
    ext p
    simp [s, evenTriples]
  have ho : s.filter (fun p => ¬ Even p.2.2) = (odd_finite d).toFinset := by
    ext p
    simp [s, oddTriples, Int.not_even_iff_odd]
  rw [Finset.sum_ite, he, ho, Finset.sum_const, Finset.sum_const, balance,
    Set.ncard_eq_toFinset_card _ (even_finite d), Set.ncard_eq_toFinset_card _ (odd_finite d)]
  simp [sub_eq_add_neg]

/-- The signed sum identity holds for every natural target, with no residue restriction. -/
theorem signed_sum_eq (d : ℕ) :
    (∑ p ∈ (triples_finite d 8 (by decide)).toFinset,
      if Even p.2.2 then (1 : ℤ) else -1) = 2 * (R d 32 : ℤ) - (R d 8 : ℤ) :=
  (signed_sum_eq_balance d).trans (balance_eq d)

end ACK
