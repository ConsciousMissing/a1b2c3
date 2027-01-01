from __future__ import annotations

import asyncio
from dataclasses import dataclass, field
from typing import Any, Awaitable, Callable, Dict, List, Tuple
from auren_core import AurenAgent

@dataclass
class DAGNode:
    id: str
    task: str
    depends_on: List[str] = field(default_factory=list)

class AurenDAGOrchestrator:
    """Dependency-aware async DAG task planner and executor with MCP tool registry."""

    def __init__(
        self,
        agent: AurenAgent,
        async_llm_call: Callable[[str, str], Awaitable[str]],
    ) -> None:
        self.agent = agent
        self.async_llm_call = async_llm_call
        self.mcp_tools: Dict[str, Callable[..., Awaitable[str]]] = {}

    def register_mcp_tool(
        self, name: str, handler: Callable[..., Awaitable[str]]
    ) -> None:
        self.mcp_tools[name] = handler

    async def call_mcp_tool(self, name: str, **kwargs: Any) -> str:
        if name not in self.mcp_tools:
            raise KeyError(f"MCP tool '{name}' is not registered.")
        return await self.mcp_tools[name](**kwargs)

    async def build_dag(self, goal: str) -> List[DAGNode]:
        clean_goal = goal.strip()
        return [
            DAGNode(id="analyze", task=f"Decompose requirements for: {clean_goal}"),
            DAGNode(
                id="execute",
                task=f"Draft solution for: {clean_goal}",
                depends_on=["analyze"],
            ),
            DAGNode(
                id="verify",
                task=f"Verify and refine solution for: {clean_goal}",
                depends_on=["execute"],
            ),
        ]

    async def execute_dag(self, nodes: List[DAGNode]) -> str:
        if not nodes:
            return ""

        results: Dict[str, str] = {}
        pending: Dict[str, DAGNode] = {node.id: node for node in nodes}
        known_ids = set(pending.keys())

        for node in nodes:
            missing = [dep for dep in node.depends_on if dep not in known_ids]
            if missing:
                raise ValueError(
                    f"DAG node '{node.id}' references unknown dependencies: {missing}"
                )

        while pending:
            ready = [
                node
                for node in pending.values()
                if all(dep in results for dep in node.depends_on)
            ]
            if not ready:
                raise RuntimeError("Cyclic dependency detected in DAG.")

            async def _run_node(node: DAGNode) -> Tuple[str, str]:
                context = "\n".join(
                    f"[{dep}]: {results[dep]}" for dep in node.depends_on
                )
                prompt = (
                    f"{node.task}\n\nPrior Step Context:\n{context}"
                    if context
                    else node.task
                )
                output = await self.async_llm_call(
                    self.agent.build_system_prompt(), prompt
                )
                return node.id, output

            completed = await asyncio.gather(*(_run_node(node) for node in ready))
            for node_id, output in completed:
                results[node_id] = output
                del pending[node_id]

        return results[nodes[-1].id]
