from dataclasses import dataclass, field
from typing import List, Optional

@dataclass(frozen=True)
class Moment:
    index: int
    name: str
    pali: str
    english: str
    singlish: str
    function: str
    object_name: str
    category: str = "process"
    note: str = ""

@dataclass
class VithiSimulation:
    title: str
    door: str
    object_name: str
    moments: List[Moment] = field(default_factory=list)
    assumptions: List[str] = field(default_factory=list)
    title_singlish: Optional[str] = None
    door_singlish: Optional[str] = None
    object_name_singlish: Optional[str] = None
    assumptions_singlish: Optional[List[str]] = None

    def summary(self):
        return (f"{self.title}: {len(self.moments)} moments; "
                f"door={self.door}; object={self.object_name!r}")

    def to_dict(self):
        return {
            "title": self.title, "door": self.door, "object_name": self.object_name,
            "title_singlish": self.title_singlish,
            "door_singlish": self.door_singlish,
            "object_name_singlish": self.object_name_singlish,
            "moments": [m.__dict__ for m in self.moments],
            "assumptions": list(self.assumptions),
            "assumptions_singlish": (
                list(self.assumptions_singlish)
                if self.assumptions_singlish is not None else None
            ),
        }
