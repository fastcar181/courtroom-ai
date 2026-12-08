from dataclasses import dataclass, field
import json
from pathlib import Path
from utils.helper import parse_time

# different types of evidence with their respective reliability
EVIDENCE_TYPES = {
    "photographic": 0.90,
    "physical": 0.85,
    "documentary": 0.70,
    "digital": 0.65
}
DEFAULT_RELIABILITY_EVIDENCE = 0.60

@dataclass(frozen=True)
class Fact:
    person: str
    time: int
    place: str
    source: str = field(default="", compare=False)

    def __post_init__(self):
        object.__setattr__(self, "person", self.person.strip().lower())
        object.__setattr__(self, "time", parse_time(self.time))
        object.__setattr__(self, "place", self.place.strip().lower())

@dataclass
class Witness:
    name: str
    reliability: float

@dataclass
class Case:
    evidence: list # facts assumed to be true
    statements: list # claims by witnesses
    name: str = ""
    lies: list = field(default_factory=list) # answer key
    travel: list = field(default_factory=list) # (p1, p2, travel minutes between p1 and p2)
    witnesses: dict = field(default_factory=dict)

def load_case(path):
    data = json.loads(Path(path).read_text())
    return Case(
        name=data["name"],
        evidence=[Fact(*f) for f in data["evidence"]],
        statements=[Fact(*f) for f in data["statements"]],
        lies=[Fact(*f) for f in data["lies"]],
        travel=[tuple(t) for t in data.get("travel", [])],
        witnesses={name: Witness(name, record) for name, record in data.get("witnesses", {}).items()}
    )