# AUREN (`ConsciousMissing/a1b2c3`)

[![Release](https://img.shields.io/github/v/release/ConsciousMissing/a1b2c3?include_prereleases&color=blue)](https://github.com/ConsciousMissing/a1b2c3/releases)
[![Unified Formula & Immune CI](https://github.com/ConsciousMissing/a1b2c3/actions/workflows/auren_ci.yml/badge.svg)](https://github.com/ConsciousMissing/a1b2c3/actions/workflows/auren_ci.yml)
[![C++11 NCC Engine](https://github.com/ConsciousMissing/a1b2c3/actions/workflows/cpp_build.yml/badge.svg)](https://github.com/ConsciousMissing/a1b2c3/actions/workflows/cpp_build.yml)
[![Evolution Gate](https://github.com/ConsciousMissing/a1b2c3/actions/workflows/evolution_gate.yml/badge.svg)](https://github.com/ConsciousMissing/a1b2c3/actions/workflows/evolution_gate.yml)
[![Android Overlay APK](https://github.com/ConsciousMissing/a1b2c3/actions/workflows/android_overlay_apk.yml/badge.svg)](https://github.com/ConsciousMissing/a1b2c3/actions/workflows/android_overlay_apk.yml)
[![Verification Gate](https://github.com/ConsciousMissing/a1b2c3/actions/workflows/macos_verify.yml/badge.svg)](https://github.com/ConsciousMissing/a1b2c3/actions/workflows/macos_verify.yml)

> **Status:** Experimental, source-available developer preview (`v0.44.0` / Milestones 1–44). Not a production-certified or safety-certified robotics product.

**AUREN** is a local-first, hardware-aware cognitive runtime, edge-AI control kernel, and DevSecOps security suite designed for **macOS, Linux, and Android (Termux)**. It pairs a hybrid **C++11 Neural Correlates of Consciousness (NCC) engine** with an **Autonomous Homeostatic & Teleological Core (HT-Core)**, a **Thermodynamic Negentropy Engine (M44)**, persistent CRDT-synced SQLite memory, and a GZip-compressed Web & Pocket HUD.

---

## System Architecture

```text
+-----------------------------------------------------------------------+

|                         USER & SENSOR INTERFACES                      |
|  Web HUD (:8765) | Termux Pocket HUD | Android Overlay (:8766) | CLI  |
|  Show-and-Solve Multimodal Vision & CameraX/Screen Stream Bridge      |
+-----------------------------------+-----------------------------------+
                                    |
                                    v
+-----------------------------------------------------------------------+

|          ORCHESTRATOR, HOMEOSTATIC CORE & NEGENTROPY ENGINE           |
|  Thermal/Battery Shedding | Token Budget Scaling | Causal Safety Veto |
|  M44 Thermodynamic Negentropy Engine & Autonomous Guardrails          |
+-------------------+-------------------------------+-------------------+

                    |                               |
                    v                               v
+-----------------------------------+   +-------------------------------+

|    HYBRID C++11 / PYTHON KERNEL   |   |    PERSISTENT MEMORY & RAG    |
|  auren_ncc_engine.cpp (Brainstem, |   |  ACT-R Episodic SQLite Store  |
|  Thalamus, Claustrum, 4-Voice)    |   |  CRDT Journal & Graph-RAG     |
+-------------------+---------------+   +---------------+---------------+

                    |                                   |
                    +-----------------+-----------------+
                                      |
                                      v
+-----------------------------------------------------------------------+

|                    LOCAL-FIRST INFERENCE & SANDBOX                    |
|  Ollama 127.0.0.1 (llama3.2:1b / qwen2.5-coder:3b) | BugShield & bwrap|
+-----------------------------------------------------------------------+
```

---

## Mathematical & Cybernetic Formulation — Unified Allostatic Drive ($\Psi$)

AUREN operates as a closed-loop **cybernetic agent** governed by the **Unified Allostatic Drive ($\Psi$)**, unifying **calculus** (continuous leaky integration and thermal/battery derivatives), **cognitive neuroscience** (Yerkes-Dodson neuromodulatory gain and 90-minute ultradian rhythms), and **trigonometry** (orthogonal thermal damping and oscillatory phase coupling):

### State Variables & Ultradian Frequency
* $B(t) \in [0, 1]$: Normalized battery reserve, with discharge rate $\dot{B} = \frac{dB}{dt}$
* $T(t) \in [0, 1]$: Normalized thermal load, with heating velocity $\dot{T} = \frac{dT}{dt}$
* $\omega = \frac{2\pi}{5400}$: Ultradian angular frequency (90-minute Basic Rest-Activity Cycle in seconds)

### Core Equations

1. **Adenosine Fatigue Integral (Leaky Integration):**
   $$F(t) = \int_0^t e^{-\lambda(t-\tau)}\left[(1 - B(\tau))^2 + \max(0, \dot{T}(\tau))\right] d\tau$$

2. **Yerkes-Dodson Neuromodulatory Gain (Dopamine / Norepinephrine):**
   $$G(A) = A \cdot e^{1-A}, \qquad A(t) = \mathrm{clip}\left(0.65 + 0.35\sin\left(\omega t - \frac{\pi}{2}\right) + \gamma\max(0, -\dot{B}(t)),\ 0.05,\ 1.85\right)$$

3. **Unified Allostatic Drive ($\Psi$ — Thermal-Quadrature Coupled):**
   $$\Psi(t) = \big(G(A) + \beta C(t)\big)\cos\left(\frac{\pi}{2}T(t)\right) - \alpha F(t)$$

### Cybernetic Operating Regimes
* **High Drive ($\Psi > 0.45$ — `nominal_explore`):** Peak Yerkes-Dodson arousal, cool thermals ($\cos(\frac{\pi}{2}T(t)) \to 1$), and low adenosine fatigue enable full multi-step reasoning and exploration.
* **Allostatic Preemption ($\Psi \le 0.45$):** Rising thermal velocity $\dot{T}$ or accumulated adenosine debt $F(t)$ smoothly attenuates $\Psi(t)$, triggering token-budget scaling, compute shedding, and homeostatic recovery.

---

## Milestone 44: Thermodynamic Negentropy Engine & Autonomous Guardrails

Milestone 44 (`v0.44.0`) introduces formal information-thermodynamic tracking and hard autonomous safety containment across all reasoning and execution loops:

* **Thermodynamic Negentropy Engine:** Quantifies epistemic order vs. Shannon state entropy ($H(S)$) across active memory graphs, workspace ASTs, and context windows. Tracks free-energy minimization ($\Delta F = \Delta U - T\Delta S_{\text{info}}$) to prune redundant context, compact noisy telemetry, and prioritize high-signal knowledge synthesis per joule of battery/thermal expenditure.
* **Landauer-Aware Compute Budgeting:** Pairs physical thermal/battery telemetry from `HT-Core` with information-theoretic gain per token, halting speculative rollouts when marginal negentropy gain falls below energetic cost.
* **Autonomous Guardrails:** Hard, non-bypassable execution invariants enforcing:
  * **Cryptographic & Merkle Integrity:** Rejects unverified self-modifications or unsigned state transitions before execution.
  * **Causal & Physical Veto Envelope:** Blocks actuator commands, external network calls, or destructive filesystem mutations when thermal velocity, entropy drift, or policy boundaries breach safety thresholds.
  * **Zero-Trust Sandbox Containment:** Isolates experimental code synthesis and verification inside time- and resource-bounded `bubblewrap` / `prlimit` sandboxes.

---

## Show-and-Solve Multimodal Bridge

The **Show-and-Solve Bridge** connects live visual context directly to AUREN's local reasoning, AST self-model, and verification pipeline:

* **Unified Visual Ingestion:** Accepts desktop screenshots, terminal captures, hardware schematics, or live Android CameraX frames over the local Web HUD (`:8765`) and ADB WebSocket bridge (`:8766`).
* **Grounded Diagnosis & Synthesis:** Extracts visual state, stack traces, UI layouts, or physical circuit/sensor anomalies and cross-references them against the local Graph-RAG workspace index and ACT-R episodic memory.
* **Sandboxed Verification Loop:** Automatically drafts candidate fixes, mathematical checks, or diagnostic scripts, runs them inside the isolated verification sandbox (`verify`), and presents provenance-backed solutions with step-by-step telemetry.

---

## Key Capabilities & Subsystems

* **Local-First Inference (`127.0.0.1` Default):** Routes text generation and embeddings (`nomic-embed-text`) through local **Ollama** (`llama3.2:1b` fast routing vs. `qwen2.5-coder:3b` logic/code routing) with automatic retrieval-only fallback when offline. External OpenAI-compatible endpoints remain disabled unless explicitly opted in (`LLM_PROVIDER=openai-compatible`).
* **Homeostatic & Teleological Core (`HT-Core`):** Monitors thermal pressure, CPU load, and battery state to dynamically shed compute load, scale token budgets, enforce Causal Do-Calculus safety vetoes, and coordinate peer-to-peer LAN UDP swarm offloading.
* **Hybrid C++11 + Python Telemetry Kernel (`auren_ncc_engine.cpp`):** Native C++11 brainstem arousal, thalamic signal gating, claustrum network synchronization, and 4-voice internal council deliberation compiled via `make`.
* **Persistent Multi-Store Memory, CRDT Sync & Dream Consolidation:**
  * **ACT-R Cognitive Memory (`core/memory_ranker.py`):** Ranks episodic recall by semantic similarity, exponential recency decay, and access frequency.
  * **CRDT Cross-Device Journal & Dream Consolidator (`core/m41_crdt_journal_sync.py`, `core/m41_dream_consolidator.py`):** Conflict-free replicated continuity journaling across workstation and mobile nodes with offline episodic consolidation and 24/7 boot daemons.
  * **Hybrid Graph-RAG & Workspace Indexer (`core/neural_rag.py`, `core/workspace_indexer.py`):** Indexes `.pdf`, `.docx`, `.csv`, `.md`, `.py`, `.json`, and `.sh` files with source citations.
* **Cross-Platform HUDs & Android Overlay (`web_hud.py`, `termux_hud.py`, `android_overlay/`):**
  * **Workstation & Pocket Web HUD (`http://127.0.0.1:8765`):** Interactive 3D WebGL avatar popup (`/avatar-popup`), epistemic source reports (`explain-last`), 2D spatial digital twin canvas, and `/phone-pad` touch controller.
  * **Native Kotlin Android Overlay (`v13.2.0`):** Floating foreground overlay (`AurenOverlayService`) streaming 50 Hz IMU data, CameraX frames, and TTS/STT over USB/ADB WebSockets (`ws://127.0.0.1:8766`).
* **Zero-Bug Shield & Sandboxed Self-Patching (`core/bug_shield.py`, `core/self_patch_review.py`):** Static AST/secret scanner, Merkle-verified rollback, Linux `bubblewrap` + `prlimit` isolated diff testing, and interactive SHA-256 Git commit/push approval hooks (`.githooks/`).

---

## Repository Structure

```text
a1b2c3/
├── auren_unified.py          # Main workstation orchestrator, CLI & HTTP server
├── auren_ncc_engine.cpp      # Native C++11 NCC telemetry & SQLite associative memory engine
├── termux_hud.py             # Standalone Android Termux Pocket HUD & Hive router
├── agent.py                  # DevSecOps workspace scanner & auto-healer CLI
├── core/                     # Cognitive, homeostatic, M41–M44, memory, safety & bridge modules
├── android_overlay/          # Native Kotlin Android floating overlay app (v13.2.0)
├── benchmarks/               # Reproducible HT-Core thermal & token-budget benchmarks
├── scripts/                  # Setup, continuity daemons, ESP32 bridge, BugShield & Git hook installers
├── tests/                    # Automated Python & C++11 unit/integration test suite
└── Makefile                  # C++11 compilation & release verification gate
```

---

## Quickstart

### 1. Clone the Repository

```bash
git clone https://github.com/ConsciousMissing/a1b2c3.git
cd a1b2c3
```

### 2. macOS Workstation Setup
Requires **macOS 13+**, **Python 3.10+**, and **Ollama**:

```bash
# Pull default local specialist models
ollama pull llama3.2:1b
ollama pull qwen2.5-coder:3b

# Install dependencies, compile C++11 engine, and configure Git approval hooks
./setup_macos_app.sh

# Launch interactive CLI or Web HUD server (http://127.0.0.1:8765)
.venv/bin/python -u auren_unified.py --server --no-voice --no-vision
```

### 3. Android (Termux) Pocket HUD
Run directly on Android via Termux without cloud dependencies:

```bash
python termux_hud.py
# Open http://127.0.0.1:8765 in your mobile browser (or /phone-pad, /m28-discover, /hologram)
```

### 4. Mac + Android USB/ADB Floating Overlay
Forward ports `8765` and `8766` from a Mac host to an authorized Android device over USB:

```bash
bash scripts/setup_android_overlay_macos.sh
```

---

## Essential CLI & HUD Commands

| Command | Description |
| :--- | :--- |
| `hud` / `popup` | Launch the local Web HUD (`8765`) or floating 3D avatar popup (`/avatar-popup`) |
| `index-dir <path>` | Index local documents (`.pdf`, `.docx`, `.csv`, `.md`, `.py`) into ACT-R & Graph-RAG |
| `recall QUERY` | Retrieve memories ranked by semantic similarity, recency decay, and frequency |
| `explain-last` | Inspect provenance, memory hits, attention focus, and limitations of the last answer |
| `verify <py_code>` | Execute and verify Python code in an isolated, time-bounded subprocess |
| `study-self` / `self-code` | Build or search a non-executing, SHA-256-indexed AST inventory of local source files |
| `self-patch list\|show\|test\|apply` | Review, sandbox-test (`bwrap`), and explicitly apply candidate patches |
| `ht-telemetry` | Display live HT-Core free energy, negentropy metrics, thermal pressure, and Merkle root |
| `bridges` / `scan-peers` | Check hardware bridge status (including Show-and-Solve) and discover LAN swarm peers |
| `veto-status` / `guard-check` | Inspect active M44 autonomous guardrail state and causal risk-veto decisions |

---

See [`TERMS_OF_USE.md`](TERMS_OF_USE.md) and [`LICENSE`](LICENSE) for full governance and zero-liability terms.
