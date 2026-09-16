#!/usr/bin/env python3
"""Run SCUC from explicit input files.

The Harness deliberately passes materialized immutable inputs here.  This
entrypoint never discovers data below ``cases/`` during a Harness run.
"""

from __future__ import annotations

import argparse
import copy
import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "common"))

from scuc_model_py import solve_scuc  # noqa: E402


def _load_json(path: Path, label: str) -> dict:
    resolved = path.resolve(strict=True)
    if not resolved.is_file():
        raise ValueError(f"--{label} must name a JSON file: {resolved}")
    value = json.loads(resolved.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"--{label} must contain a JSON object")
    return value


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--case", required=True, help="Case identifier used only for result metadata")
    parser.add_argument("--network", type=Path, required=True, help="Explicit network.json input")
    parser.add_argument("--config", type=Path, required=True, help="Explicit config.json input")
    parser.add_argument("--time-limit-s", type=float, help="Override the case's solver time limit")
    parser.add_argument("--threads", type=int, help="Override the case's solver thread count")
    parser.add_argument("--mip-gap", type=float, help="Override the case's target relative MIP gap")
    parser.add_argument("--output", type=Path, help="Result path; defaults to runs/<case>/harness_result.json")
    args = parser.parse_args()
    network = _load_json(args.network, "network")
    original_config = _load_json(args.config, "config")
    config = copy.deepcopy(original_config)
    if args.time_limit_s is not None:
        config["time_limit"] = args.time_limit_s
    if args.threads is not None:
        config["threads"] = args.threads
    if args.mip_gap is not None:
        config["mip_gap"] = args.mip_gap
    solution = solve_scuc(network, config, quiet=True)
    result = {
        "case": args.case,
        "scuc": solution,
        "solver_parameters": {**solution.get("solver_parameters", {}),
            "time_limit_s": config.get("time_limit"),
            "threads": config.get("threads"),
            "mip_gap": config.get("mip_gap"),
        },
    }
    output = args.output or ROOT / "runs" / args.case / "harness_result.json"
    output = output.resolve()
    runs_root = (ROOT / "runs").resolve()
    if output != runs_root and runs_root not in output.parents:
        parser.error("--output must remain under runs/")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))
    return 0 if solution.get("obj") is not None else 2


if __name__ == "__main__":
    raise SystemExit(main())
