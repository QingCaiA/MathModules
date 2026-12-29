import Mathlib.Data.Nat.Prime.Basic
import Mathlib.Data.Nat.Prime.Defs
import Mathlib.Data.Nat.GCD.Basic
import Mathlib.GroupTheory.Perm.Basic
import Mathlib.GroupTheory.Perm.Support
import Mathlib.GroupTheory.OrderOfElement
import Mathlib.Algebra.Field.Periodic
import Mathlib.Data.Nat.Periodic
import Mathlib.Algebra.Ring.Periodic
import Mathlib.Dynamics.PeriodicPts.Lemmas
import Mathlib.NumberTheory.Divisors
import Mathlib.Data.Nat.Factorization.Induction
import Mathlib.Data.Nat.Factorization.Basic
import Mathlib.Data.Nat.ModEq
import Mathlib.Data.Nat.GCD.BigOperators
import Mathlib.Data.ZMod.Basic
import Mathlib.GroupTheory.Perm.Cycle.Type
import Mathlib.GroupTheory.Perm.Sign
import Mathlib.GroupTheory.SpecificGroups.Cyclic
import Mathlib.GroupTheory.Coset.Card
import Mathlib.LinearAlgebra.Matrix.Determinant.Basic
import Mathlib.Data.Matrix.Invertible
import Mathlib.Data.Fintype.Pigeonhole
import Mathlib.Algebra.GeomSum
import Mathlib.Data.Finset.Card
import Mathlib.Data.Fintype.Card
import Mathlib.Logic.Equiv.Fintype
import Mathlib.Data.Finset.Image
import Mathlib.Data.Finset.Union
import Mathlib.Data.Finset.Prod
import Mathlib.Data.Finset.Powerset
import Mathlib.Algebra.BigOperators.Group.Finset.Basic
import Lean

open Lean Elab Command Meta
set_option maxHeartbeats 0
set_option format.width 240
run_cmd do
  let env ← getEnv
  let mut rows := #[]
  for (n,c) in env.constants do
    if !c.isTheorem || n.isInternal || n.isImplementationDetail then continue
    let some idx := env.getModuleIdxFor? n | continue
    let m := env.header.moduleNames[idx.toNat]!
    if !env.header.imports.any (fun i => i.module == m) then continue
    let ty ← liftTermElabM do Meta.ppExpr c.type
    let some range ← findDeclarationRanges? n | continue
    rows := rows.push (toJson (m.toString,n.toString,range.selectionRange.pos.line,ty.pretty))
  IO.FS.writeFile "lean.json" (Json.arr rows).compress
