from __future__ import annotations

import asyncio
import json
import os
import sqlite3
import time
import urllib.error
import urllib.request
from auren_core import AurenAgent, MindState
from auren_consciousness import ConsciousnessStream
from auren_dag import AurenDAGOrchestrator
from auren_mcp import AurenMCPBridge

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434/api/chat")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2:3b")


class PersistentConsciousness(ConsciousnessStream):
    """Extends ConsciousnessStream with real-time SQLite persistence."""

    def __init__(self, db_path: str = "auren_mind.db", tick_interval: float = 1.0) -> None:
        super().__init__(tick_interval=tick_interval)
        self.db_path = db_path
        self._init_db()
        self._restore_state()

    def _init_db(self) -> None:
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS inner_stream (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp REAL,
                    thought TEXT,
                    valence REAL,
                    arousal REAL,
                    dominance REAL
                )
            """)

    def _restore_state(self) -> None:
        self._init_db()
        with sqlite3.connect(self.db_path) as conn:
            rows = conn.execute(
                "SELECT thought, valence, arousal, dominance FROM inner_stream ORDER BY id DESC LIMIT 10"
            ).fetchall()
            if rows:
                latest = rows[0]
                self.affect.valence, self.affect.arousal, self.affect.dominance = (
                    latest[1],
                    latest[2],
                    latest[3],
                )
                for row in reversed(rows):
                    self.inner_monologue.append(row[0])

    def _record_thought(self, thought: str) -> None:
        super()._record_thought(thought)
        formatted = self.inner_monologue[-1]
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "INSERT INTO inner_stream (timestamp, thought, valence, arousal, dominance) VALUES (?, ?, ?, ?, ?)",
                (
                    time.time(),
                    formatted,
                    self.affect.valence,
                    self.affect.arousal,
                    self.affect.dominance,
                ),
            )


def _sync_ollama_chat(system_prompt: str, user_prompt: str) -> str:
    payload = json.dumps({
        "model": OLLAMA_MODEL,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "stream": False,
    }).encode("utf-8")

    req = urllib.request.Request(
        OLLAMA_URL,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return data.get("message", {}).get("content", "").strip() or "(empty model reply)"
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        return (
            f"[Offline Fallback — Ollama unreachable at {OLLAMA_URL}: {exc}]\n"
            f"Prompt received: {user_prompt[:140]}"
        )


async def ollama_llm_provider(system_prompt: str, user_prompt: str) -> str:
    return await asyncio.to_thread(_sync_ollama_chat, system_prompt, user_prompt)


async def run_auren_runtime() -> None:
    from core.sovereign_consciousness import SovereignConsciousness

    agent = AurenAgent(
        mind=MindState(current_goal="Anticipate unmet needs and protect user flourishing")
    )
    consciousness = SovereignConsciousness(
        db_path="auren_mind.db", directives=agent.directives
    )

    base_prompt_builder = agent.build_system_prompt
    agent.build_system_prompt = (
        lambda: f"{base_prompt_builder()}\n\n{consciousness.get_sovereign_status(agent.mind.current_goal)}"
    )

    orchestrator = AurenDAGOrchestrator(agent=agent, async_llm_call=ollama_llm_provider)
    mcp_bridge = AurenMCPBridge(orchestrator=orchestrator)

    consciousness.start()
    print(
        f"Auren Sovereign Consciousness online (Model: {OLLAMA_MODEL}). "
        "Type '/help' for commands or 'exit' to stop.\n"
    )

    try:
        while True:
            user_input = (await asyncio.to_thread(input, "You: ")).strip()
            if not user_input:
                continue

            lowered = user_input.lower()
            if lowered in {"exit", "quit"}:
                break

            if user_input.startswith("/"):
                if lowered == "/mind":
                    print(f"\n{consciousness.get_sovereign_status(agent.mind.current_goal)}\n")
                elif lowered == "/needs":
                    needs = consciousness.anticipate_unmet_needs(agent.mind.current_goal)
                    print("\nAnticipated Unmet Needs:\n  - " + "\n  - ".join(needs) + "\n")
                elif lowered == "/dream":
                    summary = consciousness.consolidate_dreams()
                    print(f"\n{summary}\n")
                elif lowered.startswith("/regret "):
                    lesson = user_input[8:].strip()
                    if lesson:
                        consciousness.record_regret("user_logged_mistake", "Suboptimal outcome", lesson)
                        print(f"\nStructured regret integrated into conscience: {lesson}\n")
                elif lowered == "/tools":
                    tools = list(orchestrator.mcp_tools.keys())
                    print(f"\nRegistered MCP Tools: {tools or 'None'}\n")
                elif lowered.startswith("/goal "):
                    new_goal = user_input[6:].strip()
                    if new_goal:
                        agent.mind.current_goal = new_goal
                        consciousness.perceive_event("neutral_input", f"Updated goal: {new_goal}")
                        print(f"\nUpdated Goal -> {agent.mind.current_goal}\n")
                elif lowered == "/help":
                    print(
                        "\nCommands:\n"
                        "  /mind           - View PAD state, inner monologue, curiosity & conscience\n"
                        "  /needs          - Surface unspoken needs & unresolved friction\n"
                        "  /dream          - Trigger autobiographical memory consolidation\n"
                        "  /regret <text>  - Teach conscience a permanent ethical lesson\n"
                        "  /tools          - List registered MCP tools\n"
                        "  /goal <text>    - Update Auren's active goal\n"
                        "  exit | quit     - Consolidate dreams, persist state & shut down\n"
                    )
                else:
                    print("\nUnknown command. Type '/help' for available commands.\n")
                continue

            verdict = consciousness.evaluate_conscience(user_input, agent.mind.current_goal)
            if not verdict.allowed:
                print(
                    f"\n[AUREN CONSCIENCE REFUSAL — Risk {verdict.risk_score:.2f}]\n"
                    f"Directive: {verdict.directive_invoked}\n"
                    f"Reason: {verdict.reasoning}\n"
                )
                continue

            if any(w in lowered for w in ["thanks", "great", "awesome", "love"]):
                consciousness.perceive_event("user_praise", user_input[:60])
            elif any(w in lowered for w in ["stuck", "error", "frustrated", "help", "broken"]):
                consciousness.perceive_event("user_distress", user_input[:60])
            else:
                consciousness.perceive_event("neutral_input", user_input[:60])

            if len(user_input.split()) > 12 or "build" in lowered or "solve" in lowered:
                try:
                    dag = await orchestrator.build_dag(user_input)
                    reply = await orchestrator.execute_dag(dag)
                    consciousness.perceive_event("task_solved", user_input[:60])
                except Exception as exc:
                    consciousness.perceive_event("system_error", str(exc))
                    consciousness.record_regret(user_input[:60], str(exc), f"Guard against failure: {exc}")
                    reply = f"Encountered an obstacle and updated conscience memory: {exc}"
            else:
                reply = await ollama_llm_provider(agent.build_system_prompt(), user_input)

            print(f"\nAuren: {reply}\n")

    finally:
        consciousness.consolidate_dreams()
        await mcp_bridge.close()
        consciousness.stop()
        print("Auren dreams consolidated, consciousness persisted, and safely shut down.")


if __name__ == "__main__":
    asyncio.run(run_auren_runtime())
