"""Milestone 37: Allostatic Goal Scheduler."""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class ScheduledGoal:
    goal_id: str
    title: str
    priority: int = 50
    min_psi: float = 0.4
    min_battery_pct: float = 20.0
    max_temp_c: float = 45.0
    status: str = "pending"
    metadata: Dict[str, object] = field(default_factory=dict)


class AllostaticGoalScheduler:
    """Schedules and gates autonomous goals against homeostatic vitals."""

    def __init__(self) -> None:
        self.goals: List[ScheduledGoal] = []

    def enqueue(
        self,
        goal_id: str,
        title: str,
        priority: int = 50,
        min_psi: float = 0.4,
        min_battery_pct: float = 20.0,
        max_temp_c: float = 45.0,
    ) -> ScheduledGoal:
        goal = ScheduledGoal(
            goal_id=goal_id,
            title=title,
            priority=priority,
            min_psi=min_psi,
            min_battery_pct=min_battery_pct,
            max_temp_c=max_temp_c,
        )
        self.goals.append(goal)
        self.goals.sort(key=lambda g: g.priority, reverse=True)
        return goal

    def select_next(
        self,
        psi: float = 0.8,
        battery_pct: float = 90.0,
        temp_c: float = 30.0,
        estop_latched: bool = False,
    ) -> Optional[ScheduledGoal]:
        if estop_latched:
            return None
        for goal in self.goals:
            if goal.status != "pending":
                continue
            if psi >= goal.min_psi and battery_pct >= goal.min_battery_pct and temp_c <= goal.max_temp_c:
                goal.status = "active"
                return goal
        return None

    def complete(self, goal_id: str) -> bool:
        for goal in self.goals:
            if goal.goal_id == goal_id:
                goal.status = "completed"
                return True
        return False
