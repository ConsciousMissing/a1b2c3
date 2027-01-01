import json
import re
import time
from typing import Any, Callable, Dict, Optional
from core.volume2_cognition import CausalDoCalculusEngine

POLICY_SYSTEM_PROMPT = (
    "You are Auren's Active Inference executive policy kernel. "
    "Given telemetry, output ONLY valid JSON with keys: "
    '{"action": "<stabilize|audit|consolidate|advance_goal|idle>", "reason": "<under 15 words>"}. '
    "Choose 'stabilize' if urgency >= 0.42, 'audit' if error_entropy > 0, "
    "'consolidate' if on_ac and urgency < 0.35 and turns >= 5, 'advance_goal' if goals exist and urgency < 0.42, else 'idle'."
)

# Causal efficacy lookup: (action_id, stress_confounder_z) -> P(FreeEnergy_Reduced | do(action), Z)
# action_id: 0=idle, 1=stabilize, 2=audit, 3=consolidate, 4=advance_goal
# stress_confounder_z: 0=nominal_ac, 1=high_stress_or_battery
_ACTION_IDS = {"idle": 0, "stabilize": 1, "audit": 2, "consolidate": 3, "advance_goal": 4}
_CAUSAL_EFFICACY_TABLE = {
    (0, 0): 0.45, (0, 1): 0.30,
    (1, 0): 0.65, (1, 1): 0.92,
    (2, 0): 0.80, (2, 1): 0.55,
    (3, 0): 0.85, (3, 1): 0.12,
    (4, 0): 0.82, (4, 1): 0.20,
}

class ActivePolicyDispatcher:
    """Executes causal do-calculus evaluated homeostatic and teleological policies."""

    def __init__(self, system_ref: Any, core_ref: Any):
        self.sys = system_ref
        self.core = core_ref
        self.last_policy: Dict[str, Any] = {"action": "idle", "reason": "boot", "ts": time.time()}
        self.last_consolidation_ts: float = 0.0
        self.last_auto_proposal: Optional[Dict[str, Any]] = None

    def _is_on_ac(self) -> bool:
        hw = getattr(self.core, "_cached_hw", {}) or {}
        return float(hw.get("on_ac", 1.0)) >= 0.5

    def evaluate_causal_intervention(self, action: str) -> float:
        u = self.core.last_state.homeostatic_urgency
        p_stress = min(1.0, max(0.0, u))
        p_z = {0: round(1.0 - p_stress, 4), 1: round(p_stress, 4)}
        do_x = _ACTION_IDS.get(action, 0)
        return CausalDoCalculusEngine.backdoor_do(_CAUSAL_EFFICACY_TABLE, p_z, do_x)

    def build_policy_prompt(self) -> str:
        telemetry = self.core.inject_core_drives()
        ws_focus = (getattr(self.sys, "last_workspace", None) or {}).get("focus", "none")
        turns = len(getattr(self.sys, "turn_latencies_ms", []) or [])
        on_ac = self._is_on_ac()
        goals = []
        self_model = getattr(self.sys, "self_model", None)
        if self_model and hasattr(self_model, "get_goals"):
            try:
                goals = [g.get("goal", "") for g in (self_model.get_goals() or [])[:2]]
            except Exception:
                goals = []

        return (
            f"mode={telemetry['mode']} | urgency={telemetry['homeostatic_urgency']} | "
            f"free_energy={telemetry['free_energy']} | on_ac={on_ac} | focus={ws_focus} | "
            f"turns={turns} | goals={goals or ['maintain readiness']}"
        )

    def _parse_policy(self, raw_text: str) -> Dict[str, str]:
        match = re.search(r"\{.*\}", raw_text or "", re.DOTALL)
        if match:
            try:
                data = json.loads(match.group(0))
                action = str(data.get("action", "idle")).strip().lower()
                if action in _ACTION_IDS:
                    return {"action": action, "reason": str(data.get("reason", ""))[:120]}
            except (ValueError, TypeError):
                pass
        state = self.core.last_state
        turns = len(getattr(self.sys, "turn_latencies_ms", []) or [])
        if state.error_entropy > 0.0:
            return {"action": "audit", "reason": "deterministic_error_entropy_detected"}
        if state.homeostatic_urgency >= 0.42:
            return {"action": "stabilize", "reason": "deterministic_allostatic_threshold"}
        if self._is_on_ac() and state.thermal_pressure < 0.35 and turns >= 5:
            return {"action": "consolidate", "reason": "ac_charging_sleep_consolidation"}
        return {"action": "idle", "reason": "deterministic_nominal"}

    def _trigger_autonomous_self_audit(self, reason: str) -> Dict[str, Any]:
        shield = getattr(self.sys, "bug_shield", None)
        audit_res = shield.run_full_audit(verify_cpp=False) if (shield and hasattr(shield, "run_full_audit")) else {}
        study = getattr(self.sys, "self_code_study", None)
        findings = {}
        if study and hasattr(study, "study_repository"):
            try:
                findings = study.study_repository("core")
            except Exception:
                findings = {}

        proposal_meta = {
            "triggered_by": "homeostatic_error_entropy",
            "reason": reason,
            "audit_summary": audit_res,
            "study_summary": str(findings)[:240],
            "ts": time.time(),
        }
        self.last_auto_proposal = proposal_meta
        self_model = getattr(self.sys, "self_model", None)
        if self_model and hasattr(self_model, "record_episode"):
            try:
                self_model.record_episode(
                    f"Autonomous Self-Audit Triggered: {reason[:120]}",
                    tags=["self_audit", "homeostasis", "teleology"],
                )
            except Exception:
                pass
        return proposal_meta

    def execute_cycle(self, llm_call: Optional[Callable[[str, str], str]] = None) -> Dict[str, Any]:
        prompt = self.build_policy_prompt()
        raw = ""
        if callable(llm_call):
            try:
                raw = llm_call(POLICY_SYSTEM_PROMPT, prompt)
            except Exception:
                raw = ""

        policy = self._parse_policy(raw)
        action = policy["action"]
        causal_p = self.evaluate_causal_intervention(action)

        # Causal veto: if proposed action has < 0.40 causal probability of reducing Free Energy, override to stabilize
        if causal_p < 0.40 and action != "idle":
            policy["overridden_from"] = action
            action = "stabilize"
            policy["action"] = action
            policy["reason"] = f"causal_veto_p={causal_p}_redirected_to_stabilize"
            causal_p = self.evaluate_causal_intervention(action)

        outcome_ok = True
        try:
            if action == "stabilize":
                m19 = getattr(self.sys, "m19", None)
                if m19 and hasattr(m19, "stabilize_composure"):
                    m19.stabilize_composure(boost=0.15, reason=policy["reason"])
                self.core.calibrator.record_outcome("homeostasis", True)

            elif action == "audit":
                policy["audit_report"] = self._trigger_autonomous_self_audit(policy["reason"])
                self.core.calibrator.record_outcome("homeostasis", True)

            elif action == "consolidate":
                now = time.time()
                exporter = getattr(self.sys, "mlx_exporter", None)
                if exporter and (now - self.last_consolidation_ts) > 300.0:
                    if hasattr(exporter, "export_jsonl"):
                        policy["consolidation_export"] = exporter.export_jsonl()
                    self.last_consolidation_ts = now
                self.core.calibrator.record_outcome("memory", True)

            elif action == "advance_goal":
                self.core.calibrator.record_outcome("teleology", True)

        except Exception as exc:
            outcome_ok = False
            policy["error"] = str(exc)
            self.core.calibrator.record_outcome("teleology", False)

        record = {
            **policy,
            "causal_efficacy_p": causal_p,
            "ok": outcome_ok,
            "free_energy": self.core.last_free_energy,
            "ts": time.time(),
        }
        self.last_policy = record

        bus = getattr(self.sys, "bus", None)
        if bus and hasattr(bus, "publish"):
            bus.publish("core.policy_executed", "active_policy_dispatcher", record)
        if action != "idle":
            m16 = getattr(self.sys, "m16", None)
            kg = getattr(m16, "kg", None)
            if kg and hasattr(kg, "ingest_document"):
                try:
                    kg.ingest_document(
                        f"ht_policy_{action}_{int(record['ts'])}",
                        f"Policy={action} FreeEnergy={record['free_energy']} CausalP={causal_p} Reason={policy['reason']}",
                    )
                except Exception:
                    pass

        return record

from core.bridges.hub import AurenBridgeHub
BRIDGE_HUB = AurenBridgeHub()
