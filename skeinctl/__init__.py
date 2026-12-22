"""skeinctl, the SkeinLab controller's shared core (card 0021; moved here from skeinlab/controller by card 0023;
claims and rule T replaced by the record core of the unified-core SPEC, section 8.1, by card 0003 of Claude
SkeinB2): the parts every design version of the controller shares. It holds no decision policy and no structure
fitting; both are still in design.

Words used in this package, in mathematical terms (core's docstring gives the record core's in full, SPEC sections
3 and 9):

- instance: I = (S, v, A, atoms). S is a finite set of solutions, v: S -> Z a value to be minimised, A a finite
  set of atoms, and atoms(s) a subset of A for every solution s. OPT = min v over S. A solution is optimal when
  v(s) = OPT.
- value: null, an integer, a string of printable ASCII, a list of values, or an object with string keys (SPEC 3.1).
  canon(v) is its canonical JSON text; equal values have equal texts.
- context: a pair Gamma = (in, out) of disjoint sorted lists of atoms; a solution s satisfies Gamma when every atom
  of in is in atoms(s) and none of out is. The root is ([], []).
- predicate: {"hi": h} (v(s) <= h), {"opt": 0} (v(s) = OPT) or both.
- statement: Cnt[Gamma ; p] op N, op <= or >=, N >= 0 an integer: the number of solutions that satisfy Gamma and p is
  at most, or at least, N. It is a value with fields kind, scope (the instance's id), ctx, pred, op, N.
- record: a statement with the rule that proves it, the rule's params, the ids of its inputs (records stored
  before it), a certificate, and its id "uc1:" + SHA-256 of the canonical text of the rest. A store admits a record
  only when its rule proves it from its inputs (SPEC 3.3: WEAKEN, OPTSUB, SUM over CHAIN, and test:NAME, a test of
  the record kind that reads the instance and the certificate); otherwise it returns a refusal with a short label.
- readings (SPEC 9.5): excluded(a), Cnt[[a],[] ; opt = 0] <= 0; witnessed(a), Cnt[[a],[] ; opt = 0] >= 1; upper u,
  Cnt[root ; hi = u] >= 1; lower b, Cnt[root ; hi = b - 1] <= 0. closed: upper = lower. A store holding a
  contradiction raises core.Inconsistent when read.
- record kind: what the core trusts about a problem kind: how to decode an instance value, its scope, its atoms and
  its tests (tsp_check.KIND for the TSP).
- certificate: a value c such that a test accepts (statement, c) only if the statement is true.
- test of a run (a proposer): a named procedure with a stated precondition which, run on (instance, target, view)
  inside a budget, returns an outcome and, with outcome yes, records with certificates.
- outcome: yes (records were produced and the store admitted each), no (the test's defining condition is false
  for this instance and target, whatever the state: an exact failure), or unknown (a budget was reached, a
  precondition failed, or the store refused). Unknown is never read as no.
- observation: the record of one executed test: test, target, outcome, the records gained (with those derived
  from them), evidence (numbers and witnesses that carry no authority), and the charge.
- state space: a state is a history, a finite sequence of observations of one instance. The fact base (the store
  of admitted records) and the readings are functions of the history.
- controller: a function from (the instance's public description, the history) to the next action, a pair
  (test, target), or to None (stop).
- charge: a map from named units (elementary operations a test counts as it works: inequalities evaluated, tours
  scored, simplex pivots, ...) to non-negative integers. It is a function of (instance, action, history) and
  never of the clock. Wall time is recorded beside it and enters nothing. No exchange rate between units is
  fixed here: that is a policy choice.
- budget: a cap per unit for one action and for one run, and a cap on the number of actions.

Modules: core (problem-independent and standard library only: values, records, the rules, the store, the check
cache, the readings, the meter, replay of a record log), tsp_check (the TSP record kind: imports no proposer),
readonly (read-only records), facts (the run layer: problem interface, fact base and its derivations, the
proposers' view), tsp_tests (the TSP tests: proposers), tsp_kind (the TSP problem kind), controllers (two trivial
controllers), harness (runs, budgets, the log, the held-out protocol), replay (a script: replays a record log in a
fresh process from the bytes it hashes, SPEC 9.3).

Layout (card 0023, SkeinRev card 0032 finding N5, option b). This is a top-level package beside skeinlab/, not
inside it: it is no part of the pipeline, and its place says so. skeinlab's code version (util.code_version) and
its gate cover only the flat modules skeinlab/<m>.py, which its snapshot loader runs, and
stagekit.loaded_origins_refusal refuses a pipeline run in any process holding a module named skeinlab.<anything
else>. A process may therefore import skeinctl by its own name and still run pipeline stages (the test suite does
both; tests/test_ctl_core.py checks it). Modules here import their siblings relatively and skeinlab's flat modules
absolutely (from skeinlab.lp import solve), which go through skeinlab's snapshot loader.
"""
