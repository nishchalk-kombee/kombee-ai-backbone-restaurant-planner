from dataclasses import dataclass


@dataclass
class MetricSnapshot:
    name: str
    value: float
