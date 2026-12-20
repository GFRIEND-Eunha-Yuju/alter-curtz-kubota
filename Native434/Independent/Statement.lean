import Mathlib.Algebra.Order.Field.Rat

/- The statement is elaborated before importing any ACK, analytic port or OAI code. -/
namespace TriangleSpec

def Target : Prop :=
  ∀ n : ℕ, (n % 8 = 5 ∨ n % 8 = 6 ∨ n % 8 = 7) →
    ∃ a b c : ℚ, 0 < a ∧ 0 < b ∧ 0 < c ∧ a ^ 2 + b ^ 2 = c ^ 2 ∧ a * b / 2 = (n : ℚ)

def DoubledArea : Prop :=
  ∀ n : ℕ, (n % 8 = 5 ∨ n % 8 = 6 ∨ n % 8 = 7) →
    ∃ a b c : ℚ, 0 < a ∧ 0 < b ∧ 0 < c ∧ a * a + b * b = c * c ∧ a * b = 2 * (n : ℚ)

end TriangleSpec
