from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

from common.scuc_model_py import load_case, solve_scuc


ROOT = Path(__file__).resolve().parents[1]
CASE = ROOT / "cases" / "case00_ieee39_2h_scuc_smoke"


class SmallScucSmokeTest(unittest.TestCase):
    def test_case_contract_and_restricted_license_dimensions(self):
        network, config = load_case(CASE)
        self.assertEqual(network["name"], CASE.name)
        self.assertEqual(len(network["buses"]), 39)
        self.assertEqual(len(network["gens"]), 10)
        self.assertEqual(len(network["branches"]), 46)
        self.assertEqual(config["T"], 2)
        self.assertEqual(len(config["load_mult"]), config["T"])
        self.assertEqual(config["contingencies"], [3])
        self.assertIn(3, {int(branch["id"]) for branch in network["branches"]})
        self.assertFalse(any(abs(float(gen.get("c2", 0.0))) > 1e-12 for gen in network["gens"]))

        provenance = json.loads((CASE / "PROVENANCE.json").read_text(encoding="utf-8"))
        self.assertFalse(provenance["runtime_dependency_on_source_repository"])

    def test_case_solves_and_balances_with_bundled_gurobi_license(self):
        network, config = load_case(CASE)
        solution = solve_scuc(network, config, quiet=True)
        self.assertEqual(solution["status"], "OPTIMAL")
        self.assertIsNotNone(solution["obj"])
        self.assertEqual(solution["T"], 2)
        self.assertEqual(solution["n_contingencies"], 1)
        self.assertEqual(solution["n_binary"], 60)

        base_demand = sum(float(bus["Pd"]) for bus in network["buses"])
        for t, multiplier in enumerate(config["load_mult"]):
            demand = base_demand * float(config["load_scale"]) * float(multiplier)
            generation = sum(float(row[t]) for row in solution["Pg_MW"])
            self.assertAlmostEqual(generation, demand, places=5)

    def test_runner_requires_and_uses_explicit_input_paths(self):
        # The public runner intentionally restricts outputs to repository/runs.
        output = ROOT / "runs" / "explicit-input-test" / "harness_result.json"
        try:
            completed = subprocess.run(
                [
                    sys.executable,
                    "run_case.py",
                    "--case",
                    CASE.name,
                    "--network",
                    str(CASE / "data" / "network.json"),
                    "--config",
                    str(CASE / "data" / "config.json"),
                    "--output",
                    str(output),
                ],
                cwd=ROOT,
                text=True,
                capture_output=True,
            )
            self.assertEqual(completed.returncode, 0, completed.stderr)
            result = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(result["case"], CASE.name)
            self.assertEqual(result["scuc"]["T"], 2)
        finally:
            if output.exists():
                output.unlink()
            if output.parent.exists():
                output.parent.rmdir()


if __name__ == "__main__":
    unittest.main()
