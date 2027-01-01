import Lean

/- Scan applications in a trusted theorem body, not in its declaration type.
   Only explicit requested caller/tool pairs are inspected. The traversal
   does not follow declarations, reduce the proof or open auxiliary proofs. -/
open Lean Meta

namespace PremiseScan

def signature (c : ConstantInfo) (n : Nat) : MetaM (Array Json) := do
  forallBoundedTelescope c.type (some n) fun xs _ => do
    xs.mapM fun x => do
      let d ← x.fvarId!.getDecl
      return Json.mkObj [("name", toJson d.userName.toString),
        ("type", toJson (← ppExpr d.type).pretty),
        ("proof", toJson (← isProp d.type))]

def describe (ctx : Array Name) (a : Expr) : Json := Id.run do
  let mut used := #[]
  for i in [:ctx.size] do
    if a.hasLooseBVar (ctx.size - i - 1) then
      used := used.push (i, ctx[i]!.toString)
  let arg := a.consumeMData
  let direct := if arg.isBVar then some (ctx.size - 1 - arg.bvarIdx!) else none
  return Json.mkObj [("uses", toJson used), ("direct", toJson direct),
    ("head", toJson (arg.getAppFn.constName?.map Name.toString)),
    ("refs", toJson ((a.getUsedConstants.map Name.toString).qsort (· < ·))),
    ("term", toJson (toString (hash a)))]

partial def visit (target : Name) (e : Expr) (ctx : Array Name) (acc : Array (Array Json)) :
    Array (Array Json) := Id.run do
  match e with
  | .lam n _ b _ => return visit target b (ctx.push n) acc
  | .letE n _ v b _ => return visit target b (ctx.push n) (visit target v ctx acc)
  | .mdata _ b | .proj _ _ b => return visit target b ctx acc
  | .app .. =>
    let head := e.getAppFn.consumeMData
    let args := e.getAppArgs
    let mut out := acc
    if head.isConstOf target then
      out := out.push (args.map (describe ctx))
    else
      out := visit target head ctx out
    for a in args do out := visit target a ctx out
    return out
  | _ => return acc

def audit (caller tool : Name) : MetaM Json := do
  let .thmInfo t ← getConstInfo caller | throwError "caller is not a theorem"
  let .thmInfo u ← getConstInfo tool | throwError "tool is not a theorem"
  let src := ConstantInfo.thmInfo u
  let calls := visit tool t.value #[] #[]
  if calls.isEmpty then throwError "no application of {tool} found in {caller}"
  let declared ← forallTelescope src.type fun xs _ => pure xs.size
  let outer ← forallTelescope t.type fun xs _ => pure xs.size
  let width := calls.foldl (fun n args => max n args.size) declared
  let params ← signature src width
  if params.size != width then
    throwError "dependent result requires manual review"
  return Json.mkObj [("caller", toJson caller.toString), ("tool", toJson tool.toString),
    ("callerBody", toJson (toString (hash t.value))),
    ("toolBody", toJson (toString (hash u.value))),
    ("declared", toJson declared), ("params", toJson params),
    ("context", toJson (← signature (.thmInfo t) outer)), ("applications", toJson calls)]

end PremiseScan

-- Replace the following teaching declarations and caller/tool pairs for a new scan.
namespace Walkthrough

theorem combine (p q : Prop) (left : p) (right : q) : p ∧ q := ⟨left, right⟩

theorem relay (p q : Prop) (hp : p) (hq : q) : p ∧ q := combine p q hp hq

theorem construct (p q : Prop) (hp : p) (hq : q) : (p ∧ q) ∧ True :=
  combine (p ∧ q) True (And.intro hp hq) True.intro

theorem twice (p q : Prop) (hp : p) (hq : q) : (p ∧ q) ∧ (q ∧ p) :=
  ⟨combine p q hp hq, combine q p hq hp⟩

theorem defer (p q : Prop) (hp : p) : ∀ _hq : q, p ∧ q := combine p q hp

def Tail (p q : Prop) := ∀ _hq : q, p ∧ q
theorem start (p q : Prop) (hp : p) : Tail p q := fun hq => ⟨hp, hq⟩
theorem finish (p q : Prop) (hp : p) (hq : q) : p ∧ q := start p q hp hq

end Walkthrough

run_meta do
  let pairs := [(``Walkthrough.relay, ``Walkthrough.combine),
    (``Walkthrough.construct, ``Walkthrough.combine),
    (``Walkthrough.twice, ``Walkthrough.combine),
    (``Walkthrough.defer, ``Walkthrough.combine),
    (``Walkthrough.finish, ``Walkthrough.start)]
  let rows ← pairs.mapM fun (caller, tool) => PremiseScan.audit caller tool
  IO.println (toJson rows).compress

def main : IO Unit := pure ()
