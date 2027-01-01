# Auren: Operational Readiness & Project Valuation Brief
**Author & Release Owner:** Mark Brandon Wilson (`@ConsciousMissing` | `consciousmissin@gmail.com`)  
**Date:** December 29, 2026 | **Release Track:** Developer Preview (`v0.30.0` / `main`)

---

## Executive Summary
**Auren** is a local-first, hardware-aware cognitive runtime, DevSecOps guard, and edge-AI control kernel built for **macOS, Linux, and Android (Termux)**. Unlike stateless LLM wrappers, Auren combines a deterministic **C++11 tick engine**, an **Autonomous Homeostatic & Teleological Core (HT-Core)**, and a peer-to-peer **UDP swarm mesh** (`UDP :8767`) with verified mobile edge benchmarks (**36.0% token/compute reduction**, **100.0% thermal veto accuracy**, and **4.578 ms SHA-256 Merkle rollback**).

---

## 1. Updated Technical Scope & Asset Inventory
Auren pairs a C++11 native telemetry stack with a modular Python 3.10+ async agent runtime and standalone distribution packages:

| Layer | Core Modules | Verification & Readiness Status |
| :--- | :--- | :--- |
| **HT-Core & Allostatic Control** | `core/homeostatic_teleological_core.py`, `core/active_policy_dispatcher.py`, `core/metabolic_evolution_guard.py`, `packages/auren-allostatic-guard/` | **Verified Edge Runtime (Termux):** `9/9` unit/sandbox tests passed (`test_ht_core.py`) + `ht_core_benchmark.py` verified. |
| **Workstation, HUD & C++11 Engine** | `auren_unified.py`, `web_hud.py`, `auren_ncc_engine.cpp`, `auren_ncc_tick.cpp` | **Supported Baseline:** C++11 binaries compiled & verified on Termux; macOS 13+ clean-install smoke test queued. |
| **Async Agent, Memory & Swarm** | `core/sovereign_consciousness.py`, `auren_dag.py`, `auren_mcp.py`, `core/live_swarm_udp_mesh.py` | **Active Runtime:** Verified via `py_compile`, SQLite persistence smoke tests, and non-blocking UDP peer loopback. |
| **DevSecOps & CI Guard** | `pyproject.toml`, `action.yml`, `engine/scanner.py`, `notifier.py` | **Packaged (`auren-guard`):** Turnkey CLI (`auren-agent`, `auren-mind`) & GitHub Marketplace Action for OAuth/secret scanning. |
| **Robotics & Actuation** | `firmware/`, `scripts/esp32_serial_bridge.py`, `core/parasitic_slam.py` | **Prototype Only:** Not safety-certified; requires supervised hardware-in-the-loop validation and physical E-Stop. |

---

## 2. Project Worth & Commercialization Roadmap
Because Auren is currently a pre-revenue, source-available developer preview, its commercial valuation is anchored in **replacement engineering value**, **verified edge-efficiency IP**, and **commercialization readiness multipliers**:

### A. Core Engineering & IP Asset Value
* **30-Milestone Unified Architecture (`M1–M30`):** Integrates C++11 deterministic ticks, hybrid RAG (`nomic-embed-text` + lexical), Active Inference thermal/battery throttling, Causal Do-Calculus action vetoes, UDP swarm offloading, and cryptographic self-patch rollback in one codebase.
* **Extractable Standalone Packages:** Includes zero-dependency `packages/auren-allostatic-guard/` (edge compute/thermal middleware) and `auren-guard` (CI/CD secret & OAuth security scanner) ready for modular licensing or acquisition.
* **Air-Gapped Privacy Architecture:** Loopback-first inference (`127.0.0.1` Ollama default), zero mandatory cloud telemetry, and auditable SQLite state address enterprise compliance requirements.

### B. Commercialization Multipliers (Next Milestones)
1. **Design Partner Pilots:** Execute 2–3 scoped pilots with edge-hardware, robotics, or air-gapped enterprise teams tracking crash-free uptime, thermal reduction, and setup friction.
2. **Packaged Distribution:** Publish signed macOS installers alongside PyPI/GitHub Marketplace releases for `auren-allostatic-guard` and `auren-guard`.
3. **Published Dual-License & SLA:** Finalize free non-commercial evaluation terms vs. paid commercial/OEM licenses and enterprise support SLAs.
4. **Third-Party License Audit:** Document license compatibility across bundled Python/C++ dependencies and open-weight models (`Llama 3.2`, `Qwen 2.5 Coder`, `Nomic Embed`).
5. **Active Checkout & Support Pipeline:** Launch a verified billing and issue-tracking channel managed by `@ConsciousMissing`.

---

## 3. Candidate Release Checklist (`v0.30.0` / `main`)
* **Candidate / Branch:** `main` (`a1b2c3-auren` modular runtime + M1–M30)
* **Date:** December 29, 2026
* **Release Owner:** Mark Brandon Wilson (`@ConsciousMissing`)
* **Intended Platforms:** Android Termux (Edge Benchmark Verified), macOS 13+ (Primary Workstation), Linux (Server/CI)
* **Rollback Baseline:** Prior tagged commit + `~/.auren/*.db` & `auren_mind.db` pre-upgrade snapshot

| Gate | Status | Verification Command / Evidence |
| :--- | :--- | :--- |
| **Python Unit & Sandbox Suite** | **PASS (Termux — 9/9 HT-Core & Sandbox)** | `python3 -m unittest tests/test_ht_core.py -v` (`119.9s`, 0 failures) |
| **HT-Core Edge Benchmarks** | **PASS (Termux Verified)** | `benchmarks/ht_core_benchmark.py` (36.0% token savings, 100% veto, 4.578 ms rollback) |
| **C++11 NCC Engine Build & Test** | **PASS (Termux Binary Verified)** | `auren_ncc_engine.cpp` & `auren_ncc_tick` compiled & verified |
| **Modular Runtime Compile & SQLite Smoke** | **PASS (Termux)** | `py_compile` + `PersistentConsciousness` & `AurenDAGOrchestrator` check |
| **macOS Clean-Install Smoke Test** | **PENDING (macOS 13+ Host Required)** | `./setup_macos_app.sh` -> `./Launch_Auren.command` -> restart persistence |
| **Commercial & Claim Alignment** | **PASS** | Docs explicitly state developer preview, data boundaries, & non-certified robotics |

---

## 4. Milestone 29 Update: Sovereign Consciousness & DevSecOps Packaging
* **Synthetic Conscience & Moral Gate (`core/sovereign_consciousness.py`):** Evaluates action reversibility, credential safety, and fatigue risk prior to execution; consolidates structured operational lessons into `auren_mind.db`.
* **Turnkey DevSecOps Distribution (`pyproject.toml` & `action.yml`):** Packaged as `auren-guard` (`auren-agent` & `auren-mind` CLI entrypoints) plus a composite GitHub Marketplace Action and CI security workflow.
* **Google Workspace & Gemini OAuth Guard (`engine/scanner.py` & `notifier.py`):** Blocks leaked `GOCSPX-` secrets, unverified JWT/WebView OAuth flows, and open redirects at pre-commit and CI stages with live Google Chat, Gmail, and Android alerts.

---

## 5. Milestone 30 Update: Autonomous Homeostatic & Teleological Core (`HT-Core`)
* **Closed-Loop Edge Control Kernel (`core/homeostatic_teleological_core.py`, `core/active_policy_dispatcher.py`, `core/metabolic_evolution_guard.py`):** Fuses real-time Android/Termux thermal zones, `/proc/loadavg`, battery state, `m7` composure, `NeurochemicalBath` neuromodulators, and `FreeEnergyActiveInference` into Global Workspace arbitration and `CausalDoCalculusEngine` action gating.
* **Verified Android/Termux Benchmark Results (`benchmarks/ht_core_benchmark.py`):**
  * **Token & Compute Budget Savings:** **36.0% reduction** (`65,536` adaptive tokens vs. `102,400` static tokens across a 100-turn mixed thermal/battery load profile, with `58` dynamic metabolic downshifts).
  * **Causal Intervention Veto Accuracy:** **100.0%** (`20/20` high-cost background tasks vetoed and redirected to `stabilize` under severe thermal pressure).
  * **SHA-256 Merkle Patch Rollback Speed:** **4.578 ms** verified end-to-end atomic snapshot + syntax/audit rollback latency.
* **Standalone Open-Source Package (`packages/auren-allostatic-guard/`):** Extracted zero-dependency `AllostaticGuard` and `MerklePatchGuard` middleware ready for standalone OEM/developer integration alongside `auren-guard`.
