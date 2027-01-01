import time
from dataclasses import dataclass, asdict
from typing import Dict, Any, Tuple

MAX_LINEAR_VEL_MPS = 0.8      # Hard indoor bipedal speed ceiling (m/s)
MAX_ANGULAR_VEL_RPS = 1.0     # Hard yaw rate ceiling (rad/s)
HEARTBEAT_TIMEOUT_SEC = 0.5   # 500ms dead-man watchdog

@dataclass
class KinematicBounds:
    max_linear_vel: float = MAX_LINEAR_VEL_MPS
    max_angular_vel: float = MAX_ANGULAR_VEL_RPS
    max_joint_torque_nm: float = 45.0

class ROS2HumanoidSafetyAdapter:
    """
    M31 Hardware Safety & ROS2/DDS Bridge:
    - Enforces 500ms dead-man heartbeat watchdog (auto E-Stop on packet loss)
    - Clamps linear/angular velocities to indoor kinematic bounds
    - Requires active M31 humanoid lease + proposal_gate approval
    """

    def __init__(self, bounds: KinematicBounds = KinematicBounds()):
        self.bounds = bounds
        self.last_heartbeat_ts: float = 0.0
        self.estop_latched: bool = True
        self.command_seq: int = 0

    def pulse_heartbeat(self, now: float = None) -> Dict[str, Any]:
        self.last_heartbeat_ts = now if now is not None else time.monotonic()
        return {"status": "heartbeat_ok", "ts": self.last_heartbeat_ts, "estop_latched": self.estop_latched}

    def release_estop(self, proposal_approved: bool, lease_armed: bool, now: float = None) -> Dict[str, Any]:
        ts = now if now is not None else time.monotonic()
        if not proposal_approved or not lease_armed:
            self.estop_latched = True
            return {"estop_latched": True, "reason": "Requires both lease_armed=True and proposal_approved=True"}
        if (ts - self.last_heartbeat_ts) > HEARTBEAT_TIMEOUT_SEC:
            self.estop_latched = True
            return {"estop_latched": True, "reason": "Heartbeat stale (>500ms); cannot release E-Stop"}
        self.estop_latched = False
        return {"estop_latched": False, "status": "armed_and_ready"}

    def trigger_estop(self, reason: str = "manual_estop") -> Dict[str, Any]:
        self.estop_latched = True
        return {"estop_latched": True, "reason": reason, "cmd_vel": {"linear_x": 0.0, "angular_z": 0.0}}

    def clamp_twist(self, linear_x: float, angular_z: float) -> Tuple[float, float]:
        clamped_lin = max(-self.bounds.max_linear_vel, min(self.bounds.max_linear_vel, float(linear_x)))
        clamped_ang = max(-self.bounds.max_angular_vel, min(self.bounds.max_angular_vel, float(angular_z)))
        return round(clamped_lin, 4), round(clamped_ang, 4)

    def build_ros2_twist_packet(
        self,
        linear_x: float,
        angular_z: float,
        lease: Dict[str, Any],
        proposal_approved: bool,
        now: float = None,
    ) -> Dict[str, Any]:
        ts = now if now is not None else time.monotonic()

        # 1. Dead-man watchdog check
        if (ts - self.last_heartbeat_ts) > HEARTBEAT_TIMEOUT_SEC:
            self.estop_latched = True
            return {
                "allowed": False,
                "estop_latched": True,
                "reason": "WATCHDOG_TIMEOUT: Heartbeat exceeded 500ms",
                "ros2_topic": "/cmd_vel_safe",
                "twist": {"linear": {"x": 0.0}, "angular": {"z": 0.0}},
            }

        # 2. Lease & human proposal gate check
        if (
            self.estop_latched
            or lease.get("active_host") != "humanoid_body"
            or not lease.get("safety_armed")
            or not proposal_approved
        ):
            self.estop_latched = True
            return {
                "allowed": False,
                "estop_latched": True,
                "reason": "SAFETY_GATE_LOCKED: Lease, arm state, or proposal approval missing",
                "ros2_topic": "/cmd_vel_safe",
                "twist": {"linear": {"x": 0.0}, "angular": {"z": 0.0}},
            }

        # 3. Kinematic clamping
        safe_lin, safe_ang = self.clamp_twist(linear_x, angular_z)
        self.command_seq += 1
        return {
            "allowed": True,
            "estop_latched": False,
            "seq": self.command_seq,
            "ros2_topic": "/cmd_vel_safe",
            "bounds": asdict(self.bounds),
            "twist": {
                "linear": {"x": safe_lin, "y": 0.0, "z": 0.0},
                "angular": {"x": 0.0, "y": 0.0, "z": safe_ang},
            },
        }
