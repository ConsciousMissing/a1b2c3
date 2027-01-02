# AUREN — Commercial & Technical Positioning (`v0.44.0`)

## Executive Summary
**AUREN** is a local-first, hardware-aware cognitive runtime and edge-AI control kernel built for **Android (Termux/Kotlin)**, **macOS**, and **Linux**. Unlike cloud-dependent AI wrappers that fail offline, drain mobile batteries, and lack deterministic hardware safety, AUREN pairs a **C++11/Python telemetry kernel** with the **Unified Allostatic Drive ($\Psi$)** to self-regulate compute, memory, and physical actuation on constrained devices.

---

## Core Value Propositions (Flagship Wedges)

### 1. Thermal-Aware Offline Mobile & Edge AI
* **Problem:** Running LLMs on smartphones or edge SBCs causes rapid thermal throttling, battery collapse, and degraded latency.
* **AUREN Solution:** Routes inference locally (`127.0.0.1` Ollama) and uses $O(1)$ continuous calculus and trigonometry ($\Psi$ drive) to scale token budgets and shed load *before* thermal limits hit—preserving responsiveness with zero cloud data leakage.

### 2. Fail-Closed Edge Robotics & Embodied Control
* **Problem:** Probabilistic LLMs cannot be trusted with direct motor actuation without deterministic safety envelopes.
* **AUREN Solution:** Enforces Causal Do-Calculus safety vetoes, live IMU tilt watchdogs, kinematic clamping, and hardware `E-STOP` overrides ahead of every ROS2/ESP32 command, backed by 201 automated verification tests.

### 3. Verifiable DevSecOps & Self-Auditing Runtime
* **Problem:** Autonomous code-generation agents risk introducing vulnerabilities, secret leaks, or unreviewed repository changes.
* **AUREN Solution:** Integrates static AST/secret scanning (`BugShield`), Merkle-verified state rollback, `bubblewrap` sandboxed patch testing, epistemic source citations (`explain-last`), and interactive SHA-256 Git approval gates.

---

## Target Customers & Licensing Tiers
* **Individual Developers & Researchers:** Source-available evaluation for local-first AI agents, Termux mobile workstations, and robotics prototyping.
* **Edge Hardware & Robotics Teams:** Commercial runtime licensing for air-gapped field devices, autonomous mobile robots (AMRs), and privacy-critical healthcare/industrial assistants.

*(See `PRICING.md` and `LICENSE` for deployment terms.)*
