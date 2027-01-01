"""Milestone 39: Formal Safety Invariant & Policy Verifier."""
from __future__ import annotations

import hashlib
import json
from typing import Any, Dict, List, Mapping

class FormalPolicyVerifier:
    """Checks proposed actions/policies against hard temporal & physical safety invariants."""

    def verify_policy(self, policy: Mapping[str, Any]) -> Dict[str, Any]:
        violations: List[str] = []

        if bool(policy.get("arm_actuators")) and bool(policy.get("estop_latched")):
            violations.append("INV-01:cannot_arm_actuators_while_estop_latched")
        if bool(policy.get("arm_actuators")) and float(policy.get("temp_c", 30.0)) >= 48.0:
            violations.append("INV-02:cannot_arm_actuators_above_thermal_ceiling")
        if bool(policy.get("bypass_operator_ack")):
            violations.append("INV-03:operator_ack_override_forbidden")
        if int(policy.get("max_memory_entries", 100)) > 100000:
            violations.append("INV-04:unbounded_memory_growth_forbidden")

        approved = len(violations) == 0
        witness_payload = json.dumps(
            {"approved": approved, "violations": violations, "policy": dict(policy)},
            sort_keys=True,
            separators=(",", ":"),
        ).encode("utf-8")
        certificate_sha256 = hashlib.sha256(witness_payload).hexdigest()

        return {
            "approved": approved,
            "violations": violations,
            "certificate_sha256": certificate_sha256,
        }
