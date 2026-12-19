"""Track B, milestone B1: exact answers and proved limits (PLAN.md section 4; B1-DESIGN.md). skeinlab.stage_b1, in
the stage's own interpreter (card S1-R4), calls run_b1(ctx, helpers).

For every census instance: checked tours (upper bounds), certified lower bounds, the exact optimum (OPT) with at
least two pieces of evidence at T1 and wherever the subtour LP closes the gap (else one, the dynamic program,
until B3's proof trees), every optimal tour, and the exact edge labels; beside them the gap records. Every bound
claim assumes the lemma that makes its checker sound (handoffs/B1-LEMMAS.md). Lemmas L1-L6 are bound to their
independent review (REVIEW-B1, card B1-R1): a lemma statement reads yes only while the lemma file and the
checkers' exact source match what that review read, and otherwise unknown, as does every claim that assumes it.

Words used here, in mathematical terms (see also skeinlab/tspinst.py, tspexact.py, tspcheck.py):
- tier: T1 (n = 4..10: brute force, dynamic program, labels), T2 (n = 11..14 and the H1 controls: dynamic
  program, labels to labels_max), T3 (n = 20..60: no OPT; the gap is the score), H (held-out: dynamic program
  and LP where the frozen questions need them).
- method: the name of a proposer and its checker. Tours: "dp" (the table's tour), "ls" (2-opt or move-city
  from nearest-neighbour starts), "nn" (best nearest-neighbour tour). Bounds: "two-neighbour" (L5),
  "degree-lp" and "subtour-lp" (L2), "assignment" and "asym-subtour-lp" (L2a), "one-tree" (L3b),
  "dp-potential" (L1).
- gap: U - ceil(L) for a checked tour of cost U and a certified bound L; tour gap U - OPT; bound gap
  OPT - ceil(L).
"""
import os
import sys
from fractions import Fraction
from itertools import permutations

from . import tspbounds as TB
from . import tspcheck as TC
from . import tspexact as TX
from . import tspinst as TI
from .claims import statement_id
from .holdout import HeldOut
from .stagekit import probe_call
from .util import exists, read_bytes, sha256_hex, sha256_of_obj

MS = "B1"
SALT = "B1 discovery"
HELDOUT_SALT = "B1 held-out"
PROBE_SALT = "B1 probe"
LEMMA_FILE = "handoffs/B1-LEMMAS.md"
CAP = 10000
STORED_TOURS = 200
D_ONE_TREE = 64
FAMILY_IDS = ("F1", "F2", "F3", "F4", "F5", "F6", "F7", "F8")
SYM_FAMILIES = ("F1", "F2", "F3", "F4", "F5", "F6", "F7")
# Largest ratio of OPT to the subtour-LP value over metric instances with n cities (Cook, Hougardy and Petrich,
# arXiv:2603.12995, Table 4; n = 6 to 10 also Benoit and Boyd, Math. Oper. Res. 33(4), 2008). A consistency check
# only (B1-DESIGN.md risk R6): exceeding one would be a bug here or there, looked into before going on.
# Card B1-R1 (REVIEW-B1, section 5): all eleven values, n = 6 to 16, were read again from the paper's version 5
# (revised 2026-09-08), Table 4, "the maximum integrality gap for a given n", and are equal to the ones below;
# n = 13 to 16 are the paper's own new values, n = 6 to 10 confirm Benoit and Boyd.
PUBLISHED_MAX = {6: (10, 9), 7: (9, 8), 8: (8, 7), 9: (7, 6), 10: (20, 17), 11: (19, 16), 12: (6, 5), 13: (35, 29),
                 14: (17, 14), 15: (11, 9), 16: (27, 22)}
PUBLISHED_SOURCE = ("Cook, Hougardy and Petrich, arXiv:2603.12995v5, Table 4; Benoit and Boyd, Math. Oper. Res. "
                    "33(4), 2008")

CONFIGS = {
    "full": {"t1": tuple(range(4, 11)), "t1_count": 8, "f6_census": (4, 5, 6), "enum_labels_max": 10,
             "t2": tuple(range(11, 15)), "t2_count": 6, "labels_max": 12, "h1": (2, 3),
             "t3": (20, 30, 40, 60), "t3_count": 4, "t3_asym": (20, 30), "lp_max": 20, "assign_max": 30,
             "lp_budget": 20000, "one_tree_iters": {"T1": 300, "T2": 300, "T3": 400, "H": 300},
             "heldout": {"items": (("F1", 9, 2), ("F2", 9, 2), ("F3", 9, 2), ("F4", 9, 2), ("F5", 9, 2),
                                   ("F6", 9, 2), ("F7", 9, 2), ("F1", 16, 2), ("F2", 16, 2), ("F3", 16, 2),
                                   ("F4", 16, 2), ("F5", 16, 2), ("F6", 16, 2), ("F7", 16, 2),
                                   ("F1", 12, 10), ("F4", 12, 10), ("F5", 12, 10)),
                         "h1_m": 5}},
    "small": {"t1": (4, 5, 6, 7), "t1_count": 2, "f6_census": (4,), "enum_labels_max": 7,
              "t2": (11,), "t2_count": 1, "labels_max": 11, "h1": (2,),
              "t3": (20,), "t3_count": 1, "t3_asym": (20,), "lp_max": 12, "assign_max": 12,
              "lp_budget": 20000, "one_tree_iters": {"T1": 300, "T2": 300, "T3": 400, "H": 300},
              "heldout": {"items": (("F1", 9, 1), ("F5", 9, 1), ("F1", 12, 2)), "h1_m": 3}},
}

LEMMAS = (
    ("L1", "dynamic-program potential",
     "If g passes tspcheck.check_potential from start s, every path s -> ... -> v through every city costs at least "
     "g(V', v), and every tour costs at least min over v of g(V', v) + c(v, s)."),
    ("L2", "subtour certificate (symmetric)",
     "For any rationals pi_v, cuts S with 1 <= |S| <= n - 1 and rationals mu_S >= 0, every tour, and every point of "
     "the subtour polytope, costs at least 2 sum pi + 2 sum mu + sum over edges of min(0, r_e); a point that passes "
     "tspcheck.check_primal lies in the subtour polytope."),
    ("L2a", "subtour certificate (asymmetric)",
     "For any rationals alpha_v, beta_v, cuts S and mu_S >= 0, every tour, and every point of the asymmetric subtour "
     "polytope, costs at least sum alpha + sum beta + sum mu + sum over arcs of min(0, r_a)."),
    ("L3a", "ceiling", "With integer costs every tour cost is an integer, so OPT >= ceil(L) for any lower bound L."),
    ("L3b", "1-tree bound with integer potentials",
     "For integers p_v and D >= 1, every tour costs at least (least 1-tree of D c + p_u + p_v - 2 sum p) / D."),
    ("L3c", "reduced-cost fixing",
     "For an L2 or L2a bound L with reduced costs r, every tour that uses e costs at least L + max(0, r_e) and every "
     "tour that avoids e at least L + max(0, -r_e)."),
    ("L4", "changing one edge's cost",
     "The optimum of c + x 1_e is min(a_e + x, b_e); and if g passes tspcheck.check_potential on c + M 1_e for some "
     "M >= 0, every tour that avoids e costs at least the tour bound of g."),
    ("L5", "two-neighbour bound",
     "Every tour costs at least half the sum over cities of their two cheapest edges (symmetric), or the larger of "
     "the sums of least outgoing and least incoming arcs (asymmetric)."),
    ("L6", "optimal tours from a potential",
     "If g passes tspcheck.check_potential from start 0 and its tour bound equals the cost of a checked tour, a "
     "tour is optimal if and only if each of its steps is tight in g; tspexact.walk_back lists exactly those tours."),
)
LEMMA_ROOTS = {"L1": ("tspcheck.check_potential",), "L2": ("tspcheck.check_subtour_cert", "tspcheck.check_primal"),
               "L2a": ("tspcheck.check_asym_cert", "tspcheck.check_primal"), "L3a": ("tspcheck.ceil_q",),
               "L3b": ("tspcheck.check_one_tree",), "L3c": ("tspcheck.fixings",),
               "L4": ("tspcheck.check_potential", "tspcheck.check_tour"), "L5": ("tspcheck.two_neighbour",),
               "L6": ("tspexact.walk_back", "tspcheck.check_potential", "tspcheck.check_tour")}
# Card B1-R1: the independent review of lemmas L1-L6 and the checkers (card B1-build, O2) is REVIEW-B1, verdict
# CLEAR WITH NITS. The values below were filled in by script (B1-R1's r1_bind.py and r1_fill.py): the review
# file's SHA-256, and for each lemma the source and probe digests, computed while handoffs/B1-LEMMAS.md,
# skeinlab/tspcheck.py and skeinlab/tspexact.py had exactly the SHA-256 the review lists (the lemmas' source
# closure holds parts of those two modules only).
# Nit B1-N2 changed the lemma file after the review, by wording only: LEMMA_FILE_DELTAS lists each change as
# (reviewed text, new text). A lemma binds both the file as it is and the file with those deltas undone, which
# must have the SHA-256 the review read (LEMMA_FILE_REVIEWED_SHA256); binding both makes the delta list the
# whole difference.
REVIEW = ("REVIEW-B1 (verdict CLEAR WITH NITS, 0 blocking; the reviewer's own code agreed on all 825 OPTs, every "
          "optimal-tour count, 524 label sets, 4,345 bounds and 857 LP values; every structural mutation refused); "
          "REVIEW-B1-R1 (verdict CLEAR WITH NITS, 0 blocking) read the B1-R1 delta to the lemma file")
LEMMA_FILE_REVIEWED_SHA256 = "d1b3e9178fe8c5db2b8a90701f98ca398e1975080806840e9c08ff01c4770b3b"
LEMMA_FILE_DELTAS = (("accepts g exactly when both of these hold:", "accepts g only if both of these hold:"),)
LEMMA_UNDONE_KEY = LEMMA_FILE + " with the B1-R1 wording deltas undone"
# Card S1 (REVIEW-B1-R1, its one nit): only REVIEW-B1-R1 read the lemma-file delta, so the lemma claims cite it
# too; its SHA-256 was read from the file by script (S1's s1_nit.py).
REVIEW_FILES = {"REVIEW-B1": "783819ba6b3e38c0abc267febc9175411a8b31d102df22ba305bb93a899c8268",
                "REVIEW-B1-R1": "e0b64f106140b930010a85a3164bb8bef43c204548fcfd60b457e612f90c4467"}
# the lemma file with B1-R1's delta applied; then, per lemma, (source digest, probe digest)
LEMMA_FILE_BOUND_SHA256 = "8117e55530ac134c067aaead4e870bbc17fe5c70f6ba241df6d6a3bf1b2caac8"
_REVIEWED_DIGESTS = {
    "L1": ("311a977d85d42e87cae0dfb4c12f4d2b42b4277ebccea734de849490ec7fb47f",
           "c647d1706fc85b321cc7286ec669c36c1c8b14a7d9bd2b1a8a74697a847f22dc"),
    "L2": ("fd9a0acacee1708aa490fff60819f3cc7bbfc1d570a58fe9cb9250d99bd73cd3",
           "ba77c8125103f0023e169e6d61442b17a680e3f38dff9906970ffb16573d2827"),
    "L2a": ("3d02d2f0cd7c5918057e4fbbd2de525ba042515af875f36bffc51b835692804d",
            "abd3c64f603f7af3d77170714f135774ed5e6146514ca9d3c74373cd16314964"),
    "L3a": ("d4194037d28206bdd5b5dce28ef19ac69dcc9f50e2529d0ece9ee0b811d59b84",
            "864abeaac038329f49098a2c64125d99cab7f11cd9ecae1ddf1db0b6952e77c6"),
    "L3b": ("e21dd0ba87fba81083565b99b072b4f19129f66c26eb7c0879ee40583fd1c4d0",
            "eb8930b03e5130a24db2b25ce54a58d28ac6ba2d3cf895092050f30608d93810"),
    "L3c": ("247a6a83a4bd0026d7bb09dfdb809737e5bf3be36acb40d63f800621502ae58a",
            "b9689714b77df3bea99ed4ff08b634b7dd54cca0cf4682b034e64e668ca101b3"),
    "L4": ("698ff7ebe99ebe4b5bdbcecd55c9bfc3071f8fa2303219e089400ba4a5b028ff",
           "42ba8329c581692ea5bec1e248c913b5319f49e8efa7011ad67cd0c94f13799a"),
    "L5": ("f8cdfb9a4463ad2bd5db99a19e73e22792323093751dcb8a5c13d320f7636291",
           "3741e7bed0d229571c3033b68acd98d19af5e07e6b19e81a12988d0afb14637b"),
    "L6": ("ebc04d385df36d1bb14b9ca86fbacab9c1bd2104cc61d8313b4ca3cb9353e99c",
           "677c71f15ec41af74d781a24c6ee2e9d6afa00d3ed95101ed9dac9920cb38a4b")}
REVIEWED = {k: {LEMMA_FILE: LEMMA_FILE_BOUND_SHA256, LEMMA_UNDONE_KEY: LEMMA_FILE_REVIEWED_SHA256,
                "source:" + k: s, "probe:" + k: p} for k, (s, p) in _REVIEWED_DIGESTS.items()}
METHOD_LEMMA = {"two-neighbour": "L5", "degree-lp": "L2", "subtour-lp": "L2", "assignment": "L2a",
                "asym-subtour-lp": "L2a", "one-tree": "L3b", "dp-potential": "L1"}
METHOD_CHECKER = {"two-neighbour": "skeinlab.tspcheck.two_neighbour (recomputed)",
                  "degree-lp": "skeinlab.tspcheck.check_subtour_cert", "subtour-lp": "skeinlab.tspcheck.check_subtour_cert",
                  "assignment": "skeinlab.tspcheck.check_asym_cert", "asym-subtour-lp": "skeinlab.tspcheck.check_asym_cert",
                  "one-tree": "skeinlab.tspcheck.check_one_tree (Kruskal)", "dp-potential": "skeinlab.tspcheck.check_potential"}
BOUND_ORDER = ("dp-potential", "subtour-lp", "asym-subtour-lp", "one-tree", "assignment", "degree-lp", "two-neighbour")
TOUR_ORDER = ("dp", "ls", "nn")
# Card S1-R1: each lemma root by a static reference, read when called (so a test that replaces a checker sees the
# replacement); util.module_closure refuses getattr with a computed name, which this replaces
ROOT_REFS = {"tspcheck.check_potential": lambda: TC.check_potential,
             "tspcheck.check_subtour_cert": lambda: TC.check_subtour_cert,
             "tspcheck.check_primal": lambda: TC.check_primal,
             "tspcheck.check_asym_cert": lambda: TC.check_asym_cert,
             "tspcheck.ceil_q": lambda: TC.ceil_q,
             "tspcheck.check_one_tree": lambda: TC.check_one_tree,
             "tspcheck.fixings": lambda: TC.fixings,
             "tspcheck.check_tour": lambda: TC.check_tour,
             "tspcheck.two_neighbour": lambda: TC.two_neighbour,
             "tspexact.walk_back": lambda: TX.walk_back}


def _q(x):
    return str(Fraction(x))


def _fact(k):
    out = 1
    for i in range(2, k + 1):
        out *= i
    return out


def table_sha256(g):
    a = g if sys.byteorder == "little" else _swapped(g)
    return sha256_hex(a.tobytes())


def _swapped(g):
    h = type(g)(g.typecode, g)
    h.byteswap()
    return h


def _rref(x):
    return "refused: " + x.reason if TC.refused(x) else x


# ---------------------------------------------------------------------------------------------------------
# Lemmas, their bindings and the probe

def lemma_formal(name, title, text):
    scope = "lemma:b1:" + name
    return {"type": "b1-lemma", "applies_to": scope, "milestone": MS, "lemma": name, "title": title, "claim": text,
            "proof": LEMMA_FILE + ", " + name}, scope


def lemma_sids():
    return {name: statement_id(*lemma_formal(name, title, text)) for name, title, text in LEMMAS}


def lemma_roots(name):
    return [ROOT_REFS[ref]() for ref in LEMMA_ROOTS[name]]


def probe_instances():
    out = [("four-city-" + str(lam), TI.four_city(lam)) for lam in range(5)]
    out.append(("four-city-moved", TI.four_city(3, on="BC")))
    out.append(("h1-m0", TI.h1_instance(PROBE_SALT, 0)))
    for fam in ("F1", "F6", "F7", "F8"):
        for n in (5, 6):
            out.append((fam + "-" + str(n), TI.family_instance(fam, PROBE_SALT, n, 0)))
    return out


def brute_potential(c, start):
    """g(S, j) = least cost of a path start -> ... -> j through exactly the cities of S, by enumeration of the
    orderings of S (probe only, n <= 6)."""
    n = len(c)
    others = [v for v in range(n) if v != start]
    m = n - 1
    g = [TX.INF] * ((1 << m) * m)
    for k in range(1, m + 1):
        for perm in permutations(range(m), k):
            w = c[start][others[perm[0]]]
            for i in range(k - 1):
                w += c[others[perm[i]]][others[perm[i + 1]]]
            S = 0
            for x in perm:
                S |= 1 << x
            if w < g[S * m + perm[-1]]:
                g[S * m + perm[-1]] = w
    return g


def _brute_opt(inst):
    best = None
    for p in permutations(range(1, inst.n)):
        w = TX.tour_cost(inst.c, (0,) + p)
        best = w if best is None or w < best else best
    return best


def _probe_out(x):
    if TC.refused(x):
        return "refused: " + x.reason
    if isinstance(x, dict):
        return {k: _probe_out(v) for k, v in sorted(x.items()) if k != "r"}
    if isinstance(x, (list, tuple)):
        return [_probe_out(v) for v in x]
    if isinstance(x, Fraction):
        return str(x)
    return x


def _probe_l2(inst):
    n, c = inst.n, inst.c
    certs = [("half-min", {"pi": [_q(Fraction(min(c[v][u] for u in range(n) if u != v), 2)) for v in range(n)],
                           "cuts": [], "mu": []}),
             ("cuts", {"pi": ["0"] * n, "cuts": [[1], [1, 2]], "mu": ["1/2", "1"]}),
             ("negative-mu", {"pi": ["0"] * n, "cuts": [[1]], "mu": ["-1"]}),
             ("cut-all", {"pi": ["0"] * n, "cuts": [list(range(n))], "mu": ["1"]}),
             ("cut-empty", {"pi": ["0"] * n, "cuts": [[]], "mu": ["1"]}),
             ("short-pi", {"pi": ["0"] * (n - 1), "cuts": [], "mu": []})]
    return certs


def probe_values(name):
    """The checkers of lemma `name` on the probe: fixed small instances and certificates built here (exact
    potentials by enumeration, simple multipliers, and mutations). JSON-ready list of [case, output]."""
    out = []
    for key, inst in probe_instances():
        c, n = inst.c, inst.n
        if name in ("L1", "L4", "L6"):
            for s in (0, 1):
                g = brute_potential(c, s)
                if name == "L1":
                    out.append([key + "/s" + str(s), _probe_out(probe_call(TC.check_potential, c, s, g))])
                    m = n - 1
                    full = ((1 << m) - 1) * m
                    for label, idx in (("raised-final", full + m - 1), ("raised-middle", 3 * m + 1),
                                       ("raised-singleton", 1 * m + 0)):
                        h = list(g)
                        h[idx] += 1
                        out.append([key + "/s" + str(s) + "/" + label,
                                    _probe_out(probe_call(TC.check_potential, c, s, h))])
                    h = list(g)
                    h[full] -= 1
                    out.append([key + "/s" + str(s) + "/lowered-final",
                                _probe_out(probe_call(TC.check_potential, c, s, h))])
            if name == "L4":
                tours = [list(range(n)), [0] + list(range(n - 1, 0, -1)), [0] * n, list(range(1, n)) + [0],
                         list(range(n - 1))]
                out.append([key, [_probe_out(probe_call(TC.check_tour, inst, t)) for t in tours]])
            if name == "L6":
                g = brute_potential(c, 0)
                opt = _brute_opt(inst)
                tours, complete = probe_call(TX.walk_back, c, g, [v for v in range(n) if v != 0], 0, opt, CAP,
                                             inst.symmetric)
                out.append([key, [[list(t) for t in tours], complete]])
        elif name in ("L2", "L3c"):
            for label, cert in _probe_l2(inst):
                res = probe_call(TC.check_subtour_cert, inst, cert)
                if name == "L2":
                    out.append([key + "/" + label, _probe_out(res)])
                elif not TC.refused(res):
                    fx = probe_call(TC.fixings, inst, res["bound"], res["r"], _brute_opt(inst))
                    out.append([key + "/" + label, [[list(e), v[0], v[1], v[2]] for e, v in sorted(fx.items())]])
        elif name == "L2a":
            certs = [("zero", {"alpha": ["0"] * n, "beta": ["0"] * n, "cuts": [], "mu": []}),
                     ("row-min", {"alpha": [str(min(c[v][u] for u in range(n) if u != v)) for v in range(n)],
                                  "beta": ["0"] * n, "cuts": [[1, 2]], "mu": ["1"]}),
                     ("negative-mu", {"alpha": ["0"] * n, "beta": ["0"] * n, "cuts": [[1]], "mu": ["-1/2"]}),
                     ("cut-all", {"alpha": ["0"] * n, "beta": ["0"] * n, "cuts": [list(range(n))], "mu": ["1"]})]
            for label, cert in certs:
                out.append([key + "/" + label, _probe_out(probe_call(TC.check_asym_cert, inst, cert))])
        elif name == "L3b":
            for label, cert in (("zero", {"p": [0] * n, "D": 1}), ("mod3", {"p": [v % 3 for v in range(n)], "D": 2}),
                                ("d64", {"p": [5 * v - 7 for v in range(n)], "D": 64}),
                                ("bad-d", {"p": [0] * n, "D": 0}), ("short", {"p": [0] * (n - 1), "D": 1})):
                out.append([key + "/" + label, _probe_out(probe_call(TC.check_one_tree, inst, cert))])
        elif name == "L5":
            out.append([key, _probe_out(probe_call(TC.two_neighbour, inst))])
    if name == "L3a":
        out.append(["ceil", [probe_call(TC.ceil_q, Fraction(x)) for x in ("7/2", "-7/2", "3", "0", "-1/3", "1/3")]])
    return out


def probe_digest(name):
    return sha256_of_obj(probe_values(name))


def lemma_file_bindings(H):
    """(SHA-256 of the lemma file, SHA-256 of the file with LEMMA_FILE_DELTAS undone). Undoing needs each new text
    exactly once; otherwise the second value is H.MISSING_FILE_SHA256, which matches no review."""
    path = os.path.join(H.ROOT, *LEMMA_FILE.split("/"))
    if not exists(path):                # card S1-R4: absence is recorded as an input too
        return H.MISSING_FILE_SHA256, H.MISSING_FILE_SHA256
    data = read_bytes(path)             # card S1-R3: recorded as an input of the stage
    undone = data
    for old, new in LEMMA_FILE_DELTAS:
        if undone.count(new.encode("utf-8")) != 1:
            return sha256_hex(data), H.MISSING_FILE_SHA256
        undone = undone.replace(new.encode("utf-8"), old.encode("utf-8"))
    return sha256_hex(data), sha256_hex(undone)


def write_lemmas(ctx, H):
    """One statement per lemma. With a review that binds it (REVIEWED), a proof claim (A6-R3's binding: the
    proof file, the checkers' exact source and their values on the probe, plus card B1-R1's undone deltas);
    without one, a conjecture claim that gives unknown and names the stop. Returns ({name: statement id},
    bindings)."""
    sids, bindings = {}, {}
    psha, undone = lemma_file_bindings(H)
    for name, title, text in LEMMAS:
        formal, scope = lemma_formal(name, title, text)
        src, parts = H.source_digest(lemma_roots(name))
        bound = H.gate_bound(ctx, {LEMMA_FILE: psha, LEMMA_UNDONE_KEY: undone, "source:" + name: src,   # card S1-R4
                                   "probe:" + name: probe_digest(name)})
        bindings[name] = {"bound": bound, "source_parts": parts}
        sentence = "Lemma " + name + " (" + title + "): " + text
        if name in REVIEWED:
            ev, same = H.proof_evidence(ctx, "hand proof in " + LEMMA_FILE + " (" + name + ")", REVIEW, bound,
                                        REVIEWED[name], REVIEW_FILES, {"source_parts": parts}, MS + ":" + name,
                                        files=[LEMMA_FILE])       # card S1-R5: the proof file, read as bound
            ctx.add(formal, sentence, scope, "proof", ev, gives="yes" if same else "unknown")
        else:
            ev = ctx.evidence({}, {}, "none yet", "no independent review", bound=bound, source_parts=parts,
                              stop="the hand proof in " + LEMMA_FILE + " awaits its independent review (card "
                              "B1-build, O2)")
            ctx.add(formal, sentence, scope, "conjecture", ev, gives="unknown")
        sids[name] = statement_id(formal, scope)
    return sids, bindings


# ---------------------------------------------------------------------------------------------------------
# Census

def build_census(cfg):
    """The discovery census: list of entries {key, family, tier, n, inst}, deduplicated up to relabelling (the
    first of each class kept), and the F6 census counts {n: (graphs, Burnside count)}."""
    items = []
    for n in cfg["t1"]:
        for fam in FAMILY_IDS:
            if fam == "F6" and n in cfg["f6_census"]:
                continue
            for idx in range(cfg["t1_count"]):
                items.append(("T1", fam, n, fam + "/n" + str(n) + "/" + str(idx), TI.family_instance(fam, SALT, n, idx)))
    f6 = {}
    for n in cfg["f6_census"]:
        graphs, count = TI.f6_census(n)
        f6[n] = (len(graphs), count)
        for g, inst in graphs:
            items.append(("T1", "F6", n, "F6/n" + str(n) + "/graph" + "".join("-" + str(u) + str(v) for u, v in g.edges),
                          inst))
    for lam in range(5):
        items.append(("T1", "C1", 4, "C1/lambda" + str(lam), TI.four_city(lam)))
    items.append(("T1", "C1", 4, "C1/moved-lambda3", TI.four_city(3, on="BC")))
    for n in cfg["t2"]:
        for fam in FAMILY_IDS:
            for idx in range(cfg["t2_count"]):
                items.append(("T2", fam, n, fam + "/n" + str(n) + "/" + str(idx), TI.family_instance(fam, SALT, n, idx)))
    for m in cfg["h1"]:
        items.append(("T2", "H1", 6 + 3 * m, "H1/m" + str(m), TI.h1_instance(SALT, m)))
    for n in cfg["t3"]:
        for fam in FAMILY_IDS:
            if fam == "F8" and n not in cfg["t3_asym"]:
                continue
            for idx in range(cfg["t3_count"]):
                items.append(("T3", fam, n, fam + "/n" + str(n) + "/" + str(idx), TI.family_instance(fam, SALT, n, idx)))
    meta = {key: (tier, fam, n) for tier, fam, n, key, _ in items}
    kept, dropped = TI.dedupe([(key, inst) for _, _, _, key, inst in items])
    entries = []
    for key, inst in kept:
        tier, fam, n = meta[key]
        entries.append({"key": key, "family": fam, "tier": tier, "n": n, "inst": inst, "id": TI.instance_id(inst)})
    return entries, dropped, f6


def census_body(entries):
    return [[e["key"], e["family"], e["tier"], e["id"]] for e in entries]


# ---------------------------------------------------------------------------------------------------------
# Solving one instance (proposers, then checkers)

def _checked(checker, *args):
    """Card D8-2 (outside review, M15): checker(*args), a function of skeinlab.tspcheck, or a refusal naming it when it
    raises: a certificate malformed in a way the checker does not foresee (None for a 1-tree, say) is refused, never a
    traceback. It stands here and not in tspcheck.py because the lemmas bind that source; the next card that has
    tspcheck.py reviewed for another reason moves these checks into it. The mutation controls call the checkers directly,
    so that a checker that raises on one of them stops the run instead of counting as a refusal."""
    try:
        return checker(*args)
    except Exception as exc:
        return TC.Refused("tspcheck." + checker.__name__ + " raised " + type(exc).__name__ + ": the certificate is malformed")


def solve_instance(inst, tier, cfg, brute=False, enum_labels=False, labels=False, lp=None, exact=None):
    """Every method of the tier on one instance. Nothing here writes claims. Returns a dict R."""
    c, n, sym = inst.c, inst.n, inst.symmetric
    R = {"tours": {}, "bounds": {}, "certs": {}, "refusals": {}, "proposed": {}, "work": {}, "stops": {},
         "failures": []}
    ls = TB.local_search_tours(inst)
    for name in ("nn", "ls"):
        t, _ = ls[name]
        cost = _checked(TC.check_tour, inst, list(t))
        if TC.refused(cost):
            R["failures"].append("tour " + name + " refused: " + cost.reason)
        else:
            R["tours"][name] = (list(t), cost)
    R["work"]["ls"] = ls["work"]
    R["trajectory_U"] = ls["trajectory"]
    exact = tier in ("T1", "T2", "H") if exact is None else exact
    g = others = None
    if exact:
        opt, g, others, w = TX.held_karp(c)
        R["work"]["dp"] = w
        R["dp_table_sha256"] = table_sha256(g)
        R["proposed"]["dp-potential"] = opt
        chk = _checked(TC.check_potential, c, 0, g)
        if TC.refused(chk):
            R["refusals"]["dp-potential"] = chk.reason
            R["failures"].append("own dynamic-program certificate refused: " + chk.reason)
        else:
            R["bounds"]["dp-potential"] = Fraction(chk["tour_bound"])
            R["work"]["dp_check"] = {"inequalities": chk["inequalities"]}
            m = n - 1
            full = ((1 << m) - 1) * m
            end = min(range(m), key=lambda a: (g[full + a] + c[others[a]][0], a))
            path = TX.path_from_table(c, g, others, 0, end)
            if path is not None:
                t = TX.canonical_tour(path, sym)
                cost = _checked(TC.check_tour, inst, list(t))
                if not TC.refused(cost):
                    R["tours"]["dp"] = (list(t), cost)
            tours, complete = TX.walk_back(c, g, others, 0, chk["tour_bound"], CAP, sym)
            bad = [t for t in tours if _checked(TC.check_tour, inst, list(t)) != chk["tour_bound"]]
            if bad:
                R["failures"].append("a tour listed by L6 does not cost the tour bound")
            R["optimal_set"] = {"tours": tours, "complete": complete}
    if brute:
        ob, arg, count = TX.brute_force(inst)
        R["brute"] = {"opt": ob, "tours": arg, "count": count, "expected": _fact(n - 1) // (2 if sym else 1)}
        if count != R["brute"]["expected"]:
            R["failures"].append("brute force visited " + str(count) + " tours")
        if enum_labels:
            lab, _ = TX.labels_by_enumeration(inst, ob, arg[0])
            R["labels_enum"] = lab
    if labels and "dp-potential" in R["bounds"] and R.get("optimal_set"):
        R["labels_dp"] = labels_by_tables(inst, R["optimal_set"]["tours"][0], int(R["bounds"]["dp-potential"]), R)
    # lower bounds
    R["bounds"]["two-neighbour"] = TC.two_neighbour(inst)
    lp_max = cfg["lp_max"] if lp is None else lp
    if sym:
        if n <= lp_max:
            for method, on in (("degree-lp", False), ("subtour-lp", True)):
                res = TB.subtour_lp(inst, cuts_on=on, budget=cfg["lp_budget"])
                _take_lp(inst, R, method, res, TC.check_subtour_cert)
        best, cert, traj, w = TB.one_tree_bound(inst, D=D_ONE_TREE, iters=cfg["one_tree_iters"][tier])
        R["work"]["one-tree"] = w
        R["trajectory_L"] = traj
        R["proposed"]["one-tree"] = best
        R["certs"]["one-tree"] = cert
        b = _checked(TC.check_one_tree, inst, cert)
        if TC.refused(b):
            R["refusals"]["one-tree"] = b.reason
            R["failures"].append("own 1-tree certificate refused: " + b.reason)
        else:
            R["bounds"]["one-tree"] = b
            if b != best:
                R["failures"].append("1-tree checker value differs from the proposer's")
    else:
        if n <= max(lp_max, cfg["assign_max"]):
            res = TB.asym_lp(inst, cuts_on=False, budget=cfg["lp_budget"])
            _take_lp(inst, R, "assignment", res, TC.check_asym_cert)
        if n <= lp_max:
            res = TB.asym_lp(inst, cuts_on=True, budget=cfg["lp_budget"])
            _take_lp(inst, R, "asym-subtour-lp", res, TC.check_asym_cert)
    # fixings (L3c) from the subtour LP certificate and the best checked tour
    lpm = "subtour-lp" if sym else "asym-subtour-lp"
    if lpm in R["bounds"] and R["tours"]:
        U = min(cost for _, cost in R["tours"].values())
        res = (TC.check_subtour_cert if sym else TC.check_asym_cert)(inst, R["certs"][lpm])
        fx = TC.fixings(inst, res["bound"], res["r"], U)
        R["fixings"] = {"method": lpm, "U": U,
                        "required": sorted(list(e) for e, v in fx.items() if v[2] == "required"),
                        "excluded": sorted(list(e) for e, v in fx.items() if v[2] == "excluded")}
    return R


def _take_lp(inst, R, method, res, checker):
    R["work"][method] = res["work"]
    R["certs"][method] = res["cert"]
    if res["status"] != "optimal":
        R["stops"][method] = "LP stopped (" + res["status"] + ") after " + str(res["work"]["pivots"]) + " pivots"
    else:
        R["proposed"][method] = res["value"]
    chk = _checked(checker, inst, res["cert"])
    if TC.refused(chk):
        R["refusals"][method] = chk.reason
        R["failures"].append("own " + method + " certificate refused: " + chk.reason)
        return
    R["bounds"][method] = chk["bound"]
    if res["status"] == "optimal" and method in ("subtour-lp", "asym-subtour-lp"):
        pv = _checked(TC.check_primal, inst, res["x"])
        if TC.refused(pv):
            R["stops"][method] = "primal point refused: " + pv.reason
        elif pv != chk["bound"]:
            R["stops"][method] = "primal value " + _q(pv) + " differs from the dual bound " + _q(chk["bound"])
        else:
            R["lp_value"] = {"method": method, "value": pv, "x": res["x"]}
    if res["status"] == "optimal" and chk["bound"] != res["value"]:
        R["failures"].append(method + ": checked bound " + _q(chk["bound"]) + " differs from the LP value "
                             + _q(res["value"]))


def labels_by_tables(inst, opt_tour, opt, R):
    """Exact labels from the tables of tspexact.label_tables, each value checked on both sides: the lower side
    by check_potential (L1 path form for a_e; L4 for b_e), the upper side by a tour recovered from the same table
    and checked by check_tour (it must use, or avoid, e). Returns {e: (a_e, b_e)} or None (failure recorded).

    Card D8-2 (outside review, M2): what L4 needs of the proposer is checked, not taken over. The matrix of b_e's table
    must be c + M 1_e, built here with M = 1 + (sum of row maxima) - (sum of row minima off the diagonal), so that every
    tour using e costs more than every tour avoiding it; a table of another matrix (one other arc drifted, say) once
    gave wrong labels that every later check passed. And the cities a table's columns stand for must be the checker's
    own list, since a_e reads the bound of one column."""
    c, n, sym = inst.c, inst.n, inst.symmetric
    M = 1 + sum(max(row) for row in c) - sum(min(c[v][u] for u in range(n) if u != v) for v in range(n))
    a_tables, b_tables = TX.label_tables(inst, tuple(opt_tour))
    star = set(TX.tour_edges(tuple(opt_tour), sym))
    checks = 0
    path_bounds = {}
    for s, (g, others) in a_tables.items():
        chk = _checked(TC.check_potential, c, s, g)
        checks += 1
        if TC.refused(chk):
            R["failures"].append("label table from start " + str(s) + " refused: " + chk.reason)
            return None
        if list(others) != chk["others"]:
            R["failures"].append("label table from start " + str(s) + " names other cities than its checker")
            return None
        path_bounds[s] = (chk, g, others)
    out = {}
    for e in TI.edges_of(n, sym):
        u, v = e
        s, end = (u, v) if sym else (v, u)
        chk, g, others = path_bounds[s]
        j = others.index(end)
        a_low = chk["path_bound"][j] + c[end][s]
        path = TX.path_from_table(c, g, others, s, j)
        tour = TX.canonical_tour(path, sym) if path is not None else None
        cost = _checked(TC.check_tour, inst, list(tour)) if tour is not None else TC.Refused("no path")
        if TC.refused(cost) or cost != a_low or e not in set(TX.tour_edges(tour, sym)):
            R["failures"].append("label a for " + str(e) + " not confirmed by a tour")
            return None
        if e in star:
            proposed, gb, ob = b_tables[e]
            cm = [list(row) for row in c]
            cm[u][v] += M
            if sym:
                cm[v][u] += M
            if [list(row) for row in proposed] != cm:
                R["failures"].append("label table for b of " + str(e) + " is of another matrix than c + M 1_e")
                return None
            chk_b = _checked(TC.check_potential, cm, 0, gb)
            checks += 1
            if TC.refused(chk_b):
                R["failures"].append("label table for b of " + str(e) + " refused: " + chk_b.reason)
                return None
            if list(ob) != chk_b["others"]:
                R["failures"].append("label table for b of " + str(e) + " names other cities than its checker")
                return None
            b_low = chk_b["tour_bound"]
            m = n - 1
            full = ((1 << m) - 1) * m
            endb = min(range(m), key=lambda a: (gb[full + a] + cm[ob[a]][0], a))
            pb = TX.path_from_table(cm, gb, ob, 0, endb)
            tb = TX.canonical_tour(pb, sym) if pb is not None else None
            cb = _checked(TC.check_tour, inst, list(tb)) if tb is not None else TC.Refused("no path")
            if TC.refused(cb) or cb != b_low or e in set(TX.tour_edges(tb, sym)):
                R["failures"].append("label b for " + str(e) + " not confirmed by a tour")
                return None
            out[e] = (a_low, b_low)
        else:
            out[e] = (a_low, opt)
        if min(out[e]) != opt:
            R["failures"].append("label " + str(e) + ": min(a, b) differs from OPT")
            return None
    R["work"]["labels"] = {"label_tables": len(a_tables) + len(b_tables), "label_checks": checks}
    return out


def label_rows(labels):
    return [[u, v, a, b] for (u, v), (a, b) in sorted(labels.items())]


def label_counts(labels):
    req = sum(1 for a, b in labels.values() if a < b)
    opt = sum(1 for a, b in labels.values() if a == b)
    return {"required": req, "optional": opt, "excluded": len(labels) - req - opt}


def best_tour(R):
    return min(((cost, TOUR_ORDER.index(name), name, t) for name, (t, cost) in R["tours"].items()))


def best_bound(R):
    return max(((TC.ceil_q(L), -BOUND_ORDER.index(m), m, L) for m, L in R["bounds"].items()))


# ---------------------------------------------------------------------------------------------------------
# Claims for one census instance

def write_instance(ctx, entry, R, sids, cfg):
    inst, iid = entry["inst"], entry["id"]
    scope = iid
    short = iid[4:20]
    fam, tier = entry["family"], entry["tier"]
    add = ctx.add

    def F(typ, **kw):
        d = {"type": typ, "applies_to": scope, "milestone": MS}
        d.update(kw)
        return d

    def ev(checker, result, **extra):
        return ctx.evidence({"instance": iid}, {}, checker, result, **extra)

    out = {"failures": list(R["failures"])}
    metric = TI.is_metric(inst.c)
    if fam in TI.FAMILIES and TI.FAMILIES[fam][3] and not metric:
        out["failures"].append(entry["key"] + ": family " + fam + " should be metric")
    # The instance statement holds only inputs (review I4: statements carry no outcome). Whether tours are directed
    # is part of the instance (its id hashes it); whether the matrix is metric is an outcome, so it is its own claim.
    add(F("b1-instance", n=inst.n, directed=not inst.symmetric, family=fam, tier=tier, key=entry["key"],
          matrix_sha256=sha256_of_obj([list(r) for r in inst.c])),
        "Instance " + short + ": " + str(inst.n) + " cities, " + ("symmetric costs, undirected tours" if inst.symmetric
                                                                  else "asymmetric costs, directed tours") +
        "; family " + fam + ", tier " + tier + "; its matrix has the recorded SHA-256.", scope, "computed",
        ev("SHA-256 of the canonical JSON of the matrix", "computed"), gives="yes")
    add(F("b1-metric"), "The cost matrix of " + short + " is symmetric and satisfies the triangle inequality.", scope,
        "computed", ev("skeinlab.tspinst.is_metric (every triple, exact)", "metric" if metric else "not metric"),
        gives="yes" if metric else "no")
    U, _, tmethod, T = best_tour(R)
    c_tour = add(F("b1-tour", tour=list(T), cost=U),
                 "The tour " + _tour_text(T) + " visits every city of " + short + " once and costs " + str(U) + ".",
                 scope, "computed", ev("skeinlab.tspcheck.check_tour", "pass", method=tmethod), gives="yes")
    bids = {}
    for method in BOUND_ORDER:
        if method in R["bounds"]:
            L = R["bounds"][method]
            cert = R["certs"].get(method)
            extra = {"method_work": R["work"].get(method, {})}
            if method == "dp-potential":
                extra["table_sha256"] = R["dp_table_sha256"]
                extra["regenerate"] = "skeinlab.tspexact.held_karp(c) on this instance's matrix"
            if method in R["stops"]:
                extra["note"] = R["stops"][method]
            csha = sha256_of_obj(cert) if cert is not None else R.get("dp_table_sha256", "")
            if method == "two-neighbour":
                csha = ""
            bids[method] = add(
                F("b1-bound", method=method, lemma=METHOD_LEMMA[method], bound=_q(L), certificate_sha256=csha),
                "Every tour of " + short + " costs at least " + _q(L) + " (method " + method + ", lemma " +
                METHOD_LEMMA[method] + ").", scope, "computed", ev(METHOD_CHECKER[method], "pass", **extra),
                gives="yes",
                assumptions=[sids[METHOD_LEMMA[method]]])
        elif method in R["refusals"]:
            add(F("b1-bound", method=method, lemma=METHOD_LEMMA[method], bound=_q(R["proposed"].get(method, 0)),
                  certificate_sha256=sha256_of_obj(R["certs"].get(method))),
                "Every tour of " + short + " costs at least the proposed bound (method " + method + ").", scope,
                "estimate", ev(METHOD_CHECKER[method], "refused", stop="checker refused: " + R["refusals"][method]),
                gives="unknown", assumptions=[sids[METHOD_LEMMA[method]]])
    Lc, _, bmethod, L = best_bound(R)
    if Lc > U:
        out["failures"].append(entry["key"] + ": certified bound " + _q(L) + " exceeds a checked tour's cost " + str(U))
    # optimality of the best tour
    if Lc >= U:
        add(F("b1-optimal", tour=list(T), cost=U), "The tour " + _tour_text(T) + " of " + short + " is optimal.",
            scope, "computed", ev("ceil(L) = U (lemma L3a)", "gap 0", bound_method=bmethod), gives="yes",
            rests_on=[c_tour, bids[bmethod]], assumptions=[sids["L3a"]])
    else:
        add(F("b1-optimal", tour=list(T), cost=U), "The tour " + _tour_text(T) + " of " + short + " is optimal.",
            scope, "computed", ev("ceil(L) = U (lemma L3a)", "gap " + str(U - Lc), bound_method=bmethod,
                                  stop="gap U - ceil(L) = " + str(U - Lc) + " at the budget (best bound " + bmethod +
                                  "; " + ("OPT not computed at tier T3" if tier == "T3" else "tour not optimal") + ")"),
            gives="unknown", rests_on=[c_tour, bids[bmethod]], assumptions=[sids["L3a"]])
    opt = None
    if "dp-potential" in R["bounds"]:
        opt = int(R["bounds"]["dp-potential"])
        f_opt = F("b1-opt", value=opt)
        t_opt = "OPT(" + short + ") = " + str(opt) + "."
        add(f_opt, t_opt, scope, "computed", ev("skeinlab.tspcheck.check_potential and check_tour",
                                                 "tour cost " + str(U) + ", potential bound " + str(opt), method="dp"),
            gives="yes" if U == opt else "no", rests_on=[c_tour, bids["dp-potential"]])
        if "brute" in R:
            b = R["brute"]
            add(f_opt, t_opt, scope, "enumerated-with-coverage",
                ev("count of tours visited = " + str(b["expected"]), "OPT " + str(b["opt"]) + " over " +
                   str(b["count"]) + " tours", method="brute force"),
                gives="yes" if b["opt"] == opt and b["count"] == b["expected"] else "no")
        lpm = "subtour-lp" if inst.symmetric else "asym-subtour-lp"
        if lpm in R["bounds"]:
            lc = TC.ceil_q(R["bounds"][lpm])
            if lc == U or lc > U:
                add(f_opt, t_opt, scope, "computed", ev("ceil(LP certificate bound) = tour cost (lemma L3a)",
                                                         "ceil(L) " + str(lc) + ", U " + str(U), method="lp"),
                    gives="yes" if lc == U == opt else "no", rests_on=[c_tour, bids[lpm]], assumptions=[sids["L3a"]])
        out["opt"] = opt
    # the optimal tours
    if "optimal_set" in R or "brute" in R:
        if "brute" in R:
            base, complete = R["brute"]["tours"], True
        else:
            base, complete = R["optimal_set"]["tours"], R["optimal_set"]["complete"]
        f_set = F("b1-optimal-set", count=len(base), complete=complete,
                  tours_sha256=sha256_of_obj([list(t) for t in base]),
                  tours=[list(t) for t in base] if len(base) <= 20 else None)
        t_set = ("The optimal tours of " + short + (" are exactly " if complete else " include at least ") +
                 str(len(base)) + " tour" + ("" if len(base) == 1 else "s") + " (" +
                 ("each reversal pair counted once" if inst.symmetric else "directed") + ").")
        if "brute" in R:
            add(f_set, t_set, scope, "enumerated-with-coverage",
                ev("count of tours visited", str(R["brute"]["count"]) + " tours", method="brute force"), gives="yes")
        if "optimal_set" in R:
            os_ = R["optimal_set"]
            same = os_["tours"] == list(base) and os_["complete"] == complete
            # card B1-R1 (nit B1-N1): L6 holds only when a checked tour costs the potential's tour bound L(g)
            held = opt is not None and U == opt
            hyp = ("checked tour cost " + str(U) + " = tour bound L(g) " + str(opt) if held else
                   "L6's hypothesis fails: checked tour cost " + str(U) + ", tour bound L(g) " + str(opt))
            add(f_set, t_set, scope, "computed",
                ev("skeinlab.tspexact.walk_back on the checked potential; each tour checked", "listed " +
                   str(len(os_["tours"])) + (" (complete)" if os_["complete"] else " (stopped at the cap)"),
                   method="L6 walk", hypothesis=hyp, **({} if held else {"stop": hyp})),
                gives=("yes" if same else "no") if held else "unknown", rests_on=[c_tour, bids["dp-potential"]],
                assumptions=[sids["L6"]])
        out["optimal_count"] = len(base)
        out["optimal_complete"] = complete
    # labels
    lab = R.get("labels_enum") or R.get("labels_dp")
    if lab:
        rows = label_rows(lab)
        counts = label_counts(lab)
        f_lab = F("b1-labels", labels=rows, counts=counts)
        t_lab = ("Exact labels of " + short + ": for every " + ("edge" if inst.symmetric else "arc") + " e the least "
                 "tour cost using e and avoiding e are as listed (" + str(counts["required"]) + " required, " +
                 str(counts["optional"]) + " optional, " + str(counts["excluded"]) + " excluded).")
        if "labels_enum" in R:
            add(f_lab, t_lab, scope, "enumerated-with-coverage",
                ev("every tour visited", "labels by enumeration", method="enumeration"), gives="yes")
        if R.get("labels_dp") is not None:
            same = R["labels_dp"] == lab
            add(f_lab, t_lab, scope, "computed",
                ev("skeinlab.tspcheck.check_potential on each label table and check_tour on each recovered tour",
                   "checked", method="label tables", label_work=R["work"].get("labels", {})),
                gives="yes" if same else "no", assumptions=[sids["L1"], sids["L4"]])
        out["labels"] = counts
        out["labels_map"] = lab
    # the LP value
    if "lp_value" in R:
        lv = R["lp_value"]
        add(F("b1-lp-value", lp=lv["method"], value=_q(lv["value"]), primal_sha256=sha256_of_obj(lv["x"]),
              certificate_sha256=sha256_of_obj(R["certs"][lv["method"]])),
            "The " + ("subtour" if inst.symmetric else "asymmetric subtour") + " LP of " + short + " has value " +
            _q(lv["value"]) + ".", scope, "computed",
            ev("skeinlab.tspcheck.check_primal (primal point) and the bound of the dual certificate", "equal",
               primal=lv["x"]), gives="yes",
            rests_on=[bids[lv["method"]]])
        out["lp"] = lv["value"]
    # fixings
    if "fixings" in R:
        fx = R["fixings"]
        add(F("b1-fixings", bound_method=fx["method"], U=fx["U"], required=fx["required"], excluded=fx["excluded"]),
            "Given the checked tour of cost " + str(fx["U"]) + " and the " + fx["method"] + " certificate: " +
            str(len(fx["required"])) + " edges are in every tour of cost at most U and " + str(len(fx["excluded"])) +
            " in none (lemma L3c).", scope, "computed", ev("skeinlab.tspcheck.fixings", "computed"), gives="yes",
            rests_on=[c_tour, bids[fx["method"]]], assumptions=[sids["L3c"]])
        if lab:
            for e in fx["required"]:
                if lab[tuple(e)][1] <= fx["U"]:
                    out["failures"].append(entry["key"] + ": fixing marks " + str(e) + " required against its labels")
            for e in fx["excluded"]:
                if lab[tuple(e)][0] <= fx["U"]:
                    out["failures"].append(entry["key"] + ": fixing marks " + str(e) + " excluded against its labels")
        out["fixed"] = len(fx["required"]) + len(fx["excluded"])
    out.update({"U": U, "tour_method": tmethod, "best_bound": L, "best_bound_method": bmethod, "bounds": R["bounds"]})
    return out


def _tour_text(t):
    if len(t) <= 12:
        return "(" + ", ".join(str(v) for v in t) + ")"
    return "(" + ", ".join(str(v) for v in t[:6]) + ", ..., " + str(t[-1]) + ")"


def gap_records(entry, R, opt):
    """One record per (tour method, bound method) on the instance; T3 records of (ls, one-tree) carry the
    trajectories."""
    out = []
    for tm in TOUR_ORDER:
        if tm not in R["tours"]:
            continue
        t, U = R["tours"][tm]
        for bm in BOUND_ORDER:
            if bm not in R["bounds"]:
                continue
            L = R["bounds"][bm]
            Lc = TC.ceil_q(L)
            rec = {"instance": entry["id"], "key": entry["key"], "family": entry["family"], "n": entry["n"],
                   "tier": entry["tier"], "tour_method": tm, "tour": t, "U": U, "bound_method": bm, "L": _q(L),
                   "L_ceil": Lc, "certificate_sha256": sha256_of_obj(R["certs"][bm]) if bm in R["certs"] else
                   R.get("dp_table_sha256") if bm == "dp-potential" else "",
                   "checker": METHOD_CHECKER[bm], "checker_result": "pass", "opt": opt,
                   "tour_gap": None if opt is None else U - opt, "bound_gap": None if opt is None else opt - Lc,
                   "gap": U - Lc, "rel_gap": _q(Fraction(U - L) * Fraction(1, U)) if U else None,
                   "work": {"tour": R["work"].get("dp" if tm == "dp" else "ls", {}), "bound": R["work"].get(bm, {})},
                   "stop": R["stops"].get(bm, "budget" if entry["tier"] == "T3" and U != Lc else None)}
            if entry["tier"] == "T3" and tm == "ls" and bm == "one-tree":
                rec["trajectory_U"] = R.get("trajectory_U", [])
                rec["trajectory_L"] = R.get("trajectory_L", [])
            out.append(rec)
    return out


# ---------------------------------------------------------------------------------------------------------
# Controls

def relabel_potential(c, g, p):
    """The potential g of c from start 0, carried to the relabelled instance c'(i, j) = c(p(i), p(j)), from start
    s' with p(s') = 0. Returns (s', g')."""
    n = len(c)
    m = n - 1
    s2 = p.index(0)
    others = [v for v in range(n) if v != 0]
    others2 = [v for v in range(n) if v != s2]
    pos = [others.index(p[i]) for i in others2]
    h = [TX.INF] * ((1 << m) * m)
    for S2 in range(1, 1 << m):
        S = 0
        for i2 in range(m):
            if S2 >> i2 & 1:
                S |= 1 << pos[i2]
        for j2 in range(m):
            if S2 >> j2 & 1:
                h[S2 * m + j2] = g[S * m + pos[j2]]
    return s2, h


def run_controls(ctx, H, census_id, results, sids, cfg, entries):
    """The controls of PLAN section 4 (B1) and B1-DESIGN.md section 8 that need the pipeline; each a b1-control
    claim that gives yes or no (a no is also a failure)."""
    failures = []

    def control(name, ok, text, detail, assume=()):
        # the measured values are evidence, not part of the statement (review I4)
        ctx.add({"type": "b1-control", "applies_to": census_id, "milestone": MS, "control": name},
                text, census_id, "computed", ctx.evidence({}, {}, "run_all B1 controls", "pass" if ok else "fail",
                                                          detail=detail),
                gives="yes" if ok else "no", assumptions=list(assume))
        if not ok:
            failures.append("control " + name + " failed: " + canonical(detail))

    # four-city figures (D:2373-2383)
    costs = {lam: [TX.tour_cost(TI.four_city(lam).c, t) for t in TI.FOUR_CITY_TOURS] for lam in range(5)}
    ok = all(costs[lam] == [14 + lam, 16, 18 + lam] for lam in range(5))
    control("four-city-costs", ok, "Four-city family: the three tours cost 14 + lambda, 16 and 18 + lambda for "
            "lambda = 0..4.", {"costs": {str(k): v for k, v in costs.items()}})
    tie = TX.brute_force(TI.four_city(2))
    control("four-city-tie", tie[0] == 16 and len(tie[1]) == 2,
            "Four-city family at lambda = 2: two optimal tours, both of cost 16.",
            {"opt": tie[0], "optimal_tours": [list(t) for t in tie[1]]})
    i3 = TI.four_city(3)
    budget_cost = TC.check_tour(i3, list(TI.FOUR_CITY_TOURS[0]))
    o3 = TX.brute_force(i3)[0]
    control("four-city-budget", budget_cost == 17 and o3 == 16,
            "Four-city family at lambda = 3: under a budget of one tour the checked tour costs 17 and its optimality "
            "stays unknown; OPT is 16.", {"one_tour_cost": budget_cost, "opt": o3})
    iid3 = TI.instance_id(i3)
    ctx.add({"type": "b1-optimal", "applies_to": iid3, "milestone": MS, "tour": list(TI.FOUR_CITY_TOURS[0]),
             "cost": budget_cost, "budget": "one tour"},
            "Under a budget of one tour, the tour (0, 1, 2, 3) of " + iid3[4:20] + " is optimal.", iid3, "computed",
            ctx.evidence({"instance": iid3}, {}, "skeinlab.tspcheck.check_tour", "one tour evaluated",
                         stop="budget: one tour evaluated, no bound computed"), gives="unknown")
    mv = TI.four_city(3, on="BC")
    mc = [TX.tour_cost(mv.c, t) for t in TI.FOUR_CITY_TOURS]
    control("four-city-moved", mc == [17, 19, 18], "Four-city family, penalty 3 moved to BC: the three tours cost 17, "
            "19 and 18.", {"costs": mc})
    # H1 controls: m = 0 here, the census members by their results
    h0 = TI.h1_instance(SALT, 0)
    r0 = solve_instance(h0, "H", cfg)
    o0 = int(r0["bounds"]["dp-potential"]) if "dp-potential" in r0["bounds"] else None
    l0 = r0.get("lp_value", {}).get("value")
    control("h1-six-city", o0 == 10 and l0 == 9, "The six-city H1 control has OPT 10 and subtour-LP value 9 (ratio "
            "10/9, the published maximum for n = 6).", {"opt": o0, "lp": _q(l0) if l0 is not None else None},
            assume=[sids["L1"], sids["L2"]])
    for e in entries:
        if e["family"] == "H1":
            res = results[e["id"]]
            m = (e["n"] - 6) // 3
            control("h1-m" + str(m), res.get("opt") == 10 + 4 * m and res.get("lp") == 9 + 3 * m,
                    "H1 with m = " + str(m) + " (n = " + str(e["n"]) + ") has OPT " + str(10 + 4 * m) +
                    " and subtour-LP value " + str(9 + 3 * m) + ".",
                    {"opt": res.get("opt"), "lp": _q(res["lp"]) if res.get("lp") is not None else None},
                    assume=[sids["L1"], sids["L2"]])
    # subtour LP = OPT at n <= 5 (symmetric)
    small = [(e, results[e["id"]]) for e in entries if e["n"] <= 5 and e["inst"].symmetric]
    eq = [r.get("lp") == r.get("opt") for _, r in small]
    control("lp-equals-opt-n5", all(eq) and len(eq) > 0, "At n <= 5 the subtour LP equals OPT on every symmetric "
            "census instance (" + str(sum(eq)) + " of " + str(len(eq)) + ").", {"instances": len(eq), "equal": sum(eq)},
            assume=[sids["L1"], sids["L2"]])
    # published maxima
    worst, checked, over = Fraction(0), 0, []
    for e in entries:
        r = results[e["id"]]
        if e["n"] in PUBLISHED_MAX and r.get("opt") is not None and r.get("lp") and TI.is_metric(e["inst"].c):
            q = Fraction(r["opt"]) * Fraction(r["lp"].denominator, r["lp"].numerator)
            checked += 1
            worst = max(worst, q)
            if q > Fraction(*PUBLISHED_MAX[e["n"]]):
                over.append(e["key"])
    control("published-maximum", not over, "No metric census instance with 6 <= n <= 16 has OPT/LP above the "
            "published maximum for its n (" + str(checked) + " instances; largest ratio " + _q(worst) + "; " +
            PUBLISHED_SOURCE + ").", {"checked": checked, "largest": _q(worst), "over": over},
            assume=[sids["L1"], sids["L2"]])
    # mutated certificates must be refused
    mut = mutation_controls(entries)
    control("mutations-refused", all(ok for _, ok in mut), "Mutated certificates are refused by their checkers (" +
            str(sum(ok for _, ok in mut)) + " of " + str(len(mut)) + ").", {"cases": [[k, ok] for k, ok in mut]})
    # relabelled copies
    rel = relabel_controls(entries, results, cfg)
    control("relabelling", all(ok for _, ok in rel), "Relabelled copies change no value: OPT, the LP value, the best "
            "gap and the multiset of labels agree, and the dynamic-program certificate carried through the "
            "relabelling passes its checker with the same bound (" + str(sum(ok for _, ok in rel)) + " of " +
            str(len(rel)) + " copies).", {"copies": [[k, ok] for k, ok in rel]}, assume=[sids["L1"]])
    return failures


def canonical(x):
    from .util import canonical_json
    return canonical_json(x)


def mutation_controls(entries):
    """A raised final and a raised middle entry of a dynamic-program certificate, a negative cut multiplier, a cut
    holding every city, an empty cut, and a 1-tree certificate of the wrong length, on the first symmetric T1
    instance with n >= 6 of each family, and an asymmetric one."""
    out = []
    seen = set()
    for e in entries:
        inst = e["inst"]
        if e["tier"] != "T1" or inst.n < 6 or e["family"] in seen:
            continue
        seen.add(e["family"])
        c, n = inst.c, inst.n
        _, g, others, _ = TX.held_karp(c)
        m = n - 1
        full = ((1 << m) - 1) * m
        for label, idx in (("dp-raised-final", full + min(range(m), key=lambda a: g[full + a] + c[others[a]][0])),
                           ("dp-raised-middle", 3 * m + 1)):
            h = list(g)
            h[idx] += 1
            out.append([e["key"] + "/" + label, TC.refused(TC.check_potential(c, 0, h))])
        if inst.symmetric:
            for label, cert in (("negative-mu", {"pi": ["0"] * n, "cuts": [[1]], "mu": ["-1"]}),
                                ("cut-all", {"pi": ["0"] * n, "cuts": [list(range(n))], "mu": ["1"]}),
                                ("cut-empty", {"pi": ["0"] * n, "cuts": [[]], "mu": ["1"]})):
                out.append([e["key"] + "/" + label, TC.refused(TC.check_subtour_cert(inst, cert))])
            out.append([e["key"] + "/one-tree-short", TC.refused(TC.check_one_tree(inst, {"p": [0] * (n - 1), "D": 64}))])
        else:
            out.append([e["key"] + "/asym-negative-mu", TC.refused(TC.check_asym_cert(
                inst, {"alpha": ["0"] * n, "beta": ["0"] * n, "cuts": [[1]], "mu": ["-1"]}))])
        bad = list(range(n))
        bad[1] = 0
        out.append([e["key"] + "/tour-repeat", TC.refused(TC.check_tour(inst, bad))])
        out.append([e["key"] + "/tour-start", TC.refused(TC.check_tour(inst, list(range(1, n)) + [0]))])
    return [(k, ok) for k, ok in out]


def relabel_controls(entries, results, cfg):
    """One relabelled copy (tspinst.relabelled_copy) of the first T1 instance of each family at each n."""
    out = []
    done = set()
    for e in entries:
        if e["tier"] != "T1" or e["family"] not in TI.FAMILIES or (e["family"], e["n"]) in done:
            continue
        done.add((e["family"], e["n"]))
        inst = e["inst"]
        copy, p = TI.relabelled_copy(inst, SALT, e["key"])
        r0 = results[e["id"]]
        r1 = solve_instance(copy, "T1", cfg, brute=False, enum_labels=False, labels=inst.n <= cfg["labels_max"])
        lab0 = sorted(r0.get("labels_map", {}).values())
        lab1 = sorted((r1.get("labels_dp") or {}).values())
        _, g, _, _ = TX.held_karp(inst.c)
        s2, h = relabel_potential(inst.c, g, p)
        chk = _checked(TC.check_potential, copy.c, s2, h)
        ok = (r1.get("lp_value", {}).get("value") == r0.get("lp") and
              int(r1["bounds"].get("dp-potential", -1)) == r0.get("opt") and lab0 == lab1 and
              not TC.refused(chk) and chk["tour_bound"] == r0.get("opt") and
              best_tour(r1)[0] - best_bound(r1)[0] == r0["U"] - TC.ceil_q(r0["best_bound"]))
        out.append((e["key"], ok))
    return out


# ---------------------------------------------------------------------------------------------------------
# Observations per family and tier

def observations(ctx, census_id, entries, results, sids):
    groups = {}
    for e in entries:
        groups.setdefault((e["tier"], e["family"]), []).append(e)
    for (tier, fam), es in sorted(groups.items()):
        rs = [results[e["id"]] for e in es]
        with_opt = [r for r in rs if r.get("opt") is not None]
        lp_known = [r for r in with_opt if r.get("lp") is not None]
        tight = sum(1 for r in lp_known if TC.ceil_q(r["lp"]) == r["opt"])
        ratios = [Fraction(r["opt"]) * Fraction(r["lp"].denominator, r["lp"].numerator) for r in lp_known if r["lp"]]
        ot = [r for r in rs if "one-tree" in r["bounds"] and r.get("lp") is not None]
        ot_eq = sum(1 for r in ot if TC.ceil_q(r["bounds"]["one-tree"]) == TC.ceil_q(r["lp"]))
        gaps, tgaps, bgaps = {}, {}, {}
        for r in rs:
            g = r["U"] - TC.ceil_q(r["best_bound"])
            gaps[str(g)] = gaps.get(str(g), 0) + 1
            if r.get("opt") is not None:
                tgaps[str(r["U"] - r["opt"])] = tgaps.get(str(r["U"] - r["opt"]), 0) + 1
                if r.get("lp") is not None:
                    bg = r["opt"] - TC.ceil_q(r["lp"])
                    bgaps[str(bg)] = bgaps.get(str(bg), 0) + 1
        lab = [r["labels"] for r in rs if "labels" in r]
        counts = {"instances": len(es), "with_opt": len(with_opt), "lp_known": len(lp_known),
                  "ceil_lp_equals_opt": tight, "largest_opt_over_lp": _q(max(ratios)) if ratios else None,
                  "one_tree_with_lp": len(ot), "ceil_one_tree_equals_ceil_lp": ot_eq,
                  "best_gap_counts": gaps, "tour_gap_counts": tgaps, "lp_bound_gap_counts": bgaps,
                  "labelled": len(lab), "required": sum(x["required"] for x in lab),
                  "optional": sum(x["optional"] for x in lab), "excluded": sum(x["excluded"] for x in lab),
                  "optimal_tour_counts": _hist([r["optimal_count"] for r in rs if "optimal_count" in r]),
                  "fixed_edges": sum(r.get("fixed", 0) for r in rs)}
        ns = sorted({e["n"] for e in es})
        text = ("On census " + census_id[11:27] + ", family " + fam + ", tier " + tier + " (" + str(len(es)) +
                " instances, n in " + ", ".join(str(n) for n in ns) + "): the best gap U - ceil(L) is 0 on " +
                str(gaps.get("0", 0)) + "; ceil(subtour LP) = OPT on " + str(tight) + " of " + str(len(lp_known)) +
                (" ; optional edges " + str(counts["optional"]) if lab else "") + ".")
        lemmas = ["L1", "L2", "L3a", "L5"] + (["L3b"] if fam != "F8" else ["L2a"])
        ctx.add({"type": "b1-observation", "applies_to": census_id, "milestone": MS, "family": fam, "tier": tier,
                 "ns": ns, "counts": counts}, text, census_id, "observation",
                ctx.evidence({"census": census_id}, {}, "counts over the census claims", "counted",
                             instances_sha256=sha256_of_obj(sorted(e["id"] for e in es))), gives="yes",
                assumptions=[sids[x] for x in lemmas])


def _hist(xs):
    out = {}
    for x in xs:
        out[str(x)] = out.get(str(x), 0) + 1
    return out


# ---------------------------------------------------------------------------------------------------------
# The held-out look

def heldout_items(cfg):
    out = []
    for fam, n, count in cfg["heldout"]["items"]:
        for idx in range(count):
            out.append((fam + "/n" + str(n) + "/" + str(idx), TI.family_instance(fam, HELDOUT_SALT, n, idx)))
    m = cfg["heldout"]["h1_m"]
    out.append(("H1/m" + str(m), TI.h1_instance(HELDOUT_SALT, m)))
    return out


CONJECTURES = (
    ("K1", "ceil(1-tree bound with D = 64 and 300 subgradient steps) = ceil(subtour LP value) on every held-out "
           "symmetric instance with n <= 20."),
    ("K2", "ceil(subtour LP value) = OPT on at least 90% of the held-out F1, F4 and F5 instances with n = 12."),
    # card B1-R1 (nit B1-N3): stated at the held-out m only, which run_heldout fills in; no claim for other m
    ("K3", "At the held-out m (m = {m}), H1 with triangle weight 2 and m inner cities per path has OPT = {opt} and "
           "subtour-LP value {lp}, as 10 + 4m and 9 + 3m predict."),
    ("K4", "No held-out metric instance with 6 <= n <= 16 has OPT/LP above the published maximum for its n."),
)


def certified_opt(R):
    """Card D8-2 (outside review, M4): (OPT, None) when the potential's tour bound is the cost of the best checked tour,
    else (None, why). The bound alone is only a lower bound on OPT; the census claims already read it so (b1-opt)."""
    bound, U = R["bounds"].get("dp-potential"), best_tour(R)[0]
    if bound is None:
        return None, "no dynamic-program bound passed its checker"
    if U != bound:
        return None, "the best checked tour costs " + str(U) + ", the dynamic-program bound is " + _q(bound)
    return int(bound), None


def heldout_results(rows, m):
    """{conjecture: (reading, detail)} from the rows of the look (run_heldout), m being the held-out H1 size. Card D8-2
    (outside review, M4): a row whose OPT, LP value or 1-tree bound is not known is open, never counted for or against:
    a reading is yes or no only when every way of settling the open rows gives it, else unknown."""
    results = {}
    k1 = [r for r in rows if r["n"] <= 20 and r["family"] in SYM_FAMILIES + ("H1",)]
    k1_open = [r["key"] for r in k1 if r["lp"] is None or r["one_tree"] is None]
    k1_bad = [r["key"] for r in k1 if r["key"] not in k1_open and
              TC.ceil_q(Fraction(r["one_tree"])) != TC.ceil_q(Fraction(r["lp"]))]
    results["K1"] = ("no" if k1_bad else ("unknown" if k1_open else "yes"),
                     {"instances": len(k1), "counterexamples": k1_bad, "lp_not_finished": k1_open})
    k2 = [r for r in rows if r["n"] == 12 and r["family"] in ("F1", "F4", "F5")]
    k2_open = [r["key"] for r in k2 if r["lp"] is None or r["opt"] is None]
    k2_ok = sum(1 for r in k2 if r["key"] not in k2_open and TC.ceil_q(Fraction(r["lp"])) == r["opt"])
    results["K2"] = ("yes" if k2 and k2_ok * 10 >= len(k2) * 9 else
                     "no" if (k2_ok + len(k2_open)) * 10 < len(k2) * 9 else "unknown",
                     dict({"instances": len(k2), "ceil_lp_equals_opt": k2_ok}, **({"open": k2_open} if k2_open else {})))
    h = [r for r in rows if r["family"] == "H1"]
    if h and h[0]["opt"] is not None and h[0]["lp"] is not None:
        good = h[0]["opt"] == 10 + 4 * m and Fraction(h[0]["lp"]) == 9 + 3 * m
        results["K3"] = ("yes" if good else "no", {"m": m, "opt": h[0]["opt"], "lp": h[0]["lp"], "U": h[0]["U"]})
    else:
        results["K3"] = ("unknown", {"m": m, "stop": "OPT or LP not computed"})
    k4_all = [r for r in rows if r["metric"] and 6 <= r["n"] <= 16]
    k4 = [r for r in k4_all if r["opt"] is not None and r["lp"] is not None]
    k4_open = [r["key"] for r in k4_all if r["opt"] is None or r["lp"] is None]
    k4_bad = [r["key"] for r in k4 if Fraction(r["opt"]) * Fraction(Fraction(r["lp"]).denominator, Fraction(r["lp"]).numerator)
              > Fraction(*PUBLISHED_MAX[r["n"]])]
    results["K4"] = ("no" if k4_bad else "unknown" if k4_open else "yes",
                     dict({"instances": len(k4), "over": k4_bad}, **({"open": k4_open} if k4_open else {})))
    return results


def run_heldout(ctx, cfg, sids):
    spec = {"generator_version": TI.GENERATOR_VERSION, "salt": HELDOUT_SALT,
            "items": [list(x) for x in cfg["heldout"]["items"]], "h1_m": cfg["heldout"]["h1_m"],
            "families": "skeinlab.tspinst.family_instance and h1_instance"}
    split = HeldOut.b1_instances(spec, lambda: heldout_items(cfg), ctx.log_path, ctx.store.ids)
    # A2-R1's pattern: the post-look piece has the same statement (formal and scope) as the frozen conjecture, so
    # the frozen statement reads the outcome of the test, and two runs that disagree are a conflict.
    qids, frozen = [], {}
    m = cfg["heldout"]["h1_m"]
    for name, text in CONJECTURES:
        if name == "K3":
            text = text.format(m=m, opt=10 + 4 * m, lp=9 + 3 * m)
        formal = {"type": "b1-conjecture", "applies_to": split.split_id, "milestone": MS, "conjecture": name,
                  "prediction": text}
        sentence = ("Held-out conjecture " + name + ", frozen before the look at split " + split.split_id[:24] +
                    ": " + text)
        frozen[name] = (formal, sentence)
        qids.append(ctx.add(formal, sentence, split.split_id, "conjecture",
                            ctx.evidence({"split_spec": spec}, {}, "none yet: frozen before the look", "not run",
                                         stop="conjecture, frozen before the look; tested by the post-look piece"),
                            gives="unknown"))
    items = split.look(qids)
    rows = []
    for key, inst in items:
        lp = 21 if key.startswith("H1") else None
        R = solve_instance(inst, "H", cfg, lp=lp)
        opt, opt_stop = certified_opt(R)
        lpv = R.get("lp_value", {}).get("value")
        ot = R["bounds"].get("one-tree")
        rows.append({"key": key, "id": TI.instance_id(inst), "n": inst.n, "family": key.split("/")[0],
                     "metric": TI.is_metric(inst.c), "opt": opt, "lp": _q(lpv) if lpv is not None else None,
                     "one_tree": _q(ot) if ot is not None else None, "U": best_tour(R)[0],
                     "lp_stop": R["stops"].get("subtour-lp"), "failures": R["failures"],
                     **({"opt_stop": opt_stop} if opt_stop else {})})
    results = heldout_results(rows, m)
    for name, _ in CONJECTURES:
        val, detail = results[name]
        extra = {"detail": detail}
        if val == "unknown":
            extra["stop"] = "the look left it open: " + canonical(detail)
        formal, sentence = frozen[name]
        ctx.add(formal, sentence, split.split_id, "computed",
                ctx.evidence({"split": split.split_id}, {}, "the B1 checkers on the instances made by the look", val,
                             **extra),
                gives=val, assumptions=[sids[x] for x in ("L1", "L2", "L3a", "L3b")])
    return split.split_id, rows, results


# ---------------------------------------------------------------------------------------------------------
# The stage

def run_b1(ctx, H):
    cfg = CONFIGS[ctx.config]
    t_start = ctx.t_start
    sids, bindings = write_lemmas(ctx, H)
    H.write_json(ctx.out, "b1/lemma_bindings.json", {"lemma_file": LEMMA_FILE, "review": REVIEW,
                                                     "lemmas": {k: {"statement_id": sids[k], **v}
                                                                for k, v in bindings.items()}})
    entries, dropped, f6 = build_census(cfg)
    body = census_body(entries)
    census_id = "census:b1:" + sha256_of_obj(body)
    csha = H.write_json(ctx.out, "b1/census.json.gz", {
        "generator_version": TI.GENERATOR_VERSION, "salt": SALT, "census_id": census_id,
        "families": {k: v[0] for k, v in TI.FAMILIES.items()},
        "instances": [{"key": e["key"], "family": e["family"], "tier": e["tier"], "n": e["n"], "id": e["id"],
                       "symmetric": e["inst"].symmetric, "c": [list(r) for r in e["inst"].c]} for e in entries]})
    counts = {}
    for e in entries:
        k = e["tier"] + " " + e["family"] + " n=" + str(e["n"])
        counts[k] = counts.get(k, 0) + 1
    ctx.add({"type": "b1-census", "applies_to": census_id, "milestone": MS, "generator_version": TI.GENERATOR_VERSION,
             "salt": SALT, "count": len(entries), "counts": counts, "dropped_as_relabellings": len(dropped)},
            "The B1 discovery census " + census_id[11:27] + " holds " + str(len(entries)) + " instances, one per "
            "class up to relabelling (" + str(len(dropped)) + " repeats dropped), in tiers T1 to T3.", census_id,
            "computed", ctx.evidence({}, {"b1/census.json.gz": csha}, "skeinlab.tspinst.dedupe (exact isomorphism "
                                     "search on invariant collisions)", "computed", dropped=[list(d) for d in dropped]),
                                     gives="yes")
    for n, (got, count) in sorted(f6.items()):
        scope = census_id
        ctx.add({"type": "b1-f6-census", "applies_to": scope, "milestone": MS, "n": n, "count": got},
                "Up to relabelling the F6 instances (weights 1 and 2) on " + str(n) + " cities are exactly the " +
                str(got) + " graphs on " + str(n) + " vertices, all of them in the census.", scope,
                "enumerated-with-coverage",
                ctx.evidence({}, {}, "census.burnside_count(0, n) - burnside_count(0, n - 1) = " + str(count),
                             "equal" if got == count else "differs"),
                gives="yes" if got == count else "no")
        if got != count:
            ctx.failures.append("F6 census at n = " + str(n) + ": " + str(got) + " graphs, Burnside " + str(count))
    print("B1 census: %d instances (%d repeats dropped) [%s]" % (len(entries), len(dropped), H.seconds(t_start)),
          flush=True)
    results, gaps, certs, tours_file = {}, [], {}, {}
    for i, e in enumerate(entries):
        inst, tier = e["inst"], e["tier"]
        R = solve_instance(inst, tier, cfg, brute=tier == "T1", enum_labels=tier == "T1" and inst.n <= cfg["enum_labels_max"],
                           labels=tier in ("T1", "T2") and inst.n <= cfg["labels_max"])
        out = write_instance(ctx, e, R, sids, cfg)
        for f in out["failures"]:
            ctx.failures.append("B1 " + e["key"] + ": " + f)
        out.pop("failures")
        results[e["id"]] = out
        gaps.extend(gap_records(e, R, out.get("opt")))
        certs[e["id"]] = {m: R["certs"][m] for m in sorted(R["certs"])}
        if "optimal_set" in R:
            ts = R["optimal_set"]["tours"]
            tours_file[e["id"]] = {"count": len(ts), "complete": R["optimal_set"]["complete"],
                                   "tours": [list(t) for t in ts[:STORED_TOURS]],
                                   "tours_sha256": sha256_of_obj([list(t) for t in ts])}
        if (i + 1) % 100 == 0:
            print("  B1 %d of %d instances [%s]" % (i + 1, len(entries), H.seconds(t_start)), flush=True)
    H.write_json(ctx.out, "b1/gaps.json.gz", gaps)
    H.write_json(ctx.out, "b1/certificates.json.gz", certs)
    H.write_json(ctx.out, "b1/optimal_tours.json.gz", tours_file)
    print("B1 instances solved [%s]" % H.seconds(t_start), flush=True)
    for f in run_controls(ctx, H, census_id, results, sids, cfg, entries):
        ctx.failures.append("B1 " + f)
    observations(ctx, census_id, entries, results, sids)
    split_id, rows, hres = run_heldout(ctx, cfg, sids)
    H.write_json(ctx.out, "b1/heldout.json.gz", {"split": split_id, "rows": rows,
                                                 "results": {k: [v[0], v[1]] for k, v in hres.items()}})
    for r in rows:
        for f in r["failures"]:
            ctx.failures.append("B1 held-out " + r["key"] + ": " + f)
    print("B1 held-out look: " + ", ".join(k + " " + v[0] for k, v in sorted(hres.items())) +
          " [%s]" % H.seconds(t_start), flush=True)
