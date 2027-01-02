#!/usr/bin/env python3
"""Minimal, dependency-free acceptance gate; simulated examples are not SfM results."""
import json
import math
import sys

def decide(baseline, candidate, limits):
    """Development-set results only. Final held-out data must never guide revision."""
    keys = ("rmse_mm", "coverage", "runtime_sec")
    for row in (baseline, candidate):
        if any(k not in row or isinstance(row[k], bool) or
               not isinstance(row[k], (int, float)) or not math.isfinite(row[k]) for k in keys):
            return False, "invalid or missing measurement"
        if row["rmse_mm"] < 0 or not 0 <= row["coverage"] <= 1 or row["runtime_sec"] <= 0:
            return False, "invalid measurement range"
        if row.get("regression_pass") is not True:
            return False, "regression tests failed"
    if candidate["coverage"] < limits["min_coverage"]:
        return False, "coverage below gate"
    if candidate["coverage"] < baseline["coverage"] - limits["max_coverage_drop"]:
        return False, "coverage regression"
    if candidate["runtime_sec"] > limits["max_runtime_sec"]:
        return False, "runtime above gate"
    if baseline["rmse_mm"] - candidate["rmse_mm"] < limits["min_rmse_improvement_mm"]:
        return False, "insufficient error reduction"
    return True, "accepted on development set only"

def main():
    if len(sys.argv) == 2 and sys.argv[1] == "--self-test":
        base = {"rmse_mm": 10, "coverage": .97, "runtime_sec": 100, "regression_pass": True}
        limits = {"min_coverage": .95, "max_coverage_drop": .01, "max_runtime_sec": 150,
                  "min_rmse_improvement_mm": .2}
        cases = {
            "improved": ({**base, "rmse_mm": 8.8, "runtime_sec": 110}, True),
            "lower_error_but_missing_points": ({**base, "rmse_mm": 5, "coverage": .82}, False),
            "regression": ({**base, "rmse_mm": 8, "regression_pass": False}, False),
            "tiny_gain": ({**base, "rmse_mm": 9.95}, False),
        }
        for name, (c, expected) in cases.items():
            ok, reason = decide(base, c, limits)
            print(f"{name}: {ok} | {reason}")
            assert ok == expected
        print("PASS: synthetic metric gate, not physical SfM validation")
    elif len(sys.argv) == 2:
        with open(sys.argv[1], encoding="utf-8") as file:
            job = json.load(file)
        ok, reason = decide(job["baseline"], job["candidate"], job["limits"])
        print(json.dumps({"accepted":ok, "reason":reason}, ensure_ascii=False))
        sys.exit(0 if ok else 1)
    else:
        print("Usage: python hl-acceptance-gate.py --self-test | metrics.json")
        sys.exit(2)

if __name__ == "__main__":
    main()
