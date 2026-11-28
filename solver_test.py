from case import Case, Fact
from solver import find_contradictions_baseline

def test_catch_lie():
    case = Case(evidence=[Fact("Grace", "12am", "park")], statements=[Fact("Grace", "12am", "home")])
    result = find_contradictions_baseline(case)
    assert len(result) == 1

def test_no_lie():
    case = Case(evidence=[Fact("Grace", "12am", "park")], statements=[Fact("Grace", "12am", "park"),Fact("John", "7pm", "bar")])
    result = find_contradictions_baseline(case)
    assert len(result) == 0