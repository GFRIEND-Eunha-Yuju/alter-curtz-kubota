import Independent.Statement
import Native.Proof

namespace TriangleSpec

theorem checked : Target := @ACK.alter_curtz_kubota

theorem doubled : DoubledArea := by
  intro n h
  obtain ⟨a,b,c,ha,hb,hc,hp,hs⟩ := ACK.alter_curtz_kubota n h
  refine ⟨a,b,c,ha,hb,hc,?_,?_⟩
  · simpa only [pow_two] using hp
  · exact (div_eq_iff (by norm_num : (2 : ℚ) ≠ 0)).mp hs |>.trans (mul_comm _ _)

end TriangleSpec

#print TriangleSpec.Target
#print TriangleSpec.DoubledArea
#print axioms TriangleSpec.checked
#print axioms TriangleSpec.doubled
