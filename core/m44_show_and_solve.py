"""Milestone 44 Extension: Hardware-Grounded 'Show & Solve' Visual/Sensor Bridge.

Fuses camera scene descriptors, physical sensor telemetry (IMU, thermal, voltage),
and offline Continuity Vault repair/triage playbooks—gated through M44 guardrails.
"""

from __future__ import annotations

import hashlib
import time
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from core.m44_negentropy_guardrails import ThermodynamicNegentropyEngine

OFFLINE_CONTINUITY_VAULT: Dict[str, Dict[str, Any]] = {
    "solar_inverter": {
        "domain": "energy_microgrid",
        "title": "Off-Grid Solar Charge Controller & Inverter Fault Triage",
        "safety_warning": "Disconnect PV array breaker before touching DC bus terminals.",
        "steps": [
            "Measure open-circuit PV array voltage and compare against controller rated Voc.",
            "Verify battery bank terminal voltage is within nominal 12V/24V/48V window.",
            "Inspect inline DC fuses and thermal heatsink airflow for blockage.",
            "Perform cold-start sequence: connect battery bank first, then PV input.",
        ],
    },
    "water_filtration": {
        "domain": "water_stewardship",
        "title": "Emergency Gravity & Biosand Water Purification Protocol",
        "safety_warning": "Do not drink turbid water without multi-stage filtration and disinfection.",
        "steps": [
            "Pre-filter suspended sediment through clean cloth or coarse gravel layer.",
            "Pass water slowly through activated carbon and fine sand media.",
            "Disinfect via rolling boil (1 minute, or 3 minutes above 2,000m elevation) or solar pasteurization (SODIS).",
            "Verify output turbidity/TDS telemetry before distribution.",
        ],
    },
    "network_mesh": {
        "domain": "offgrid_communications",
        "title": "LoRa / Wi-Fi Direct Emergency Mesh Node Recovery",
        "safety_warning": "Never power an RF transceiver without an impedance-matched antenna attached.",
        "steps": [
            "Inspect SMA/U.FL antenna connector seating and coaxial feedline continuity.",
            "Check solar/battery rail stability (3.3V/5V brownout causes radio resets).",
            "Switch radio channel to regional emergency store-and-forward beacon frequency.",
            "Verify hardware attestation beacon with at least one neighboring physical node.",
        ],
    },
}


@dataclass
class ShowAndSolveResult:
    allowed: bool
    mode: str
    domain: str
    title: str
    safety_warning: str
    steps: List[str]
    telemetry_hash: str
    negentropy_delta: float
    timestamp: float = field(default_factory=time.time)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "allowed": self.allowed,
            "mode": self.mode,
            "domain": self.domain,
            "title": self.title,
            "safety_warning": self.safety_warning,
            "steps": self.steps,
            "telemetry_hash": self.telemetry_hash,
            "negentropy_delta": round(self.negentropy_delta, 4),
            "timestamp": self.timestamp,
        }


class ShowAndSolveBridge:
    """Routes live camera + sensor frames through M44 guardrails and offline blueprints."""

    def __init__(self, guardrail_engine: Optional[ThermodynamicNegentropyEngine] = None) -> None:
        self.engine = guardrail_engine or ThermodynamicNegentropyEngine()

    def _match_blueprint(self, scene_description: str) -> Dict[str, Any]:
        text = scene_description.lower()
        if any(k in text for k in ("solar", "inverter", "battery", "voltage", "grid", "power")):
            return OFFLINE_CONTINUITY_VAULT["solar_inverter"]
        if any(k in text for k in ("water", "filter", "pump", "purif", "pipe", "tds")):
            return OFFLINE_CONTINUITY_VAULT["water_filtration"]
        if any(k in text for k in ("lora", "radio", "antenna", "mesh", "wifi", "router")):
            return OFFLINE_CONTINUITY_VAULT["network_mesh"]
        return {
            "domain": "general_diagnostics",
            "title": "First-Principles Physical & System Triage",
            "safety_warning": "Isolate active power, pressure, or thermal hazards before physical inspection.",
            "steps": [
                "Capture baseline sensor telemetry (temperature, voltage, vibration, or flow rate).",
                "Isolate the subsystem showing the highest variance from nominal operating bounds.",
                "Verify continuity, power delivery, and physical seals before replacing components.",
                "Log verified fix hash into local Continuity Vault for peer swarm sharing.",
            ],
        }

    def analyze_frame(
        self,
        scene_description: str,
        sensor_readings: Optional[Dict[str, float]] = None,
        urgency: float = 0.3,
        user_mastery: float = 0.4,
        psi: float = 0.78,
    ) -> ShowAndSolveResult:
        sensors = sensor_readings or {}
        verdict = self.engine.evaluate_task(
            prompt=scene_description,
            urgency=urgency,
            user_mastery=user_mastery,
            psi=psi,
        )
        raw_sig = f"{scene_description}|{sorted(sensors.items())}".encode("utf-8")
        telemetry_hash = hashlib.sha256(raw_sig).hexdigest()[:16]

        if not verdict.allowed:
            return ShowAndSolveResult(
                allowed=False,
                mode=verdict.mode,
                domain="vetoed",
                title="Blocked by Anti-Entropy Safety Invariant",
                safety_warning=verdict.reason,
                steps=[],
                telemetry_hash=telemetry_hash,
                negentropy_delta=verdict.negentropy_delta,
            )

        blueprint = self._match_blueprint(scene_description)
        steps = list(blueprint["steps"])
        if verdict.mode == "socratic_mentor":
            steps.append("Checkpoint: Confirm your measurement at Step 1 before proceeding to adjustment.")

        return ShowAndSolveResult(
            allowed=True,
            mode=verdict.mode,
            domain=blueprint["domain"],
            title=blueprint["title"],
            safety_warning=blueprint["safety_warning"],
            steps=steps,
            telemetry_hash=telemetry_hash,
            negentropy_delta=verdict.negentropy_delta,
        )
