from case import Case, Fact
from solver import find_contradictions_baseline

'''
    TEST: verifies that the base solver catches a contradictory statement with evidence
'''
def test_catch_lie():
    case = Case(evidence=[Fact("Grace", "12am", "park")], statements=[Fact("Grace", "12am", "home")])
    result = find_contradictions_baseline(case)
    assert len(result) == 1

'''
    TEST: verifies that the base solver does not flag a true statement
'''
def test_no_lie():
    case = Case(evidence=[Fact("Grace", "12am", "park")], statements=[Fact("Grace", "12am", "park"),Fact("John", "7pm", "bar")])
    result = find_contradictions_baseline(case)
    assert len(result) == 0

'''
    TEST: verifies that the base solver does not solve the case where two witness statements are contradictory
'''
def test_statement_clash():
    case = Case(evidence=[], statements=[Fact("Grace", "12am", "park"), Fact("Grace", "12am", "home")])
    result = find_contradictions_baseline(case)
    assert len(result) == 0