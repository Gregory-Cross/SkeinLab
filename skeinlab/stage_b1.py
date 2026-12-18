"""The worker module of stage B1 (card S1-R4), run in the stage's own interpreter by skeinlab.stagerun. B1's code is
the closure util.module_closure walks from this file: trackb.py, stagekit.py, stagerun.py and what they import."""
from .stagekit import Helpers
from .stagerun import run
from .trackb import run_b1

STAGE = "B1"
COMMAND = "import skeinlab.stage_b1 as w; w.main()"
STARTS = ("skeinlab/stage_b1.py",)


def body(ctx):
    run_b1(ctx, Helpers)


def main():
    run(STAGE, COMMAND, STARTS, body)
