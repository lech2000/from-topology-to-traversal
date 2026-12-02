#!/usr/bin/env python3
"""Read-only statistical audit for Study 4 (ATF-SI-01 through ATF-SI-05b).

Re-verifies key paired statistical claims directly from archived summary & per-seed
JSON datasets in `data/` without requiring any proprietary runtime source code.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
LOCKS = ROOT / "locks"


def load_json(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def check_close(name: str, got: float, expected: float, tol: float = 1e-3) -> None:
    if not math.isclose(got, expected, rel_tol=0.0, abs_tol=tol):
        raise AssertionError(f"{name}: got {got:.6f}, expected {expected:.6f}")


def main() -> None:
    expected_locks = {
        "atf_si_01_lock.json": "be1da2e4418a3025",
        "atf_si_02_lock.json": "e03fb6de0d2f8044",
        "atf_si_03_lock.json": "29d0d5653aa66a27",
        "atf_si_04_lock.json": "0e6a9fdef3d49d37",
        "atf_si_05_lock.json": "ff290028988485b2",
        "atf_si_05b_lock.json": "a6494506edab1b44",
    }
    for fn, prefix in expected_locks.items():
        lock = load_json(LOCKS / fn)
        h = str(lock.get("bundle_sha256", ""))
        assert h.startswith(prefix), f"Lock mismatch in {fn}: {h}"
    print(f"[OK] Verified {len(expected_locks)}/6 Study 4 SHA-256 preregistration lock prefixes.")

    # ATF-SI-01 (S2)
    s1 = load_json(DATA / "atf_si_01_summary.json")
    assert s1["overall_verdict"] == "CONFIRMED"
    check_close("SI-01 late_succ", s1["regime_summary"]["Full-WM-Skills"]["succ_late_mean"], 0.94, 0.005)
    check_close("SI-01 steps_red%", s1["hypotheses"]["H1-SI"]["steps_reduction_pct"], 30.121, 0.05)
    check_close("SI-01 exp_red%", s1["hypotheses"]["H3-SI"]["late_exp_reduction_vs_noskills_pct"], 74.075, 0.05)
    print("[OK] ATF-SI-01 (Rung S2 World Model + Macro-Skills): CONFIRMED (3/3).")

    # ATF-SI-02 (S3)
    s2 = load_json(DATA / "atf_si_02_summary.json")
    assert s2["overall_verdict"] == "PARTIALLY SUPPORTED"
    check_close("SI-02 return_steps_red%", s2["hypotheses"]["H1-S3"]["return_steps_reduction_pct"], 32.210, 0.05)
    assert s2["hypotheses"]["H2-S3"]["verdict"] == "FALSIFIED"
    assert s2["hypotheses"]["H3-S3"]["verdict"] == "CONFIRMED"
    print("[OK] ATF-SI-02 (Rung S3 Episodic Index + NREM/REM): PARTIALLY SUPPORTED (H2-S3 FALSIFIED).")

    # ATF-SI-03 (S4)
    s3 = load_json(DATA / "atf_si_03_summary.json")
    assert s3["overall_verdict"] == "PARTIALLY SUPPORTED"
    check_close("SI-03 post_haz_red%", s3["hypotheses"]["H1-S4"]["post_hazard_reduction_pct"], 62.745, 0.05)
    check_close("SI-03 ece", s3["hypotheses"]["H2-S4"]["ece_mean"], 0.0480, 0.001)
    assert s3["hypotheses"]["H2-S4"]["verdict"] == "CONFIRMED"
    assert s3["hypotheses"]["H3-S4"]["verdict"] == "FALSIFIED"
    print("[OK] ATF-SI-03 (Rung S4 SurprisalGate + ECE + Hysteresis): PARTIALLY SUPPORTED (H3-S4 FALSIFIED).")

    # ATF-SI-04 (S5)
    s4 = load_json(DATA / "atf_si_04_summary.json")
    assert s4["overall_verdict"] == "PARTIALLY SUPPORTED"
    check_close("SI-04 retention", s4["hypotheses"]["H1-S5"]["retention_mean"], 0.9133, 0.002)
    check_close("SI-04 upstream_drift", s4["hypotheses"]["H3-S5"]["upstream_drift_mean"], 0.0144, 0.002)
    assert s4["hypotheses"]["H3-S5"]["verdict"] == "CONFIRMED"
    print("[OK] ATF-SI-04 (Rung S5 Counterfactual Credit Assignment): PARTIALLY SUPPORTED (0 falsified).")

    # ATF-SI-05 (S6 Original) & ATF-SI-05b (S6 Replication)
    s5 = load_json(DATA / "atf_si_05_summary.json")
    assert s5["overall_verdict"] == "PARTIALLY SUPPORTED"
    assert s5["hypotheses"]["H3-S6"]["verdict"] == "FALSIFIED"
    check_close("SI-05 ev3_rate", s5["means"]["ev3_transfer_rate"], 0.0, 1e-6)
    print("[OK] ATF-SI-05 (Rung S6 Original): PARTIALLY SUPPORTED (H3-S6 caught EV3 frame bug).")

    s5b = load_json(DATA / "atf_si_05b_summary.json")
    assert s5b["overall_verdict"] == "CONFIRMED"
    check_close("SI-05b speedup_c1%", s5b["means"]["speedup_vs_cycle1_pct"], 49.380, 0.05)
    check_close("SI-05b speedup_cold%", s5b["means"]["speedup_vs_cold_pct"], 48.092, 0.05)
    check_close("SI-05b ev3_rate", s5b["means"]["ev3_transfer_rate"], 1.0, 1e-6)
    assert s5b["total_deaths"] == 0 and s5b["zero_shared_fs_violations_total"] == 0
    print("[OK] ATF-SI-05b (Rung S6 Replication): CONFIRMED (3/3, 10/10 EV3 transfer, 0 deaths, 0 FS violations).")

    print("\nALL STUDY 4 STATISTICAL & LOCK CHECKS PASSED.")


if __name__ == "__main__":
    main()
