import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Algebra.Order.BigOperators.Group.Finset

/-! Exact arithmetic for the finite auctions. All quantities are rational.
The interval formulas below integrate affine functions of a uniform value.
For the binary example the tail is affine between its specified knots. -/

namespace ExactMyersonCapBidding

/-- Integral of (v - b) on [l,r] under the uniform density. -/
def surplus (b l r : ℚ) : ℚ := (r - l) * ((l + r) / 2 - b)

/-- Utility and unconditional mean bid at cutoffs l,r for the three-bid grid.
The middle bid wins with probability w; the top bid wins surely. -/
def utility (w l r : ℚ) : ℚ :=
  w * surplus (1/4) l r + surplus (1/2) r 1

def cost (l r : ℚ) : ℚ := (r - l) / 4 + (1 - r) / 2

theorem uniform_monopoly (v : ℚ) :
    v*(1-v) ≤ 1/4 ∧ (1/2 : ℚ)*(1-1/2) = 1/4 := by
  constructor
  · nlinarith [sq_nonneg (v - 1/2)]
  · norm_num

theorem sharp_coefficient (q : ℚ) :
    1/8 - surplus (1/2) (1-q) 1 = 2 * (q/2 - 1/4)^2 := by
  unfold surplus
  ring

theorem adjacent_crossings (v lam : ℚ) :
    (v-1/4)/3 - lam/4 = (v-(1/4+3*lam/4))/3 ∧
    (v-1/2-lam/2) - ((v-1/4)/3-lam/4) = 2*(v-(5/8+3*lam/8))/3 := by
  constructor <;> ring

theorem individual_envelope (v lam : ℚ) (hhi : lam ≤ 1) :
    let mid := (v-1/4)/3-lam/4
    let top := v-1/2-lam/2
    max 0 (max mid top) =
      if v ≤ 1/4 + 3*lam/4 then 0 else if v ≤ 5/8 + 3*lam/8 then mid else top := by
  dsimp only
  split_ifs with h₁ h₂
  · exact max_eq_left (max_le (by linarith) (by linarith))
  · rw [max_eq_left (show v-1/2-lam/2 ≤ (v-1/4)/3-lam/4 by linarith)]
    exact max_eq_right (by linarith)
  · rw [max_eq_right (show (v-1/4)/3-lam/4 ≤ v-1/2-lam/2 by linarith)]
    exact max_eq_right (by linarith)

theorem cost_frontier (lam : ℚ) :
    let l := 1/4 + 3*lam/4
    let r := 5/8 + 3*lam/8
    cost l r = (9/32)*(1-lam) ∧
    utility (1/3) (1/4) (5/8) - utility (1/3) l r =
      (16/9)*(9/32 - cost l r)^2 := by
  dsimp [cost, utility, surplus]
  constructor <;> ring

theorem individual_round :
    cost (1/3) (2/3) = 1/4 ∧ utility (1/3) (1/4) (5/8) = 9/64 ∧
    utility (1/3) (1/3) (2/3) = 5/36 ∧
    utility (1/3) (1/4) (5/8) - utility (1/3) (1/3) (2/3) = 1/576 := by
  norm_num [cost, utility, surplus]

/-- Trapezoid area on a segment of the survival curve. -/
def area (l r sl sr : ℚ) : ℚ := (r-l)*(sl+sr)/2

def tail (v : ℚ) : ℚ :=
  if v ≤ 1/8 then 1 else if v ≤ 1/6 then 2-8*v
  else if v ≤ 1/3 then 1-2*v else (1-v)/2

theorem binary_monopoly (v : ℚ) :
    v * tail v ≤ 1/8 ∧ (1/4 : ℚ) * tail (1/4) = 1/8 := by
  constructor
  · unfold tail
    split_ifs with h₁ h₂ h₃
    · linarith
    · nlinarith [sq_nonneg (v - 1/8)]
    · nlinarith [sq_nonneg (v - 1/4)]
    · nlinarith [sq_nonneg (v - 1/2)]
  · norm_num [tail]

def bid : ℚ := 9/32

/-- Area up to x in the final affine segment, for 1/3 ≤ x ≤ 1. -/
def tailAreaLast (x : ℚ) : ℚ :=
  area 0 (1/8) 1 1 + area (1/8) (1/6) 1 (2/3) +
  area (1/6) (1/3) (2/3) (1/3) + area (1/3) x (1/3) (tail x)

/-- E[V] - E[min(V,2b)]/2 is the static utility at cutoff 2b. -/
def binaryStatic : ℚ := tailAreaLast 1 - tailAreaLast (2*bid)/2
def binaryPlayed : ℚ := tailAreaLast 1 - bid/2

theorem binary_static_line (v : ℚ) :
    max (v/2) (v-bid) = v - min v (2*bid)/2 := by
  by_cases h : v ≤ 2*bid
  · rw [min_eq_left h, max_eq_left (show v-bid ≤ v/2 by linarith)]
    ring
  · rw [min_eq_right (le_of_not_ge h), max_eq_right (show v/2 ≤ v-bid by linarith)]
    ring

theorem binary_separation :
    tailAreaLast 1 = 17/48 ∧ tailAreaLast (2*bid) = 941/3072 ∧
    binaryStatic = 1235/6144 ∧ binaryPlayed = 41/192 ∧
    binaryStatic - binaryPlayed = -(77/6144) ∧ bid/2 - 1/8 = 1/64 := by
  norm_num [binaryStatic, binaryPlayed, tailAreaLast, area, tail, bid]

theorem binary_benchmarks :
    let truncatedAtBid := area 0 (1/8) 1 1 + area (1/8) (1/6) 1 (2/3) +
      area (1/6) bid (2/3) (tail bid)
    bid * tail bid = 63/512 ∧
    (bid - truncatedAtBid)/2 = 179/6144 ∧ bid/2 = 9/64 := by
  norm_num [bid, tail, area]

/-- A payment for a bid in {0,b} is bounded by the posted-price
payment at b when the bid is no larger than the value. -/
theorem two_bid_payment (v s h b : ℚ) (hb : 0 ≤ b)
    (hs : s = 0 ∨ s = b) (hv : s ≤ v) :
    (if h ≤ s then s else 0) ≤ (if b ≤ v then b else 0) := by
  rcases hs with rfl | rfl
  · by_cases hval : b ≤ v <;> simp [hval, hb]
  · simp [hv]
    split <;> simp_all

/-- Sum the pointwise bound under any nonnegative rational masses.
For probability masses, the right-hand benchmark M can be Myerson revenue. -/
theorem two_bid_cap {ι : Type*} (types : Finset ι)
    (mass value action reserve : ι → ℚ) (b M : ℚ) (hb : 0 ≤ b)
    (hm : ∀ i ∈ types, 0 ≤ mass i)
    (hs : ∀ i ∈ types, action i = 0 ∨ action i = b)
    (hv : ∀ i ∈ types, action i ≤ value i)
    (posted : ∑ i ∈ types, mass i * (if b ≤ value i then b else 0) ≤ M) :
    ∑ i ∈ types, mass i * (if reserve i ≤ action i then action i else 0) ≤ M := by
  apply le_trans _ posted
  exact Finset.sum_le_sum fun i hi =>
    mul_le_mul_of_nonneg_left (two_bid_payment _ _ _ _ hb (hs i hi) (hv i hi)) (hm i hi)

/-- Both policies are non-overbidding. The high round uses just the top
bid at cutoff 1/2; the low round uses the nested cutoffs 1/4 and 2/3. -/
theorem three_bid_separation :
    let high := surplus (1/2) (1/2) 1
    let low := utility 1 (1/4) (2/3)
    let played := (high + low)/2
    let static := utility (1/2) (1/4) (3/4)
    let payment := ((1/2)*(1-1/2) + cost (1/4) (2/3))/2
    high = 1/8 ∧ low = 19/96 ∧ cost (1/4) (2/3) = 13/48 ∧
    played = 31/192 ∧ static = 5/32 ∧ static - played = -(1/192) ∧
    payment = 25/96 ∧ payment - 1/4 = 1/96 := by
  norm_num [surplus, utility, cost]

#print axioms uniform_monopoly
#print axioms sharp_coefficient
#print axioms adjacent_crossings
#print axioms individual_envelope
#print axioms cost_frontier
#print axioms individual_round
#print axioms binary_monopoly
#print axioms binary_static_line
#print axioms binary_separation
#print axioms binary_benchmarks
#print axioms two_bid_payment
#print axioms two_bid_cap
#print axioms three_bid_separation

end ExactMyersonCapBidding
