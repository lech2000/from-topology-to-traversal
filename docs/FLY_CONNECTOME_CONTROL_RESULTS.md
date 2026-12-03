# EDEN — Drosophila MaleCNS v1.0 Brainstem: Rewired Connectome Control & Honesty Report

Date: `2026-12-03`  
Script: [`verification/fly_rewired_control.py`](../verification/fly_rewired_control.py)  
Raw JSON: [`docs/fly_rewired_control_results.json`](./fly_rewired_control_results.json)

## 1. Architecture & Honesty Separation

| Layer | Status | Details |
| --- | --- | --- |
| **Connectome Graph** | **Biological (frozen)** | Complete **MaleCNS v1.0** whole-brain LIF spiking graph: **166,700 neurons**, **25,582,938 directed synapses** (`dt = 20 ms`). Topology is 100% frozen. |
| **Anatomical Circuits Read Out** | **Biological** | `LC4/LPLC2 → DNp01` (looming escape L/R), `LC10a → DNa02` (visual steering L/R), `DNp09/DNg02_a/MDN` (locomotion), `KCg-m/KCab → MBON01..14 + PAM/PPL1` (Mushroom Body), `EPG [46] + Delta7 [42] + PFL3 L/R [24]` (Central Complex). |
| **Sensory/Motor Bridge** | **Engineered / Hand-Mapped** | Minecraft entity azimuth/distance, 4 odor channels (`food`, `nest`, `peer`, `danger`), and heading yaw are hand-mapped to current injections; `T4/T5` temporal motion/looming opponency pre-filter drives `LC4/LPLC2` & `LC10a`; DN firing rates propose Mineflayer actions to a 0%-LLM cognitive cortex. |
| **Online Plasticity** | **Engineered on Readout** | Online TD/RPE dopamine plasticity (PAM/PPL1 with eligibility traces) modulates only `KC → MBON` compartment gains (`w_app`, `w_avd`); connectome wiring remains frozen. |

## 2. Degree-Preserving Rewired Connectome Control

To test whether the biological wiring itself (rather than neuron counts, degree distribution, or hand-mapped inputs) drives circuit responses, we compared the **intact MaleCNS v1.0 graph** against **3 independent degree-preserving rewired copies** (global permutation of CSR `indices` across all 25,582,938 synapses, preserving every neuron's exact out-degree and the exact global in-degree multiset; seeds `101, 202, 303`).

Each trial uses an 8-step (`160 ms`) biological integration window after `brain.reset()`.

| Probe | Intact MaleCNS v1.0 | Degree-Preserving Rewired (mean of 3 seeds) | Verdict |
| --- | ---: | ---: | --- |
| **Looming escape (`LC4/LPLC2 → DNp01`) lateralization** | **100.0%** (`50.0` vs `0.0 Hz`) | **0.0%** (`0.0` vs `0.0 Hz`) | **Strong wiring effect** |
| **Mushroom Body propagation (`KC → MBON01..14`) gain** | **+13.02 Hz** (`0.0 → 13.02 Hz`) | **+0.26 Hz** (`0.0 / 0.52 / 0.26 Hz`) | **Strong wiring effect (50×)** |
| **Central Complex downstream (`EPG → Delta7`) evoked rate** | **2.49 Hz** | **0.00 Hz** (`0.0 / 0.0 / 0.0 Hz`) | **Strong wiring effect** |
| **Visual steering (`LC10a → DNa02`) bare 160 ms pulse** | **8.3%** (`0.6` vs `0.0 Hz`) | **0.0%** (`0.0` vs `0.0 Hz`) | **Weak / negative on bare pulse** (honestly reported) |
| *Sanity check: directly driven `EPG` bump readout* | *100% (`R = 1.0`)* | *100% (`R = 1.0`)* | *Direct stimulation only; synaptic `EPG → Delta7` collapses to `0.0 Hz`* |

## 3. Reproduction

```bash
python3 verification/fly_rewired_control.py
```
