from dataclasses import dataclass

@dataclass(frozen=True)
class Fact:
    person: str
    time: str
    place: str

@dataclass
class Case:
    evidence: list # facts assumed to be true
    statements: list # claims by witnesses