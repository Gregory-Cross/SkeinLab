"""The test suite in a pinned interpreter (card D8-2; outside review, finding M3).

    python run_tests.py                     every test (python -m unittest discover -s tests)
    python run_tests.py tests.test_linalg   the arguments go to python -m unittest

A run of the pipeline is pinned (run_all.launch, stagekit.pinned_refusal): hash seed 0, no optimisation, UTF-8 mode
stagekit.PINNED_UTF8, no PYTHON variable but PYTHONHASHSEED. Tests that call run_all.main in their own process compute
the code versions of that process's interpreter, so an interpreter with other settings refuses the stage it starts and
the tests fail for a reason that is not in the code. This file starts the suite again in a pinned interpreter when it
was started otherwise. Exit status as unittest's: 0 when every test passes, 5 when none was found, 1 otherwise; 2 when
the interpreter cannot be pinned.
"""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.pycache_prefix = os.path.join(ROOT, "run_all.py", "no-bytecode-cache")      # as run_all.py sets it
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from skeinlab.stagekit import PINNED_FLAGS, pinned_env, pinned_refusal  # noqa: E402

STARTED = "SKEINLAB_PINNED_TESTS"


def main(argv):
    why = pinned_refusal()
    if why is not None:
        if os.environ.get(STARTED) == "1":
            print("REFUSED: " + why + ", though it was started pinned", flush=True)
            return 2
        env = pinned_env()
        env[STARTED] = "1"
        return subprocess.call([sys.executable] + PINNED_FLAGS + [os.path.abspath(__file__)] + list(argv), env=env, cwd=ROOT)
    import unittest
    os.environ.pop(STARTED, None)
    os.chdir(ROOT)
    program = unittest.main(module=None, argv=["python -m unittest"] + (list(argv) or ["discover", "-s", "tests"]), exit=False)
    if not program.result.testsRun:
        return 5
    return 0 if program.result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
