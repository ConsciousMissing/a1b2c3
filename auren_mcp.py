from __future__ import annotations

from contextlib import AsyncExitStack
from typing import Any, Dict, List, Optional
from auren_dag import AurenDAGOrchestrator

try:
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client
    MCP_AVAILABLE = True
except ImportError:
    ClientSession = Any  # type: ignore[misc,assignment]
    StdioServerParameters = None  # type: ignore[misc,assignment]
    stdio_client = None  # type: ignore[assignment]
    MCP_AVAILABLE = False


class AurenMCPBridge:
    """Connects external MCP servers and binds their tools into Auren's DAG."""

    def __init__(self, orchestrator: AurenDAGOrchestrator) -> None:
        self.orchestrator = orchestrator
        self.exit_stack = AsyncExitStack()
        self.sessions: Dict[str, Any] = {}

    async def connect_stdio_server(
        self,
        server_name: str,
        command: str,
        args: List[str],
        env: Optional[Dict[str, str]] = None,
    ) -> List[str]:
        """Launches an external MCP server and registers all discovered tools."""
        if not MCP_AVAILABLE:
            raise RuntimeError(
                "The 'mcp' package is not installed. Run: pip install mcp"
            )

        params = StdioServerParameters(command=command, args=args, env=env)
        stdio_transport = await self.exit_stack.enter_async_context(
            stdio_client(params)
        )
        read_stream, write_stream = stdio_transport
        session = await self.exit_stack.enter_async_context(
            ClientSession(read_stream, write_stream)
        )

        await session.initialize()
        self.sessions[server_name] = session

        tools_response = await session.list_tools()
        registered_names: List[str] = []

        for tool in tools_response.tools:
            namespaced_name = f"{server_name}__{tool.name}"

            def make_handler(sess: Any, t_name: str):
                async def _mcp_tool_wrapper(**kwargs: Any) -> str:
                    result = await sess.call_tool(t_name, arguments=kwargs)
                    return "\n".join(
                        block.text for block in result.content if hasattr(block, "text")
                    )
                return _mcp_tool_wrapper

            self.orchestrator.register_mcp_tool(
                namespaced_name, make_handler(session, tool.name)
            )
            registered_names.append(namespaced_name)

        return registered_names

    async def close(self) -> None:
        await self.exit_stack.aclose()
