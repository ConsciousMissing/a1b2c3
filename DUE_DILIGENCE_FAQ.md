# Auren (v0.30.0) — Strategic Target List & Technical Due-Diligence FAQ
**Author & Release Owner:** Mark Brandon Wilson (`@ConsciousMissing` | `consciousmissin@gmail.com`)  
**Date:** December 29, 2026 | **Location:** Sacramento / Northern California, USA

---

## Part 1: Priority Outreach Targets

### Track A: Pre-Seed Edge-AI & Robotics Venture Firms (Northern California)
* **Mana Ventures (South San Francisco, CA):** $10K–$250K pre-seed checks into deep tech, frontier AI, robotics, autonomy, and AI compute infrastructure.
* **Bee Partners (San Francisco, CA):** Pre-seed/seed specialist ($150K–$2M, ~$750K sweet spot) backing robotics, IoT, and deep technical founders.
* **Grep Ventures (San Mateo, CA):** $250K–$2M early-stage checks in robotics and automation running on reliable, commodity hardware.
* **Toyota Ventures (San Francisco, CA):** Early-stage venture arm focused on frontier AI, robotics, edge computing, and mobility ($500K–$10M).
* **Gradient Ventures / AIX Ventures / TSVC (Bay Area):** Active pre-seed AI infrastructure investors ($100K–$5M).

### Track B: Strategic IP Acquirers & OEM Licensing Targets (Edge Hardware & SoCs)
* **SiMa.ai (San Jose, CA):** Machine-learning SoC vendor competing on edge power/thermal efficiency where `auren-allostatic-guard` (`36.0%` token/compute reduction) solves developer thermal-throttling bottlenecks.
* **Kneron / MemryX / Syntiant / Ambiq:** Low-power edge-AI chipmakers looking for lightweight, hardware-aware runtime middleware.
* **Synaptics (San Jose, CA) & Microchip Technology:** Embedded/IoT processor leaders actively integrating or acquiring edge-AI software stacks.

### Track C: Google Cloud & Ecosystem Programs (For `auren-guard`)
* **Google for Startups Cloud Program (AI Track):** Up to $2,000 in initial credits for pre-funded startups and up to $350,000 over two years (including Gemini/Gemma and Workspace) post-funding.
* **Google Cloud ISV Startup Springboard / Marketplace:** Co-sell channel for early-stage AI and cybersecurity tools (`auren-guard` OAuth Trust & Safety pre-flight scanning).

---

## Part 2: Technical & Commercial Due-Diligence Q&A

### Q1: "Isn't this just a wrapper around Ollama with fancy neuroscience names?"
**Answer:** No. Ollama is strictly the local model runner. Auren’s core IP is the deterministic C++11 brainstem tick engine (`auren_ncc_engine.cpp`) and the Python Active Inference control kernel (`HT-Core`) sitting above it. Standard LLM runners will overheat a mobile device or drain a robot’s battery until the OS kills the process. Auren reads live `/sys/class/thermal`, CPU load, and battery telemetry to dynamically downshift models, cap token budgets (**36.0% compute reduction**), veto heavy background tasks with **100.0% accuracy** under thermal stress, and offload workloads over a zero-server UDP swarm mesh (`UDP :8767`).

### Q2: "How safe is 'self-patching' code? Couldn't the AI brick the device?"
**Answer:** Candidate patches never touch the live runtime directly. Every proposed diff executes inside an isolated sandbox (`bwrap` + `prlimit` on Linux, isolated temporary directories on Termux) and is gated behind a SHA-256 Merkle state root. If syntax checks, security audits, or regression tests fail, the system rolls back atomically in **~4.6 to 6.1 milliseconds**.

### Q3: "Why are there two distinct capabilities in one repo (`HT-Core` and `auren-guard`)?"
**Answer:** Both emerged from the same operational requirement: building an autonomous local agent that cannot leak credentials or crash its host hardware. They are cleanly decoupled into two standalone, zero-dependency packages—`packages/auren-allostatic-guard/` for edge hardware resource control, and `auren-guard` (CLI + GitHub Action) for pre-commit/CI Google OAuth and secret protection—so enterprise teams or OEMs can adopt either module independently.

### Q4: "What is your IP ownership status? Is any restrictive open-source code mixed in?"
**Answer:** The core architecture (`M1–M30`) is authored by Mark Brandon Wilson under a source-available license permitting non-commercial evaluation while reserving commercial, OEM, and redistribution rights. Prior to closing any commercial license or IP acquisition, we provide a full third-party dependency manifest confirming clean separation from open-weight models (`Llama 3.2`, `Qwen 2.5 Coder`, `Nomic Embed`) and local runtimes.

### Q5: "What are the immediate next milestones with capital or a strategic partner?"
**Answer:** Core R&D and unit/benchmark verification (`v0.30.0`) are complete. Resources go directly toward: (1) multi-device hardware-in-the-loop endurance trials across ARM/robotics boards, (2) 2–3 scoped design-partner pilots with edge-hardware or DevSecOps teams, and (3) commercial packaging and compliance certification.
