from dataclasses import dataclass, field
from uuid import uuid4


@dataclass(frozen=True)
class Building:
    kind: str
    x: int
    y: int
    building_id: str = field(default_factory=lambda: uuid4().hex)
