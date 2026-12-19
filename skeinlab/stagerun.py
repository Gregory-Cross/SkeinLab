"""A Track B stage in an interpreter of its own (card S1-R4: Claude A's decision on Codex F's findings R3-F1 to R3-F3,
and the finding that S1-R3's Track B code version covered only the stage's static closure while other code ran in the
same process).

Words, in mathematical terms: the closure of a stage is the set of package files util.module_closure reaches from the
stage's worker module by static imports; the stage's code version is the SHA-256 of the closure's bytes together with
the interpreter that runs them (stagekit.named_version).

run_all starts the interpreter as python <stagekit.WORKER_FLAGS> -c "import skeinlab.<worker> as w; w.main()" <request>,
in the repository root, with the pinned environment (card S1-R5: stagekit.pinned_env, PYTHONHASHSEED=0 and no other
PYTHON variable), and the worker module calls run. run refuses (exit 2) unless the interpreter was started exactly so
(stagekit.worker_refusal: no environment variable or user folder adds to the module search path, the site module
does not run, so no .pth file of site-packages runs code before the stage, and the hash seed is 0), every module it
loaded came from where the walk expects (stagekit.loaded_origins_refusal), and it has run or read no project code
outside the closure (stagekit.closure_refusal), both before the stage and after it. So the closure's code version
covers every line of project code that ran while the stage wrote its claims: a method attached to a closure class from
a file outside the closure, or any other edit outside it, cannot reach the stage. The version also names the interpreter,
card D8-2: with the SHA-256 of its standard library (stagekit.interpreter).

The request, the one argument after the command, is canonical JSON: {"stage", "config", "out", "store", "prior",
"fresh", "log", "command", "result"}, with "store" the store file the stage appends to, "prior" the earlier store files
it reads, "log" the look log and "result" the file the worker writes, all absolute paths inside the output folder "out".
The result is {"version", "interpreter", "inputs", "failures", "claims"} (inputs as stagekit.inputs_map records them:
the reads made at import time and by the stage), or {"refused": a sentence}. Nothing else crosses from run_all: no
object, only these strings and the output folder.
"""
import sys
import time

from .claims import Store
from .stagekit import (ROOT, Ctx, StageRefused, all_stage_reads, closure_refusal, foreign_opens, inputs_map,
                       interpreter, loaded_origins_refusal, named_version, worker_refusal)
from .util import DynamicImportRefused, canonical_json, loads_strict, module_closure, read_mark, stage_code_version
from .util import opens_since, reads_since, write_text

REQUEST_KEYS = ("stage", "config", "out", "store", "prior", "fresh", "log", "command", "result")


def _check(closure):
    refusal = loaded_origins_refusal(ROOT) or closure_refusal(ROOT, closure)
    if refusal:
        raise StageRefused(refusal)


def run(stage, command, starts, body):
    """Run body(ctx), the stage `stage`, in this interpreter, started with `command` (the worker module's own fixed
    text); write the result file the request names and exit: 0, or 2 on a refusal. starts: the files the closure is
    walked from (the worker module)."""
    refusal = worker_refusal(ROOT, command, 1)
    if refusal:
        print("REFUSED: " + refusal, flush=True)
        raise SystemExit(2)
    req = loads_strict(sys.argv[1])
    if not isinstance(req, dict) or sorted(req) != sorted(REQUEST_KEYS) or req["stage"] != stage:
        print("REFUSED: the request does not name the fields " + ", ".join(REQUEST_KEYS) + " for stage " + stage,
              flush=True)
        raise SystemExit(2)
    try:
        closure = module_closure(ROOT, starts)
        version = named_version(stage_code_version(ROOT, starts))
        _check(closure)
        store = Store(req["store"], fresh=req["fresh"], prior=req["prior"])
        ctx = Ctx(req["config"], req["out"], store, req["log"], version, req["command"], time.perf_counter_ns())
        ctx.read_mark = read_mark()
        ctx.startup_reads = reads_since(0)[:ctx.read_mark]  # card S1-R5: everything read before the stage began
        before = len(store.records)
        body(ctx)
        _check(closure)
        foreign = foreign_opens(req["out"], opens_since(0))     # card S1-R5: this interpreter, from its start
        if foreign:
            raise StageRefused("stage " + stage + " opened " + foreign[0] + " other than through util, so the file is "
                               "not among its inputs (card S1-R5); read it through util.read_bytes")
        # card S1-R6: the inputs are the stage's data reads and its gate reader's reads (stagekit.all_stage_reads)
        result = {"version": version, "interpreter": interpreter(),
                  "inputs": inputs_map(req["out"], all_stage_reads(ctx)),
                  "failures": list(ctx.failures), "claims": len(store.records) - before}
    except (StageRefused, DynamicImportRefused) as exc:
        result = {"refused": str(exc)}
    write_text(req["result"], canonical_json(result) + "\n")
    if "refused" in result:
        print("REFUSED: " + result["refused"], flush=True)
        raise SystemExit(2)
    raise SystemExit(0)
