"""Parse X12 204 motor carrier load tenders into plain Python objects."""
from dataclasses import dataclass, field
from typing import Dict, List


class EdiError(ValueError):
    """Raised when a tender cannot be read."""


@dataclass
class Stop:
    sequence: int
    reason: str
    name: str = ""
    city: str = ""
    state: str = ""


@dataclass
class Tender:
    sender: str
    receiver: str
    group_control: str
    load_id: str = ""
    references: Dict[str, str] = field(default_factory=dict)
    weight_lb: float = 0.0
    stops: List[Stop] = field(default_factory=list)
