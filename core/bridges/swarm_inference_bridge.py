import json, urllib.request
from typing import Dict, Any

class SwarmInferenceBridge:
    def __init__(self, swarm_port: int = 8767, local_ollama: str = "http://127.0.0.1:11434"):
        self.swarm_port = swarm_port
        self.local_ollama = local_ollama
        self.peers: Dict[str, str] = {}
        try:
            import pathlib; cfg=pathlib.Path("swarm_peers.json")
            if cfg.exists(): self.peers.update(json.loads(cfg.read_text()).get("peers", {}))
        except Exception: pass

    def register_peer(self, node_id: str, endpoint_url: str) -> None:
        self.peers[node_id] = endpoint_url

    def select_endpoint(self, allostasis_state: str, fallback_model: str = "llama3.2:1b") -> Dict[str, Any]:
        if allostasis_state in ("survival_conserve", "rest_and_offload") and self.peers:
            peer_id, peer_url = next(iter(self.peers.items()))
            return {"mode": "offload", "target": peer_url, "peer_id": peer_id, "model": "qwen2.5-coder:3b"}
        return {"mode": "local", "target": self.local_ollama, "peer_id": "localhost", "model": fallback_model}

    def generate(self, prompt: str, allostasis_state: str) -> str:
        route = self.select_endpoint(allostasis_state)
        payload = json.dumps({"model": route["model"], "prompt": prompt, "stream": False}).encode("utf-8")
        req = urllib.request.Request(f"{route['target']}/api/generate", data=payload, headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                return json.loads(resp.read().decode("utf-8")).get("response", "")
        except Exception as exc:
            return f"[SwarmBridge Fallback Error on {route['mode']}]: {exc}"
