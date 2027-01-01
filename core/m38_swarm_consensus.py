"""Milestone 38: Authenticated Swarm Quorum & Consensus Engine."""
from __future__ import annotations

import hashlib
import hmac
from typing import Dict, Mapping


class ByzantineSwarmQuorum:
    """Verifies signed peer votes via HMAC-SHA256 and computes strict majority consensus."""

    def __init__(self, shared_secret: str = "auren-local-swarm-key") -> None:
        self._secret = shared_secret.encode("utf-8")

    def sign_vote(self, node_id: str, proposal_id: str, vote: bool) -> str:
        msg = f"{node_id}:{proposal_id}:{int(bool(vote))}".encode("utf-8")
        return hmac.new(self._secret, msg, hashlib.sha256).hexdigest()

    def tally(
        self,
        proposal_id: str,
        votes: Mapping[str, Dict[str, object]],
        min_quorum: int = 2,
    ) -> Dict[str, object]:
        valid_yes = 0
        valid_no = 0
        rejected_nodes = []

        for node_id, entry in votes.items():
            vote_val = bool(entry.get("vote", False))
            sig = str(entry.get("signature", ""))
            expected = self.sign_vote(node_id, proposal_id, vote_val)
            if not hmac.compare_digest(sig, expected):
                rejected_nodes.append(node_id)
                continue
            if vote_val:
                valid_yes += 1
            else:
                valid_no += 1

        total_valid = valid_yes + valid_no
        quorum_met = total_valid >= max(1, int(min_quorum))
        accepted = quorum_met and (valid_yes > valid_no)

        return {
            "proposal_id": proposal_id,
            "quorum_met": quorum_met,
            "accepted": accepted,
            "valid_yes": valid_yes,
            "valid_no": valid_no,
            "rejected_nodes": sorted(rejected_nodes),
        }
