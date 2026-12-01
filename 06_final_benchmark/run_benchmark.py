"""Run the final GNBG benchmark in parallel and store the results per (function, algorithm).

Usage (from the repository root):
    .venv/Scripts/python.exe 06_final_benchmark/run_benchmark.py
    .venv/Scripts/python.exe 06_final_benchmark/run_benchmark.py --functions 13 --algorithms jde soma_atb

Every finished (function, algorithm) pair is saved to results/f{idx}_{alg}.npz; pairs whose file
already exists are skipped, so an interrupted benchmark can simply be started again.
"""

import argparse
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from algorithms import ALGORITHMS, CHECKPOINT_STEP, FUNCTIONS, NUM_RUNS, run_single  # noqa: E402
from gnbg import load_gnbg  # noqa: E402

DEFAULT_OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")


def result_path(out_dir, func_idx, alg_key):
    return os.path.join(out_dir, f"f{func_idx}_{alg_key}.npz")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--functions", type=int, nargs="+", default=FUNCTIONS)
    parser.add_argument("--algorithms", nargs="+", default=list(ALGORITHMS), choices=list(ALGORITHMS))
    parser.add_argument("--runs", type=int, default=NUM_RUNS)
    parser.add_argument("--workers", type=int, default=os.cpu_count())
    parser.add_argument("--max-evals", type=int, default=None, help="override the budget (for quick tests)")
    parser.add_argument("--out", default=DEFAULT_OUT)
    args = parser.parse_args()

    os.makedirs(args.out, exist_ok=True)

    # Pairs that still have to be computed
    pairs = [(f, a) for f in args.functions for a in args.algorithms
             if not os.path.exists(result_path(args.out, f, a))]
    skipped = len(args.functions) * len(args.algorithms) - len(pairs)
    print(f"{len(pairs)} pairs to run ({skipped} already done), {args.runs} runs each, {args.workers} workers")
    if not pairs:
        return

    budgets = {f: args.max_evals or load_gnbg(f).max_evals for f in args.functions}
    collected = {pair: {} for pair in pairs}
    start = time.time()

    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        futures = {
            pool.submit(run_single, f, a, r, budgets[f]): (f, a, r)
            for f, a in pairs for r in range(args.runs)
        }
        for future in as_completed(futures):
            f, a, r = futures[future]
            collected[(f, a)][r] = future.result()

            # Save the pair as soon as all its runs are finished
            if len(collected[(f, a)]) == args.runs:
                runs = [collected[(f, a)][i] for i in range(args.runs)]
                finals = np.array([run[0] for run in runs])
                np.savez_compressed(
                    result_path(args.out, f, a),
                    finals=finals,
                    curves=np.array([run[1] for run in runs]),
                    reach_points=np.array([run[2] for run in runs]),
                    fes=CHECKPOINT_STEP * np.arange(1, budgets[f] // CHECKPOINT_STEP + 1),
                )
                del collected[(f, a)]
                elapsed = time.time() - start
                print(f"[{elapsed / 60:6.1f} min] f{f:<2} {a:<10} done: "
                      f"mean {finals.mean():.3e}, median {np.median(finals):.3e}, min {finals.min():.3e}",
                      flush=True)

    print(f"Finished in {(time.time() - start) / 60:.1f} min")


if __name__ == "__main__":
    main()
