# SCUC Power Optimization

This repository contains a shared preventive DC-SCUC implementation and four
public network instances. It is the editable target repository for optimisation
agents; it contains no benchmark policy, hidden cases, or evaluator code.

It implements PowerOpt task-repository contract `1.0`. Public case roles,
stable entrypoint information, editable paths, and protected paths are declared
in `TASK_REPOSITORY.json`; source hashes and current license-audit status are in
`PROVENANCE.json`.

## Layout

```text
common/                  shared SCUC model
cases/<case-id>/data/    network.json and config.json for each public case
run_case.py              single runner for every case
TASK_REPOSITORY.json     versioned public repository contract
PROVENANCE.json          source hashes and redistribution status
```

## Included cases

| Case | Baseline runtime | Role |
| --- | ---: | --- |
| `case00_ieee39_2h_scuc_smoke` | 0.03 s | restricted-license interface smoke |
| `case17_pserc240_scuc` | 42.18 s | medium regression instance |
| `case21_goc793_scuc` | 543.4 s | large, slow development instance |
| `case23_snem1803_scuc` | 474.2 s | large, slow development instance |

Recorded times are from `mat-py/SOLVE_RUNTIME.md` with its 600 s limit and one
solver thread, except the reduced 39-bus smoke measurement recorded locally
with Gurobi 13.0.2. Its source hashes and reduction steps are recorded in the
case-level `PROVENANCE.json`; the materialised case has no runtime dependency
on `mat-py`.

## Running a case

```bash
python3 run_case.py --case case00_ieee39_2h_scuc_smoke \
  --network cases/case00_ieee39_2h_scuc_smoke/data/network.json \
  --config cases/case00_ieee39_2h_scuc_smoke/data/config.json
python3 run_case.py --case case17_pserc240_scuc \
  --network cases/case17_pserc240_scuc/data/network.json \
  --config cases/case17_pserc240_scuc/data/config.json
python3 run_case.py --case case21_goc793_scuc \
  --network cases/case21_goc793_scuc/data/network.json \
  --config cases/case21_goc793_scuc/data/config.json --time-limit-s 180 --threads 1
```

The runner writes `runs/<case-id>/harness_result.json`, outside the immutable
case data.

## Benchmark integration

The surrounding PowerOpt-Harness, not this repository, determines which files
an Agent is permitted to patch, which public cases it may run, resource limits,
held-out cases, and final scoring. A Harness adapter should invoke
`run_case.py` with its locked `--time-limit-s` and `--threads` values, then
validate the result against a clean immutable copy of the selected case data.
