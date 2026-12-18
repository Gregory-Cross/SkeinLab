"""Reproduce a prediction or check separately; run from the pinned scratch tree."""
import argparse
from math import factorial, prod
from pathlib import Path
import json
from time import perf_counter


def cln_prediction(t):
    # Independent descending partition recursion, not a quotient input.
    def partitions(total, maximum):
        if total == 0:
            yield ()
        for i in range(min(total, maximum), 0, -1):
            for tail in partitions(total - i, i):
                yield (i,) + tail

    result = 0
    for p in partitions(t // 2, t // 2):
        if sum(x >= 2 for x in p) >= 3:
            continue
        shape = tuple(2 * x for x in p)
        hooks = (width - j + sum(other > j for other in shape[i+1:])
                 for i, width in enumerate(shape) for j in range(width))
        value, remainder = divmod(factorial(t), prod(hooks))
        if remainder:
            raise ArithmeticError("hook length division has a remainder")
        result += value
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("predict", "check"))
    parser.add_argument("t", type=int, choices=range(2, 19, 2))
    parser.add_argument("prediction", type=Path, nargs="?")
    args = parser.parse_args()
    t = args.t
    if args.mode == "predict":
        start = perf_counter()
        result = dict(t=t, predicted_rank=cln_prediction(t),
                      prediction_wall_seconds=perf_counter() - start)
        print(json.dumps(result, sort_keys=True))
        return

    from skeinlab.krylov_orbit import propose_krylov_orbit
    from skeinlab.krylov_orbit_check import check_krylov_orbit

    start = perf_counter()
    offered = propose_krylov_orbit(t)
    proposed = perf_counter()
    checked = check_krylov_orbit(t, *offered)
    finished = perf_counter()
    # The comparison happens only after the theorem-independent checker ran.
    frozen = json.loads(args.prediction.read_text(encoding="utf-8"))
    if frozen["t"] != t:
        raise ValueError("prediction size mismatch")
    print(json.dumps(dict(checked=checked, offered_matrix=offered[0],
                          offered_orbit_counts=offered[1], offered_q=offered[2],
                          proposer_wall_seconds=proposed - start,
                          checker_wall_seconds=finished - proposed,
                          total_wall_seconds=finished - start,
                          prediction_match=checked["rank"] == frozen["predicted_rank"]),
                     sort_keys=True))
    if checked["rank"] != frozen["predicted_rank"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
