class AurenHomeostasis:
    def __init__(self, max_consecutive_failures: int = 3):
        self.max_failures = max_consecutive_failures
        self.streaks = {}

    def recover(self, component: str, error: str) -> dict:
        self.streaks[component] = self.streaks.get(component, 0) + 1
        if self.streaks[component] >= self.max_failures:
            return {"status": "SAFE_MODE", "rule": f"Quarantine {component} after {self.streaks[component]} failures ({error})"}
        return {"status": "RECOVERING", "attempts": self.streaks[component]}
