# AUREN: Commercial Business Plan & Ecosystem Strategy
**Author & Release Owner:** Mark Brandon Wilson (`@ConsciousMissing` | `consciousmissin@gmail.com`)  
**Date:** December 29, 2026 | **Release Track:** Developer Preview (`v0.44.0`)

---

## 1. Executive Summary

**Auren** is a unified, local-first AI runtime and DevSecOps security suite spanning **mobile edge devices (Android/Termux)**, **workstations (macOS/Linux)**, and **CI/CD pipelines**. It addresses two high-friction engineering problems through modular, extractable packages:

1. **Identity & OAuth Security (`auren-guard` / Milestone 29):** Developers integrating Google Identity Services (GIS), Firebase Auth, and GCP OAuth 2.0 routinely ship leaked `GOCSPX-` secrets, unverified JWT decoding, missing `aud`/`email_verified` checks, and deprecated implicit flows—causing account takeovers and OAuth verification rejections. `auren-guard` combines deterministic AST/regex guardrails with optional cloud/local LLM reasoning to auto-heal identity flaws before commit or deployment.
2. **Edge-AI Thermal & Compute Survival (`HT-Core` & `auren-allostatic-guard` / Milestone 30):** Unthrottled AI agents overheat and drain battery-constrained edge hardware. Auren's C++11/Python allostatic kernel dynamically adapts model routing, caps token budgets (**36.0% verified token savings**), enforces causal thermal vetoes (**100% accuracy**), and executes sandboxed self-patches with **4.578 ms SHA-256 Merkle rollback**.

**Ecosystem Strategic Fit:** Runs 100% offline/local by default (`127.0.0.1` Ollama) for air-gapped compliance, while offering seamless opt-in integration with **Google Cloud / Vertex AI**, **GitHub Actions**, and **Cloud Workstations** to accelerate OAuth Trust & Safety pre-flight verification.

---

## 2. Plug-and-Play Deployment Models

| Deployment Track | Target User | Setup Time | Architecture |
| :--- | :--- | :--- | :--- |
| **Local CLI & Edge Watchdog** | Mobile (`Termux`) & Indie Builders | `< 60 sec` | Pure Python + C++11 engine with local Ollama fallback, `ht_watch.py` telemetry, & offline AST healer. |
| **GitHub Actions CI/CD** | Software & Security Teams | `2 min` | Drop-in `action.yml` / `.github/workflows/auren-ci.yml` opening auto-healed `auren/fix-*` branches. |
| **Enterprise / Cloud VPC** | Regulated & GCP Orgs | `1-Click` | Air-gapped workstation deployment or opt-in Vertex AI / Cloud Workstations integration. |

---

## 3. Target Commercial Packaging & Pricing Model (Post-Pilot)

> **Commercial Status Note:** Auren is currently in pre-launch developer preview (`v0.44.0`). The tiers below represent the planned post-pilot pricing architecture and are **not yet active public offers**. See [PRICING.md](PRICING.md) for current licensing status.

| Planned Tier | Target Segment | Target Price | Included Capabilities |
| :--- | :--- | :--- | :--- |
| **Community / Edge** | Solo Devs, Students & Researchers | **$0 / mo** *(Non-Commercial)* | Local Ollama runtime, `HT-Core` telemetry, offline AST scanner, Git branch isolation, BYOK support. |
| **Pro Developer** | Professional Engineers | **$19 / seat / mo** *(Planned)* | Commercial workstation license, `--watch` background daemon, PR auto-fix bot, managed patch credits. |
| **Team & OAuth Verify** | SaaS & Mobile Startups | **$99 / mo** *(10 seats, Planned)* | CI/CD merge gates (`auren-guard`), Google OAuth Trust & Safety pre-flight reports, Google Chat/Gmail alerts. |
| **Enterprise & OEM** | Regulated Enterprises & Hardware Vendors | **$1,500+ / mo** *(Custom)* | Air-gapped/private VPC deployment, `auren-allostatic-guard` OEM embedding, custom AST rules, SSO/SAML, SLA. |

---

## 4. Execution Phases & Value Milestones

1. **Phase 1 — Benchmark & Demo Validation (Current):** Publish verified Android/Termux `HT-Core` telemetry (`benchmarks/ht_core_benchmark.py`) and end-to-end `auren-guard` OAuth auto-heal walkthroughs.
2. **Phase 2 — Design Partner Pilots:** Onboard 2–3 opt-in engineering teams (dev teams using Google OAuth + edge/mobile AI builders) to validate onboarding time, defect catch rates, and support costs.
3. **Phase 3 — Commercial Launch & Marketplace Listing:** Complete third-party license audit, publish dual-licensing terms, and list `auren-guard` on GitHub Marketplace alongside PyPI releases.
