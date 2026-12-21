"""skeinctl, the SkeinLab controller's shared core (card 0021; moved here from skeinlab/controller by card 0023):
the parts every design version of the controller shares. It holds no decision policy and no structure fitting;
both are still in design.

Words used in this package, in mathematical terms:

- instance: I = (S, v, A, atoms). S is a finite set of solutions, v: S -> Q a value to be minimised, A a finite
  set of atoms, and atoms(s) a subset of A for every solution s. OPT = min v over S. A solution is optimal when
  v(s) = OPT.
- problem kind: a set of instances together with the five operations of core.ProblemKind (the "interface": a
  list of functions, each with the property the core relies on).
- claim: a statement about one instance, of one of the forms of core.FORMS. Its two families:
    numeric   upper(u): some solution has value u.   lower(b): every solution has value >= b.
              through(B, l): every solution s with B a subset of atoms(s) has value >= l. This is the statement
              Excl(B, t) of the design texts ("no solution of value <= t contains B") for every t < l at once.
    label     excluded(B): no optimal solution contains B (Excl(B, OPT), the label E when B is one atom).
              required(a): every optimal solution contains a (label R). witnessed(a): some optimal solution
              contains a. opt(u): OPT = u.
- threshold: the largest set of values on which a claim speaks. A numeric claim speaks of every solution; a label
  claim only of the optimal ones. "Threshold OPT" in the design texts is the label family here.
- context of a claim: the claims its derivation used. A checked claim's context may hold only claims of the
  forms excluded and required (core.CONTEXT_FORMS). A solution s respects excluded(B) when B is not a subset of
  atoms(s), and respects required(a) when a is in atoms(s). A numeric claim whose context holds such claims (a
  bound computed with certified atoms fixed out, say) speaks only of the solutions that respect all of them; every
  optimal solution does, so the claim still yields labels, and its number must not be used as a number. Its
  level (FactBase.levels) is then "label". This is rule T of the triage (REVIEW.md section 1.2), the repair of the
  combination rules C2, C6 and C7. witnessed(a) and opt(u) are refused as context: "the solutions containing a"
  need not include every optimal solution, so a bound on them may exclude an atom some optimal solution holds
  (SkeinRev, card 0032, N2). A derived claim's context is the list of its premises, of any form.
- certificate: a finite object c such that the kind's checker accepts (claim, c) only if the claim is true.
- test: a named procedure with a stated precondition which, run on (instance, target, fact base) inside a budget,
  returns an outcome and, with outcome yes, claims with certificates.
- outcome: yes (claims were produced and the checker accepted each), no (the test's defining condition is false
  for this instance and target, whatever the state: an exact failure), or unknown (a budget was reached, a
  precondition failed, or the checker refused). Unknown is never read as no.
- observation: the record of one executed test: test, target, outcome, the claims gained (with those the core
  derived from them), evidence (numbers and witnesses that carry no authority), and the charge.
- state space: a state is a history, a finite sequence of observations of one instance. The fact base (the set of
  checked claims), the incumbent (the least value u of an upper claim), the bound (the greatest b of a lower
  claim) and the reading of each atom (excluded, witnessed or unknown) are functions of the history.
- controller: a function from (the instance's public description, the history) to the next action, a pair
  (test, target), or to None (stop).
- charge: a map from named units (elementary operations a test counts as it works: inequalities evaluated, tours
  scored, simplex pivots, ...) to non-negative integers. It is a function of (instance, action, history) and
  never of the clock. Wall time is recorded beside it and enters nothing. No exchange rate between units is
  fixed here: that is a policy choice.
- budget: a cap per unit for one action and for one run, and a cap on the number of actions.

Modules: core (problem-independent: claims, rule T, the combination rules, fact base, meter, the interface),
tsp_check (the trusted checker for the TSP kind: imports no proposer), tsp_tests (the TSP tests: proposers),
tsp_kind (the TSP problem kind), controllers (two trivial controllers), harness (runs, budgets, the log, the
held-out protocol).

Layout (card 0023, SkeinRev card 0032 finding N5, option b). This is a top-level package beside skeinlab/, not
inside it: it is no part of the pipeline, and its place says so. skeinlab's code version (util.code_version) and
its gate cover only the flat modules skeinlab/<m>.py, which its snapshot loader runs, and
stagekit.loaded_origins_refusal refuses a pipeline run in any process holding a module named skeinlab.<anything
else>. A process may therefore import skeinctl by its own name and still run pipeline stages (the test suite does
both; tests/test_ctl_core.py checks it). Modules here import their siblings relatively and skeinlab's flat modules
absolutely (from skeinlab.lp import solve), which go through skeinlab's snapshot loader.
"""
