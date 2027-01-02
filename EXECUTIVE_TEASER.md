# AUREN (`v0.44.0`) — Executive Technical & IP Teaser
**Author & Release Owner:** Mark Brandon Wilson (`@ConsciousMissing` | `consciousmissin@gmail.com`)  
**Platforms:** Android (Termux), macOS 13+, Linux | **License:** Source-Available (Commercial / OEM Rights Reserved)

---

### The Problem
1. **Edge Hardware Fragility:** Standard AI agents run unthrottled on battery-powered devices, causing thermal spikes, brownouts, and OS process kills.
2. **Cloud Privacy & OAuth Risks:** Enterprise and mobile builders routinely leak credentials (`GOCSPX-` secrets, unverified JWTs) or send sensitive data to external APIs.

### The Solution
**Auren** pairs a deterministic **C++11 brainstem tick engine** (`auren_ncc_engine.cpp`) with a Python **Autonomous Homeostatic & Teleological Core (`HT-Core`)** and zero-server **UDP swarm mesh (`UDP :8767`)**:
* **Hardware-Aware Model & Token Routing:** Reads live `/sys/class/thermal`, CPU load, and battery telemetry to dynamically downshift models and cap token budgets.
* **Causal Safety & Atomic Rollback:** Vetoes heavy tasks under thermal stress and gates sandboxed self-patches behind SHA-256 Merkle state roots.
* **Extractable Standalone Middleware:** Includes `auren-allostatic-guard` (zero-dependency edge resource control) and `auren-guard` (CLI + GitHub Action for pre-commit/CI Google OAuth & secret scanning).

### Verified Mobile Edge Benchmarks (`benchmarks/ht_core_benchmark.py`)
* **36.0% Token & Compute Reduction:** `65,536` adaptive tokens vs. `102,400` static tokens across a 100-turn mixed thermal/battery load profile (`58` dynamic metabolic downshifts).
* **100.0% Causal Veto Accuracy:** Every high-cost background task automatically vetoed and redirected to `stabilize` under severe thermal pressure.
* **~4.6–6.1 ms Merkle Rollback:** Verified atomic snapshot and syntax/security rollback latency.

### Collaboration Pathways
* **Pre-Seed Investment / Design Partner Pilots:** Validating multi-device ARM/robotics endurance and DevSecOps CI deployments.
* **OEM Licensing / Strategic IP Acquisition:** Available for edge-AI hardware, robotics, and enterprise privacy vendors.

*Full technical data room, architecture inventory, and benchmark logs available upon request (`consciousmissin@gmail.com`).*
