"""Milestone 37: OpenMetrics / Prometheus Telemetry Exporter."""
from __future__ import annotations
from typing import Mapping


class OpenMetricsTelemetryExporter:
    """Renders AUREN homeostatic and safety metrics in Prometheus/OpenMetrics text format."""

    def __init__(self, namespace: str = "auren") -> None:
        self.namespace = namespace.strip("_") or "auren"

    def render_prometheus(self, metrics: Mapping[str, object]) -> str:
        lines = []
        for raw_key, raw_val in sorted(metrics.items()):
            key = "".join(c if c.isalnum() or c == "_" else "_" for c in str(raw_key))
            metric_name = f"{self.namespace}_{key}"
            if isinstance(raw_val, bool):
                val_str = "1" if raw_val else "0"
            elif isinstance(raw_val, (int, float)):
                val_str = str(raw_val)
            else:
                continue
            lines.append(f"# TYPE {metric_name} gauge")
            lines.append(f"{metric_name} {val_str}")
        return "\n".join(lines) + ("\n" if lines else "")
