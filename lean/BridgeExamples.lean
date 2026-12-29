import Mathlib.Combinatorics.Hall.Basic
import Mathlib.Order.KonigLemma
import Mathlib.Combinatorics.SimpleGraph.Tutte
import Mathlib.Combinatorics.Nullstellensatz
import Mathlib.Combinatorics.Additive.CauchyDavenport
import Mathlib.Analysis.Convex.Birkhoff
import Mathlib.NumberTheory.Multiplicity
import Mathlib.Dynamics.PeriodicPts.Defs

open Finset Function
open scoped Pointwise
namespace ExternalExamples

-- The joint family is an intersection, never the two original families taken separately.
theorem commonSDR {ι α : Type*} [DecidableEq α] (s t : ι → Finset α)
    (h : ∀ J : Finset ι, J.card ≤ (J.biUnion fun i => s i ∩ t i).card) :
    ∃ f : ι → α, Injective f ∧ ∀ i, f i ∈ s i ∧ f i ∈ t i := by
  obtain ⟨f, hf, hmem⟩ :=
    (Finset.all_card_le_biUnion_card_iff_exists_injective (fun i => s i ∩ t i)).mp h
  exact ⟨f, hf, fun i => Finset.mem_inter.mp (hmem i)⟩

-- An obstruction only rules out perfect matchings on this fixed graph.
theorem excludesPerfect {V : Type*} [Fintype V] {G : SimpleGraph V}
    {U : Set V} (h : G.IsTutteViolator U) : ¬∃ M : G.Subgraph, M.IsPerfectMatching := by
  rintro ⟨M, hm⟩
  exact SimpleGraph.not_isTutteViolator_of_isPerfectMatching hm U h

theorem coherent {α : ℕ → Type*} [∀ i, Finite (α i)] [∀ i, Nonempty (α i)]
    (π : {i j : ℕ} → i ≤ j → α j → α i)
    (hrefl : ∀ ⦃i⦄ (a : α i), π (le_refl i) a = a)
    (htrans : ∀ ⦃i j k⦄ (ij : i ≤ j) (jk : j ≤ k) a, π ij (π jk a) = π (ij.trans jk) a) :
    ∃ f : (i : ℕ) → α i, ∀ ⦃i j⦄ (ij : i ≤ j), π ij (f j) = f i :=
  exists_seq_forall_proj_of_forall_finite π hrefl htrans (fun _ _ => Set.toFinite _)

-- Finite supports. The chosen point must make both factors nonzero.
theorem commonGrid {R σ : Type*} [CommRing R] [IsDomain R] [Finite σ]
    (f g : MvPolynomial σ R) (t : σ →₀ ℕ)
    (h : (f*g).coeff t ≠ 0) (hd : (f*g).totalDegree = t.degree)
    (S : σ → Finset R) (hs : ∀ i, t i < (S i).card) :
    ∃ x : σ → R, (∀ i, x i ∈ S i) ∧ MvPolynomial.eval x f ≠ 0 ∧ MvPolynomial.eval x g ≠ 0 := by
  obtain ⟨x,hx,hfg⟩ := MvPolynomial.combinatorial_nullstellensatz_exists_eval_nonzero
    (f*g) t h hd S hs
  rw [map_mul] at hfg
  exact ⟨x, hx, left_ne_zero_of_mul hfg, right_ne_zero_of_mul hfg⟩

theorem sumsetBound {p : ℕ} (hp : p.Prime) {s t : Finset (ZMod p)}
    (hs : s.Nonempty) (ht : t.Nonempty) (h : p ≤ s.card + t.card - 1) :
    p ≤ (s + t).card := by
  simpa only [min_eq_left h] using ZMod.cauchy_davenport hp hs ht

theorem distribution {R n : Type*} [Field R] [LinearOrder R] [IsStrictOrderedRing R]
    [Fintype n] [DecidableEq n] {M : Matrix n n R} (h : M ∈ doublyStochastic R n) :
    ∃ w : Equiv.Perm n → R, (∀ σ, 0 ≤ w σ) ∧ ∑ σ, w σ = 1 ∧
      ∑ σ, w σ • σ.permMatrix R = M :=
  exists_eq_sum_perm_of_mem_doublyStochastic h

theorem valuationOdd {p x y n : ℕ} [Fact p.Prime] (hp : Odd p) (h : y < x)
    (hdiv : p ∣ x-y) (hx : ¬ p ∣ x) (hn : n ≠ 0) :
    padicValNat p (x^n-y^n) = padicValNat p (x-y) + padicValNat p n :=
  padicValNat.pow_sub_pow hp h hdiv hx hn

theorem valuationTwo {x y n : ℕ} (h : y < x) (hdiv : 2 ∣ x-y) (hx : ¬ 2 ∣ x)
    (hn : n ≠ 0) (he : Even n) :
    padicValNat 2 (x^n-y^n) + 1 =
    padicValNat 2 (x+y) + padicValNat 2 (x-y) + padicValNat 2 n :=
  padicValNat.pow_two_sub_pow h hdiv hx hn he

theorem sampledOrbit {α : Type*} (f : α → α) (x : α) {n : ℕ} (h : n ≠ 0) :
    minimalPeriod f^[n] x = minimalPeriod f x / Nat.gcd (minimalPeriod f x) n :=
  Function.minimalPeriod_iterate_eq_div_gcd h

#print axioms commonSDR
#print axioms excludesPerfect
#print axioms coherent
#print axioms commonGrid
#print axioms sumsetBound
#print axioms distribution
#print axioms valuationOdd
#print axioms valuationTwo
#print axioms sampledOrbit
end ExternalExamples
