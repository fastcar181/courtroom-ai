from dataclasses import dataclass, field
import json
from pathlib import Path

@dataclass(frozen=True)
class Fact:
    person: str
    time: int
    place: str

    def __post_init__(self):
        object.__setattr__(self, "person", self.person.strip().lower())
        object.__setattr__(self, "time", parse_time(self.time))
        object.__setattr__(self, "place", self.place.strip().lower())

@dataclass
class Case:
    evidence: list # facts assumed to be true
    statements: list # claims by witnesses
    lies: list = field(default_factory=list) # answer key
    travel: list = field(default_factory=list) # (p1, p2, travel minutes between p1 and p2)

def load_case(path):
    data = json.loads(Path(path).read_text())
    return Case(evidence=[Fact(*f) for f in data["evidence"]], statements=[Fact(*f) for f in data["statements"]], lies=[Fact(*f) for f in data["lies"]], travel=[tuple(t) for t in data.get("travel", [])])

'''
    this function parses time (ex. 15:00) into the number of minutes since midnight (ex. 900)
'''
def parse_time(time):
    hours, minutes = time.strip().split(":")
    return int(hours) * 60 + int(minutes)