import ACK.Reduction
import ACK.Counts

/-! Downstream use of the sufficient direction of Tunnell's criterion. -/

namespace ACK

/-- The external count-to-triangle implication, for all positive squarefree arguments. -/
def TunnellSufficiency : Prop :=
  ∀ d : ℕ, 0 < d → Squarefree d → R d 8 = 2 * R d 32 → Congruent d

/-- The sufficient direction applies because the two representation sets are empty. -/
theorem ack_of_tunnell (criterion : TunnellSufficiency) {n : ℕ} (h : Target n) :
    Congruent n := by
  apply reduce_to_squarefree _ h
  intro d hd hsf hres
  obtain ⟨h₈, h₃₂⟩ := counts_zero hres
  exact criterion d hd hsf (by rw [h₈, h₃₂, mul_zero])

end ACK
