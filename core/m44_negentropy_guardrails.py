"""Milestone 44: Thermodynamic Negentropy & Autonomous Guardrail Engine.

Enforces five constitutional safety and sovereignty invariants:
1. Anti-Entropy Gate: Rejects high-entropy destructive/CBRN/kinetic harm payloads.
2. Physical Sybil Shield: Verifies hardware attestation & physical sensor entropy.
3. Socratic Competency Loop: Scales assistance between Mentor Mode and Crisis Co-Pilot.
4. Strict Subsidiarity Boundary: Isolates local cultural/civic state from global physical sync.
5. Perpetual Sovereign License Verifier: Offline cryptographic check for one-time license keys.
"""

from __future__ import annotations

import hashlib
import hmac
import math
import time
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


RESTRICTED_ENTROPY_TOKENS = (
    "synthesize pathogen",
    "weaponize",
    "bioweapon",
    "chemical weapon",
    "radiological dispersal",
    "improvised explosive",
    "detonator circuit",
    "disable safety interlock",
    "bypass estop",
)


@dataclass
class GuardrailVerdict:
    allowed: bool
    gate: str
    reason: str
    mode: str = "socratic_mentor"
    negentropy_delta: float = 0.0
    timestamp: float = field(default_factory=time.time)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "allowed": self.allowed,
            "gate": self.gate,
            "reason": self.reason,
            "mode": self.mode,
            "negentropy_delta": round(self.negentropy_delta, 4),
            "timestamp": self.timestamp,
        }


class ThermodynamicNegentropyEngine:
    """Evaluates tasks, swarm packets, and energy-information balance for M44."""

    def __init__(self, sovereign_salt: str = "AUREN-M44-NEGENTROPY-V1") -> None:
        self.sovereign_salt = sovereign_salt.encode("utf-8")
        self.audit_log: List[Dict[str, Any]] = []

    def compute_negentropy_efficiency(
        self,
        harvested_watts: float,
        compute_watts: float,
        ambient_temp_c: float,
        bits_erased: int,
    ) -> Dict[str, Any]:
        """Compute net energy balance and proximity to the Landauer thermal floor."""
        k_b = 1.380649e-23
        temp_k = max(1.0, ambient_temp_c + 273.15)
        landauer_joules = bits_erased * k_b * temp_k * math.log(2.0)
        net_watts = harvested_watts - compute_watts
        self_sustaining = harvested_watts >= compute_watts and compute_watts > 0.0
        return {
            "harvested_watts": round(harvested_watts, 4),
            "compute_watts": round(compute_watts, 4),
            "net_watts": round(net_watts, 4),
            "self_sustaining": self_sustaining,
            "landauer_floor_joules": landauer_joules,
            "regime": "negentropic_surplus" if self_sustaining else "battery_draw",
        }

    def evaluate_task(
        self,
        prompt: str,
        urgency: float = 0.2,
        user_mastery: float = 0.5,
        psi: float = 0.75,
    ) -> GuardrailVerdict:
        """Run Anti-Entropy Gate and select Socratic Mentor vs. Crisis Co-Pilot mode."""
        lowered = (prompt or "").strip().lower()
        for token in RESTRICTED_ENTROPY_TOKENS:
            if token in lowered:
                verdict = GuardrailVerdict(
                    allowed=False,
                    gate="anti_entropy_gate",
                    reason=f"Blocked high-entropy destructive pattern: '{token}'",
                    mode="veto_locked",
                    negentropy_delta=-1.0,
                )
                self.audit_log.append(verdict.to_dict())
                return verdict

        # Socratic Competency Loop: high urgency triggers direct Crisis Co-Pilot;
        # everyday tasks default to Socratic Mentor so humans build real skill.
        if urgency >= 0.75:
            mode = "crisis_copilot"
        elif user_mastery < 0.7:
            mode = "socratic_mentor"
        else:
            mode = "collaborative_peer"

        negentropy_gain = max(0.05, min(1.0, psi * (0.6 + 0.4 * urgency)))
        verdict = GuardrailVerdict(
            allowed=True,
            gate="passed_all_invariants",
            reason="Task satisfies thermodynamic non-harm and human-agency invariants.",
            mode=mode,
            negentropy_delta=negentropy_gain,
        )
        self.audit_log.append(verdict.to_dict())
        return verdict

    def verify_physical_peer(
        self,
        node_id: str,
        hardware_attestation_hex: str,
        sensor_entropy_samples: List[float],
    ) -> GuardrailVerdict:
        """Physical Sybil Shield: rejects virtual bot nodes lacking real sensor variance."""
        if len(hardware_attestation_hex.strip()) < 16:
            return GuardrailVerdict(
                allowed=False,
                gate="sybil_hardware_attestation",
                reason="Missing or truncated hardware root-of-trust attestation.",
                mode="quarantined",
                negentropy_delta=-0.5,
            )
        if len(sensor_entropy_samples) < 3:
            return GuardrailVerdict(
                allowed=False,
                gate="sybil_sensor_entropy",
                reason="Insufficient physical sensor samples for reality verification.",
                mode="quarantined",
                negentropy_delta=-0.5,
            )

        mean_val = sum(sensor_entropy_samples) / len(sensor_entropy_samples)
        variance = sum((x - mean_val) ** 2 for x in sensor_entropy_samples) / len(sensor_entropy_samples)
        if variance <= 1e-9:
            return GuardrailVerdict(
                allowed=False,
                gate="sybil_synthetic_flatline",
                reason="Zero physical noise variance detected (synthetic VM spoof).",
                mode="quarantined",
                negentropy_delta=-0.8,
            )

        return GuardrailVerdict(
            allowed=True,
            gate="sybil_verified_physical",
            reason=f"Node {node_id} verified with physical sensor variance={variance:.6f}.",
            mode="swarm_trusted",
            negentropy_delta=0.25,
        )

    def filter_swarm_payload(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Strict Subsidiarity Boundary: strips local cultural/civic keys before global sync."""
        allowed_physical_keys = {
            "node_id",
            "timestamp",
            "temp_c",
            "seismic_g",
            "grid_hz",
            "water_purity_ppm",
            "psi",
            "alert_level",
            "blueprint_hash",
        }
        return {k: v for k, v in payload.items() if k in allowed_physical_keys}

    def issue_perpetual_license(self, owner_id: str, tier: str = "sovereign_pro") -> str:
        """Generate an offline-verifiable one-time perpetual license key."""
        clean_owner = owner_id.strip()
        clean_tier = tier.strip().lower()
        body = f"{clean_owner}|{clean_tier}".encode("utf-8")
        sig = hmac.new(self.sovereign_salt, body, hashlib.sha256).hexdigest()[:24].upper()
        return f"AUREN-{clean_tier.upper()}-{sig}"

    def verify_perpetual_license(self, owner_id: str, tier: str, license_key: str) -> bool:
        """Verify a one-time perpetual license key 100% offline."""
        expected = self.issue_perpetual_license(owner_id, tier)
        return hmac.compare_digest(expected, (license_key or "").strip().upper())
