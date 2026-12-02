# From Topology to Traversal — Zenodo Companion & Verification Package (v3.0.0, IP-Protected Edition)

Expanded empirical companion manuscript (**PDF + LaTeX**), 9 publication figures, complete Studies 1–4 summary and per-seed datasets (`ATF-AF-01..05` and `ATF-SI-01..05b`, 6-Rung Self-Improvement Ladder `S1–S6`), immutable SHA-256 preregistration priority locks, and standalone read-only statistical verification scripts continuing:

> Lyakh, S., & Meyman, E. (2026). *The Topology of Consciousness: Transport, Terrain, and the Emergent Self-Model*. Zenodo. DOI: [10.5281/zenodo.20369331](https://zenodo.org/records/20369331).

## Intellectual Property & License Notice

- **License:** `CC BY-NC-ND 4.0` (Attribution — NonCommercial — NoDerivatives). Commercial use, redistribution as modified derivatives, or extraction of proprietary architecture is prohibited without explicit written authorization from the authors.
- **No Production Source Code Included:** This archive intentionally omits proprietary production source code (`adam-cloud-rs` Rust crates, live Python/Node cognitive runtime, and hardware drivers). Timestamped scientific priority and pre-execution integrity are cryptographically attested via the immutable SHA-256 lock manifests in `locks/`. Academic reproducibility audits of the private runtime are available under mutual NDA.

## Contents

- `From_Topology_to_Traversal_v3.pdf` — Camera-ready typeset manuscript with all 9 embedded figures (Studies 1–4 + Live v0.4.0 & Acto-Prism Survival Annealing).
- `From_Topology_to_Traversal_v3.tex` — Complete LaTeX manuscript source.
- `figures/fig1_imaginal_transport.png` .. `fig9_s6_longitudinal_and_ev3_transfer.png` — 9 journal figures (`fig8` and `fig9` cover Study 4 `S1–S6` & LEGO EV3 transfer).
- `data/` — Complete JSON statistical summaries (Studies 1–4) and per-seed Common Random Numbers raw datasets (`atf_si_01_seeds.json` .. `atf_si_05b_seeds.json`).
- `locks/` — Six immutable SHA-256 preregistration lock manifests (`atf_si_01_lock.json` .. `atf_si_05b_lock.json`) establishing cryptographic priority prior to test-seed execution.
- `verification/` — Read-only audit scripts (`verify_package_integrity.py`, `verify_study4_statistics.py`) requiring only Python 3 standard library.
- `IP_AND_DATA_AVAILABILITY.md`, `CITATION.cff`, `zenodo_metadata.json`, `SHA256SUMS.txt`.

## Live Observation Streams

Continuous real-time behavioral and telemetry streams of the persistent Adam × Eva embodied testbed are publicly observable at:
- Kick: https://kick.com/sergeylech
- Twitch: https://www.twitch.tv/sergeylech

## Quick Verification

```bash
python3 verification/verify_package_integrity.py
python3 verification/verify_study4_statistics.py
```
