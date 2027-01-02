> **Release Baseline:** `v0.44.0` (Milestones 1–44 — M44 Thermodynamic Negentropy Engine, Autonomous Guardrails & Show-and-Solve)

# auren-allostatic-guard

Zero-dependency edge runtime middleware for local LLM agents (Ollama, llama.cpp, MLX). Provides:
1. **Allostatic Compute & Model Routing (`AllostaticGuard`):** Probes Linux/Android thermal zones, `/proc/loadavg`, and battery state to compute a unified urgency score (`optimal_expansion`, `throttle_depth`, `survival_conserve`) and dynamically downshift models and `max_tokens`.
2. **SHA-256 Merkle Patch Rollback (`MerklePatchGuard`):** Snapshots target files, validates Python syntax and custom verification hooks, and restores exact pre-patch bytes in `< 5 ms` if any check fails.
