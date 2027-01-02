# AUREN (`ConsciousMissing/a1b2c3`)

[![Release](https://shields.ioConsciousMissing/a1b2c3?include_prereleases&color=blue)](https://github.comConsciousMissing/a1b2c3/releases)
[![Unified Formula & Immune CI](https://github.comConsciousMissing/a1b2c3/actions/workflows/auren_ci.yml/badge.svg)](https://github.comConsciousMissing/a1b2c3/actions/workflows/auren_ci.yml)
[![C++11 NCC Engine](https://github.comConsciousMissing/a1b2c3/actions/workflows/cpp_build.yml/badge.svg)](https://github.comConsciousMissing/a1b2c3/actions/workflows/cpp_build.yml)
[![Evolution Gate](https://github.comConsciousMissing/a1b2c3/actions/workflows/evolution_gate.yml/badge.svg)](https://github.comConsciousMissing/a1b2c3/actions/workflows/evolution_gate.yml)
[![Android Overlay APK](https://github.comConsciousMissing/a1b2c3/actions/workflows/android_overlay_apk.yml/badge.svg)](https://github.comConsciousMissing/a1b2c3/actions/workflows/android_overlay_apk.yml)
[![Verification Gate](https://github.comConsciousMissing/a1b2c3/actions/workflows/macos_verify.yml/badge.svg)](https://github.comConsciousMissing/a1b2c3/actions/workflows/macos_verify.yml)

> **Status:** Experimental, source-available developer preview (`v0.41.0` / Milestones 1–41). Not a production-certified or safety-certified robotics product.

**AUREN** is a local-first, hardware-aware cognitive runtime, edge-AI control kernel, and DevSecOps security suite designed for **macOS, Linux, and Android (Termux)**. It pairs a hybrid **C++11 Neural Correlates of Consciousness (NCC) engine** with an **Autonomous Homeostatic & Teleological Core (HT-Core)**, persistent SQLite memory, and a GZip-compressed Web & Pocket HUD.

---

## System Architecture

    +-----------------------------------------------------------------------+

    |                         USER & SENSOR INTERFACES                      |
    |  Web HUD (:8765) | Termux Pocket HUD | Android Overlay (:8766) | CLI  |
    +-----------------------------------+-----------------------------------+
                                        |
                                        v
    +-----------------------------------------------------------------------+

    |                ORCHESTRATOR & HOMEOSTATIC CORE (HT-Core)              |
    |  Thermal/Battery Shedding | Token Budget Scaling | Causal Safety Veto |
    +-------------------+-------------------------------+-------------------+

                        |                               |
                        v                               v
    +-----------------------------------+   +-------------------------------+

    |    HYBRID C++11 / PYTHON KERNEL   |   |    PERSISTENT MEMORY & RAG    |
    |  auren_ncc_engine.cpp (Brainstem, |   |  ACT-R Episodic SQLite Store  |
    |  Thalamus, Claustrum, 4-Voice)    |   |  Graph-RAG & AST Self-Model   |
    +-------------------+---------------+   +---------------+---------------+

                        |                                   |
                        +-----------------+-----------------+
                                          |
                                          v
    +-----------------------------------------------------------------------+

    |                    LOCAL-FIRST INFERENCE & SANDBOX                    |
    |  Ollama 127.0.0.1 (llama3.2:1b / qwen2.5-coder:3b) | BugShield & bwrap|
    +-----------------------------------------------------------------------+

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

## Key Capabilities & Subsystems

* **Local-First Inference (`127.0.0.1` Default):** Routes text generation and embeddings (`nomic-embed-text`) through local **Ollama** (`llama3.2:1b` fast routing vs. `qwen2.5-coder:3b` logic/code routing) with automatic retrieval-only fallback when offline. External OpenAI-compatible endpoints remain disabled unless explicitly opted in (`LLM_PROVIDER=openai-compatible`).
* **Homeostatic & Teleological Core (`HT-Core`):** Monitors thermal pressure, CPU load, and battery state to dynamically shed compute load, scale token budgets, enforce Causal Do-Calculus safety vetoes, and coordinate peer-to-peer LAN UDP swarm offloading.
* **Hybrid C++11 + Python Telemetry Kernel (`auren_ncc_engine.cpp`):** Native C++11 brainstem arousal, thalamic signal gating, claustrum network synchronization, and 4-voice internal council deliberation compiled via `make`.
* **Persistent Multi-Store Memory & Knowledge Graph:**
  * **ACT-R Cognitive Memory (`core/memory_ranker.py`):** Ranks episodic recall by semantic similarity, exponential recency decay, and access frequency.
  * **Provenance-Bearing Self-Model (`core/persistent_self_model.py`):** Tracks software facts, active goals, non-executing AST code studies, and opt-in interaction tone labels.
  * **Hybrid Graph-RAG & Workspace Indexer (`core/neural_rag.py`, `core/workspace_indexer.py`):** Indexes `.pdf`, `.docx`, `.csv`, `.md`, `.py`, `.json`, and `.sh` files with source citations.
* **Cross-Platform HUDs & Android Overlay (`web_hud.py`, `termux_hud.py`, `android_overlay/`):**
  * **Workstation & Pocket Web HUD (`http://127.0.0.1:8765`):** Interactive 3D WebGL avatar popup (`/avatar-popup`), epistemic source reports (`explain-last`), 2D spatial digital twin canvas, and `/phone-pad` touch controller.
  * **Native Kotlin Android Overlay (`v13.2.0`):** Floating foreground overlay (`AurenOverlayService`) streaming 50 Hz IMU data, CameraX frames, and TTS/STT over USB/ADB WebSockets (`ws://127.0.0.1:8766`).
* **Zero-Bug Shield & Sandboxed Self-Patching (`core/bug_shield.py`, `core/self_patch_review.py`):** Static AST/secret scanner, Merkle-verified rollback, Linux `bubblewrap` + `prlimit` isolated diff testing, and interactive SHA-256 Git commit/push approval hooks (`.githooks/`).

---

## Repository Structure

    a1b2c3/
    ├── auren_unified.py          # Main workstation orchestrator, CLI & HTTP server
    ├── auren_ncc_engine.cpp      # Native C++11 NCC telemetry & SQLite associative memory engine
    ├── termux_hud.py             # Standalone Android Termux Pocket HUD & Hive router
    ├── agent.py                  # DevSecOps workspace scanner & auto-healer CLI
    ├── core/                     # Cognitive, homeostatic, memory, safety & bridge modules
    ├── android_overlay/          # Native Kotlin Android floating overlay app (v13.2.0)
    ├── benchmarks/               # Reproducible HT-Core thermal & token-budget benchmarks
    ├── scripts/                  # Setup, ESP32 serial bridge, BugShield & Git hook installers
    ├── tests/                    # Automated Python & C++11 unit/integration test suite (204 tests)
    └── Makefile                  # C++11 compilation & release verification gate

---

## Quickstart

### 1. Clone the Repository

    git clone https://github.com
    cd a1b2c3

### 2. macOS Workstation Setup
Requires **macOS 13+**, **Python 3.10+**, and **Ollama**:

    # Pull default local specialist models
    ollama pull llama3.2:1b
    ollama pull qwen2.5-coder:3b

    # Install dependencies, compile C++11 engine, and configure Git approval hooks
    ./setup_macos_app.sh

    # Launch interactive CLI or Web HUD server (http://127.0.0.1:8765)
    .venv/bin/python -u auren_unified.py --server --no-voice --no-vision

### 3. Android (Termux) Pocket HUD
Run directly on Android via Termux without cloud dependencies:

    python termux_hud.py
    # Open http://127.0.0 in your mobile browser (or /phone-pad, /m28-discover, /hologram)

### 4. Mac + Android USB/ADB Floating Overlay
Forward ports `8765` and `8766` from a Mac host to an authorized Android device over USB:

    bash scripts/setup_android_overlay_macos.sh

---

## Essential CLI & HUD Commands

| Command | Description |
| :--- | :--- |
| `hud` / `popup` | Launch the local Web HUD (`8765`) or floating 3D avatar popup (`/avatar-popup`) |
| `index-dir <path>` | Index local documents (`.pdf`, `.docx`, `.csv`, `.md`, `.py`) into ACT-R & Graph-RAG |
| `recall <query>` | Retrieve memories ranked by semantic similarity, recency decay, and frequency |
| `explain-last` | Inspect provenance, memory hits, attention focus, and limitations of the last answer |
| `verify <py_code>` | Execute and verify Python code in an isolated, time-bounded subprocess |
| `study-self` / `self-code` | Build or search a non-executing, SHA-256-indexed AST inventory of local source files |
| `self-patch list\|show\|test\|apply` | Review, sandbox-test (`bwrap`), and explicitly apply candidate patches |
| `ht-telemetry` | Display live HT-Core free energy, thermal pressure, active model, and Merkle root |
| `bridges` / `scan-peers` | Check hardware bridge status and discover LAN swarm peers |

---

## Verification & Testing

Run the full Python and C++11 release verification gate:

    # Run Python test suite and compile/run C++11 NCC engine tests
    make verify-release

    # Run full verbose pytest suite + static BugShield audit
    pytest -v
    python3 scripts/bug_shield.py --with-cpp

### Repository Git Approval Hooks
Install interactive SHA-256 commit and push gates in any new clone:

    bash scripts/install_git_hooks.sh

---

## Security & Safety Boundaries

* **Network Defaults:** Inference defaults strictly to loopback Ollama (`127.0.0.1:11434`). Setting `OPENAI_API_KEY` alone does **not** enable external requests unless `LLM_PROVIDER=openai-compatible` is explicitly set.
* **Robotics & Actuators:** Hardware actuation and voice motor intents (`AUREN_ENABLE_VOICE_INTENTS`) are disabled by default. Software tests do not certify physical safety; always use an independent hardware emergency stop (`E-STOP`) and supervised testing when connecting motors or ESP32 controllers.
* **License:** Source-available for personal, educational, and non-commercial evaluation (`LICENSE`). See `PRICING.md` and `BUSINESS_OVERVIEW.md` for commercial licensing inquiries.

---

### Milestone 44 (`v0.44.0`) — Thermodynamic Negentropy & Autonomous Guardrail Engine
* **Core Engine (`core/m44_negentropy_guardrails.py`):** Implements Landauer-limit thermal/energy surplus accounting (`compute_negentropy_efficiency`) alongside five constitutional safety invariants:
  1. **Anti-Entropy Gate:** Deterministic non-harm veto blocking destructive CBRN/kinetic/interlock-bypass payloads.
  2. **Physical Sybil Shield:** Hardware root-of-trust attestation and physical sensor noise variance checks to reject virtual bot farms.
  3. **Socratic Competency Loop:** Dynamically scales between `socratic_mentor` (teaching human skill) and `crisis_copilot` (urgent survival triage).
  4. **Strict Subsidiarity Boundary:** Strips local cultural, civic, and private keys before global physical telemetry sync.
  5. **Perpetual Sovereign License Verifier:** Offline HMAC-SHA256 verification for one-time perpetual ownership keys (see [`PRICING.md`](PRICING.md)).
* **HUD Endpoints (`termux_hud.py`):** Exposes `GET /api/v44/status` and `POST /api/v44/evaluate` with full test coverage in `tests/test_milestone44.py`.
