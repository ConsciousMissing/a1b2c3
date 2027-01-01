"""Milestone 39: Zero-Trust Attested Mesh & Merkle Cognitive Entanglement."""
from __future__ import annotations

import hashlib
import json
from typing import Any, Dict, Mapping

class AttestedCognitiveMesh:
    """Verifies peer binary/AST digests before accepting state entanglement."""

    def __init__(self, expected_digest: str) -> None:
        self.expected_digest = str(expected_digest).strip().lower()
        self.trusted_peers: Dict[str, str] = {}

    @staticmethod
    def compute_state_root(records: Mapping[str, Any]) -> str:
        canonical = json.dumps(records, sort_keys=True, separators=(",", ":")).encode("utf-8")
        return hashlib.sha256(canonical).hexdigest()

    def attest_peer(self, peer_id: str, reported_digest: str, state_root: str) -> Dict[str, Any]:
        digest = str(reported_digest).strip().lower()
        verified = bool(digest) and (digest == self.expected_digest)
        if verified:
            self.trusted_peers[peer_id] = str(state_root)
        else:
            self.trusted_peers.pop(peer_id, None)

        return {
            "peer_id": peer_id,
            "attested": verified,
            "state_root": str(state_root) if verified else None,
            "trusted_peer_count": len(self.trusted_peers),
            "reason": "digest_verified" if verified else "attestation_digest_mismatch",
        }
