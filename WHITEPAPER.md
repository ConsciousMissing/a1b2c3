# AUREN: A Unified Cognitive and Homeostatic Runtime for Edge Systems

> **Release Baseline:** `v0.44.0` (Milestones 1–44 — M44 Thermodynamic Negentropy Engine, Autonomous Guardrails & Show-and-Solve)
**Architectural Methodology, Cryptographic Verification, and Allostatic Control**

**Author:** Brandon Mark Wilson (`ConsciousMissing`)  
*Software Engineering Student & Founder, Cybernetic Agent Auren*  
**Build Scope:** Milestones 1-35 + Edge Hardware Bridges | 100% Local-First

---

## Abstract
Most autonomous agent frameworks depend on cloud inference, which creates latency bottlenecks, privacy leaks, and single points of failure on edge hardware. AUREN removes cloud dependencies by running a 100% local-first runtime built around biological homeostasis. Developed across 35 milestones, the system pairs a custom Allostatic Wave Kernel (Psi) with peer-to-peer LAN swarm offloading, Abstract Syntax Tree (AST) sandboxing, and offline Low-Rank Adaptation (LoRA) memory consolidation. Testing on mobile ARM Linux hardware confirms stable execution, dynamic motor and sensor budgeting, and safe local self-modification without external network access.

---

## 1. Problem & Core Thesis
Standard software agents run on static polling loops that ignore hardware state. On mobile or embedded robotics boards, unthrottled model inference causes thermal throttling, rapid battery drain, and Simultaneous Localization and Mapping (SLAM) frame drops. Hard rate-limits prevent crashes but degrade real-time reasoning.

**Thesis:** Autonomous edge software stays stable under heavy load when scheduling is modeled as a continuous allostatic control loop instead of a static task queue. By tracking the rate of change in system stress before hardware limits hit, the runtime can balance reasoning depth, physical actuator budgets, and local network offloading.

---

## 2. System Architecture & Methodology

### 2.1 Allostatic Wave Kernel (Psi)
Instead of relying on fixed CPU percentage thresholds, AUREN manages execution through a continuous controller inside `core/bridges/custom_formula.py`. The kernel combines periodic trigonometric phase functions with differential calculus and allostatic load models. By computing the first and second derivatives of execution latency, thermal headroom, and queue depth across harmonic cycles, Psi predicts compute spikes early and scales agent workload smoothly.

### 2.2 Decentralized Swarm Inference (`scan-peers`)
Single-device compute limits restrict local model size. To scale without sending data off-site, AUREN uses zero-configuration LAN peer discovery. Nodes broadcast availability and current Psi headroom across the local subnet. When local stress climbs past target bounds, inference tensors and sub-tasks split across trusted nearby devices, keeping response times low while staying completely offline.

### 2.3 Robotics Telemetry & Edge Bridges
Physical agents require tight coordination between high-level planning and low-level motor control. Hardware abstraction `bridges` link the Psi kernel directly to sensor pipelines and actuator controllers. During high-speed movement or heavy inference bursts, the runtime lowers SLAM frame rates (FPS) and adjusts motor power budgets so cognitive load never destabilizes physical control.

### 2.4 Cryptographic Self-Evolution: AST & Merkle Sandbox
Letting an agent rewrite its own code risks infinite loops or broken states. AUREN enforces deterministic safety gates before any mutation runs. Proposed edits are parsed into Abstract Syntax Trees (AST) to block restricted system calls and unbounded loops, then hashed into a sequential Merkle tree. An immutable watchdog verifies every state transition against known-good cryptographic roots and rolls back to the previous verified leaf if structural rules fail or Psi drift spikes.

### 2.5 AC Sleep Consolidation (`./bridges_ctl.sh`)
Updating model weights during active execution slows down inference and causes catastrophic forgetting. Modeled after mammalian sleep cycles, AUREN separates active runtime execution from memory consolidation. Controlled via `./bridges_ctl.sh`, the runtime waits for idle and charging states to trigger offline consolidation. It replays episodic logs, filters high-value patterns, and exports compact LoRA weight deltas so the agent learns overnight without cloud fine-tuning.

---

## 3. Verification & Hardware Proof
AUREN was deployed and tested directly on constrained mobile ARM hardware (Termux/Linux) with zero cloud fallback.

* **Live Telemetry & `/psi-wave` Visualizer:** `termux_hud.py` runs a local HTTP/WebSocket server on `localhost:8765`. During execution, the Pocket HUD plots real-time Psi wave oscillations alongside SLAM FPS budgets, LAN peer handshakes, and Merkle watchdog states.
* **Repository Verification Logs:** Full benchmarks, terminal captures, and milestone test outputs are stored in [`DEMO_BRIEF.md`](DEMO_BRIEF.md) and [`docs/demos/`](docs/demos/), documenting end-to-end local stability across Milestones 1 through 35.

---

## 4. Conclusion
AUREN shows that adaptive cybernetic agents do not need cloud data centers to run reliably. Combining differential allostatic control, LAN peer offloading, AST/Merkle sandboxing, and offline LoRA consolidation provides a practical, verifiable runtime for local edge intelligence and autonomous robotics.

---

<sub>**PROPRIETARY & INTELLECTUAL PROPERTY NOTICE:** Copyright (c) 2026 Brandon Mark Wilson (`ConsciousMissing`), Founder of Cybernetic Agent Auren. All rights reserved. This architectural whitepaper, system design, mathematical methodology, and associated repository artifacts constitute original proprietary intellectual property. **No part of this work may be reproduced, distributed, modified, implemented, or used for commercial, academic, or derivative purposes without explicit prior written permission from Brandon Mark Wilson, proper authorial attribution, and an executed licensing or compensation agreement.**</sub>
