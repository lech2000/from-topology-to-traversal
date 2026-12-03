#!/usr/bin/env python3
"""Reproducible degree-preserving rewired connectome control for EDEN Drosophila Brainstem.

Compares the intact MaleCNS v1.0 whole-brain LIF graph (166,700 neurons, 25,582,938 synapses)
against degree-preserving rewired copies (global permutation of CSR `indices` preserving exact
per-neuron out-degree and exact global in-degree multiset across all 25.58M synapses).

Tests four biological sensorimotor & internal-state probes:
  1. Looming escape lateralization: LC4/LPLC2 (L/R) -> DNp01 (L/R)
  2. Visual steering lateralization: LC10a (L/R) -> DNa02 (L/R)
  3. Central Complex ring compass persistence: EPG (8 wedges) -> Delta7 / EPG free-run bump coherence
  4. Mushroom Body propagation: KCg-m/KCab -> MBON01..14 evoked rate over baseline
"""
from __future__ import annotations

import json
import math
import time
from pathlib import Path
import numpy as np
from flybrain import FlyBrain


def _rate(fired_set: set[int], target_set: set[int], dt: float) -> float:
    if not target_set:
        return 0.0
    return len(fired_set.intersection(target_set)) / dt / len(target_set)


def _decode_epg(fired_set: set[int], wedge_sets: list[set[int]], dt: float) -> tuple[int | None, float]:
    rates = [_rate(fired_set, ws, dt) for ws in wedge_sets]
    tot = sum(rates)
    if tot <= 1e-6:
        return None, 0.0
    cx = sum(r * math.cos(-math.pi + (i + 0.5) * (2 * math.pi / 8.0)) for i, r in enumerate(rates))
    sy = sum(r * math.sin(-math.pi + (i + 0.5) * (2 * math.pi / 8.0)) for i, r in enumerate(rates))
    coh = min(1.0, math.hypot(cx, sy) / tot)
    ang = math.atan2(sy, cx)
    w = int(((ang + math.pi) / (2 * math.pi)) * 8.0) % 8
    return w, coh


def eval_brain(brain: FlyBrain, seed: int = 64) -> dict:
    brain.reset(seed=seed)
    idx = {
        "loom_L": brain.cells(["LC4", "LPLC2"], side="L"),
        "loom_R": brain.cells(["LC4", "LPLC2"], side="R"),
        "chase_L": brain.cells(["LC10a"], side="L"),
        "chase_R": brain.cells(["LC10a"], side="R"),
        "gf_L": set(brain.cells(["DNp01"], side="L").tolist()),
        "gf_R": set(brain.cells(["DNp01"], side="R").tolist()),
        "steer_L": set(brain.cells(["DNa02"], side="L").tolist()),
        "steer_R": set(brain.cells(["DNa02"], side="R").tolist()),
        "kc": brain.cells(["KCg-m", "KCab"])[:140],
        "mbon_all": set(brain.cells(["MBON01", "MBON03", "MBON04", "MBON05", "MBON07", "MBON06", "MBON11", "MBON12", "MBON14"]).tolist()),
        "delta7": set(brain.cells(["Delta7"]).tolist()),
    }
    epg_all = brain.cells(["EPG"])
    n_epg = len(epg_all)
    epg_wedges = [epg_all[(w * n_epg) // 8:max((w * n_epg) // 8 + 1, ((w + 1) * n_epg) // 8)] for w in range(8)]
    epg_sets = [set(arr.tolist()) for arr in epg_wedges]
    dt = brain.dt

    # Warmup
    for _ in range(3):
        brain.step()

    # 1. Looming escape lateralization (LC4/LPLC2 -> DNp01)
    loom_correct = 0
    loom_trials = 0
    loom_ipsi_hz, loom_contra_hz = [], []
    for side in ("L", "R"):
        for t in range(6):
            brain.reset(seed=seed + 10 + t + (0 if side == "L" else 50))
            gfl_acc, gfr_acc = 0.0, 0.0
            for st in range(8):
                brain.stimulate(idx[f"loom_{side}"], 1.2)
                s = set(brain.step().tolist())
                if st >= 1:
                    gfl_acc += _rate(s, idx["gf_L"], dt)
                    gfr_acc += _rate(s, idx["gf_R"], dt)
            gfl, gfr = gfl_acc / 7.0, gfr_acc / 7.0
            ipsi, contra = (gfl, gfr) if side == "L" else (gfr, gfl)
            loom_ipsi_hz.append(ipsi)
            loom_contra_hz.append(contra)
            if ipsi > contra:
                loom_correct += 1
            loom_trials += 1

    # 2. Visual steering lateralization (LC10a -> DNa02)
    steer_correct = 0
    steer_trials = 0
    steer_ipsi_hz, steer_contra_hz = [], []
    for side in ("L", "R"):
        for t in range(6):
            brain.reset(seed=seed + 100 + t + (0 if side == "L" else 50))
            stl_acc, str_acc = 0.0, 0.0
            for st in range(8):
                brain.stimulate(idx[f"chase_{side}"], 1.2)
                s = set(brain.step().tolist())
                if st >= 1:
                    stl_acc += _rate(s, idx["steer_L"], dt)
                    str_acc += _rate(s, idx["steer_R"], dt)
            stl, str_ = stl_acc / 7.0, str_acc / 7.0
            ipsi, contra = (stl, str_) if side == "L" else (str_, stl)
            steer_ipsi_hz.append(ipsi)
            steer_contra_hz.append(contra)
            if ipsi > contra:
                steer_correct += 1
            steer_trials += 1

    # 3. EPG-Delta7 ring compass driven + 1-step free-run persistence
    cx_driven_acc = 0
    cx_driven_coh = []
    cx_d7_hz = []
    for w in range(8):
        brain.reset(seed=seed + 200 + w)
        # Drive wedge for 4 steps (80ms), then measure EPG + Delta7 response across steps 3..6
        d7_sum = 0.0
        w_rates = [0.0] * 8
        for st in range(6):
            if st < 4:
                brain.stimulate(epg_wedges[w], 1.2)
            s = set(brain.step().tolist())
            if st >= 2:
                d7_sum += _rate(s, idx["delta7"], dt)
                for wi in range(8):
                    w_rates[wi] += _rate(s, epg_sets[wi], dt)
        tot_w = sum(w_rates)
        if tot_w > 1e-6:
            cx_v = sum(r * math.cos(-math.pi + (i + 0.5) * (2 * math.pi / 8.0)) for i, r in enumerate(w_rates))
            sy_v = sum(r * math.sin(-math.pi + (i + 0.5) * (2 * math.pi / 8.0)) for i, r in enumerate(w_rates))
            coh = min(1.0, math.hypot(cx_v, sy_v) / tot_w)
            dec_w = int(((math.atan2(sy_v, cx_v) + math.pi) / (2 * math.pi)) * 8.0) % 8
        else:
            dec_w, coh = None, 0.0
        cx_driven_coh.append(coh)
        cx_d7_hz.append(d7_sum / 4.0)
        if dec_w is not None and min((dec_w - w) % 8, (w - dec_w) % 8) <= 1:
            cx_driven_acc += 1

    # 4. KC -> MBON propagation (evoked vs baseline)
    brain.reset(seed=seed + 300)
    base_rates = [_rate(set(brain.step().tolist()), idx["mbon_all"], dt) for _ in range(4)]
    evoked_rates = []
    for _ in range(8):
        brain.stimulate(idx["kc"], 1.0)
        evoked_rates.append(_rate(set(brain.step().tolist()), idx["mbon_all"], dt))

    return {
        "loom_lateralization_acc": round(loom_correct / max(1, loom_trials), 4),
        "loom_ipsi_hz": round(float(np.mean(loom_ipsi_hz)), 2),
        "loom_contra_hz": round(float(np.mean(loom_contra_hz)), 2),
        "steer_lateralization_acc": round(steer_correct / max(1, steer_trials), 4),
        "steer_ipsi_hz": round(float(np.mean(steer_ipsi_hz)), 2),
        "steer_contra_hz": round(float(np.mean(steer_contra_hz)), 2),
        "epg_compass_acc": round(cx_driven_acc / 8.0, 4),
        "epg_bump_coherence": round(float(np.mean(cx_driven_coh)), 4),
        "epg_delta7_hz": round(float(np.mean(cx_d7_hz)), 2),
        "mbon_baseline_hz": round(float(np.mean(base_rates)), 2),
        "mbon_evoked_hz": round(float(np.mean(evoked_rates)), 2),
        "mbon_evoked_gain": round(float(np.mean(evoked_rates)) - float(np.mean(base_rates)), 2),
    }


def main() -> None:
    t0 = time.time()
    brain = FlyBrain(device="cpu", seed=64)
    n_neurons = int(brain.n)
    n_synapses = int(len(brain.weights))

    print(f"Loaded intact MaleCNS graph: {n_neurons} neurons, {n_synapses} synapses", flush=True)
    intact = eval_brain(brain, seed=64)
    print("INTACT:", json.dumps(intact), flush=True)

    # Degree-preserving rewired controls (3 seeds):
    # Permute CSR column indices globally -> exact per-neuron out-degree AND exact global in-degree multiset preserved
    orig_indices = brain.indices.copy()
    rewired_runs = []
    for k, rseed in enumerate((101, 202, 303)):
        rng = np.random.default_rng(rseed)
        brain.indices = orig_indices[rng.permutation(len(orig_indices))]
        res = eval_brain(brain, seed=64)
        rewired_runs.append(res)
        print(f"REWIRED seed={rseed}:", json.dumps(res), flush=True)

    brain.indices = orig_indices
    rewired_mean = {
        k: round(float(np.mean([r[k] for r in rewired_runs])), 4)
        for k in intact.keys()
    }

    summary = {
        "timestamp_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "dataset": "MaleCNS v1.0",
        "neurons": n_neurons,
        "synapses": n_synapses,
        "rewire_method": "degree_preserving_csr_index_permutation (3 seeds: 101, 202, 303)",
        "elapsed_sec": round(time.time() - t0, 2),
        "intact": intact,
        "rewired_mean": rewired_mean,
        "rewired_runs": rewired_runs,
    }

    out_repo = Path(__file__).resolve().parent.parent / "docs" / "fly_rewired_control_results.json"
    out_repo.parent.mkdir(parents=True, exist_ok=True)
    out_repo.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print("SAVED RESULTS TO", out_repo, flush=True)


if __name__ == "__main__":
    main()
