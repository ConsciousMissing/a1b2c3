from .swarm_inference_bridge import SwarmInferenceBridge
from .robotics_telemetry_bridge import RoboticsTelemetryBridge
from .autonomous_dev_bridge import AutonomousDevSandbox
from .sleep_consolidation_bridge import SleepConsolidationBridge

class AurenBridgeHub:
    def __init__(self):
        self.swarm = SwarmInferenceBridge()
        self.bot = RoboticsTelemetryBridge()
        self.dev = AutonomousDevSandbox()
        self.sleep = SleepConsolidationBridge()

    def step(self, state="nominal_explore", episodes=None):
        budget = self.bot.compute_actuator_budget()
        route = self.swarm.select_endpoint(budget["state"])
        sleep_msg = self.sleep.export_lora_episodes(episodes or []) if self.sleep.can_consolidate() else "awake"
        return {"budget": budget, "route": route, "sleep": sleep_msg}
