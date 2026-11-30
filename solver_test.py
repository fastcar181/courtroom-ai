from case import Case, Fact, load_case, parse_time
from solver import find_contradictions_baseline
import inspect

'''
    TEST: verifies that the base solver catches a contradictory statement with evidence
'''
def test_catch_lie():
    case = load_case("cases/direct_lie.json")
    result = find_contradictions_baseline(case)
    print(f"{inspect.currentframe().f_code.co_name}: FLAGGED {result}, EXPECTED {case.lies}")
    assert len(result) == 1

'''
    TEST: verifies that the base solver does not flag a true statement
'''
def test_no_lie():
    case = load_case("cases/no_lie.json")
    result = find_contradictions_baseline(case)
    print(f"{inspect.currentframe().f_code.co_name}: FLAGGED {result}, EXPECTED {case.lies}")
    assert len(result) == 0

'''
    TEST: verifies that the base solver can catch two distinct lies from two witnesses
'''
def test_two_lies():
    case = load_case("cases/two_lies.json")
    result = find_contradictions_baseline(case)
    print(f"{inspect.currentframe().f_code.co_name}: FLAGGED {result}, EXPECTED {case.lies}")
    assert len(result) == 2

'''
    TEST: verifies that the base solver does not solve the case where two witness statements are contradictory
'''
def test_statement_clash():
    case = load_case("cases/witness_clash.json")
    result = find_contradictions_baseline(case)
    print(f"{inspect.currentframe().f_code.co_name}: FLAGGED {result}, EXPECTED {case.lies}")
    assert len(result) == 0

'''
    TEST: verifies that the base solver does not catch an indirect lie
'''
def test_indirect_lie():
    case = load_case("cases/indirect_lie.json")
    result = find_contradictions_baseline(case)
    print(f"{inspect.currentframe().f_code.co_name}: FLAGGED {result}, EXPECTED {case.lies}")
    assert len(result) == 0

'''
    TEST: verifies that the parse_time function works
'''
def test_parse_time():
    time = "15:15"
    expected = 915
    result = parse_time(time)
    print(f"{inspect.currentframe().f_code.co_name}: FLAGGED {result}, EXPECTED {expected}")
    assert result == expected