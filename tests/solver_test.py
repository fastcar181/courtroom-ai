from utils.case import load_case, parse_time
from solver.solver import find_contradictions_baseline
import inspect

HANDWRITTEN_DIRECTORY = "cases/handwritten"

# verifies that the base solver catches a contradictory statement with evidence
def test_catch_lie():
    case = load_case(f"{HANDWRITTEN_DIRECTORY}/direct_lie.json")
    result = find_contradictions_baseline(case)
    print(f"{inspect.currentframe().f_code.co_name}: FLAGGED {result}, EXPECTED {case.lies}")
    assert len(result) == 1

# verifies that the base solver does not flag a true statement
def test_no_lie():
    case = load_case(f"{HANDWRITTEN_DIRECTORY}/no_lie.json")
    result = find_contradictions_baseline(case)
    print(f"{inspect.currentframe().f_code.co_name}: FLAGGED {result}, EXPECTED {case.lies}")
    assert len(result) == 0

# verifies that the base solver can catch two distinct lies from two witnesses
def test_two_lies():
    case = load_case(f"{HANDWRITTEN_DIRECTORY}/two_lies.json")
    result = find_contradictions_baseline(case)
    print(f"{inspect.currentframe().f_code.co_name}: FLAGGED {result}, EXPECTED {case.lies}")
    assert len(result) == 2

# verifies that the base solver does not solve the case where two witness statements are contradictory
def test_statement_clash():
    case = load_case(f"{HANDWRITTEN_DIRECTORY}/witness_clash.json")
    result = find_contradictions_baseline(case)
    print(f"{inspect.currentframe().f_code.co_name}: FLAGGED {result}, EXPECTED {case.lies}")
    assert len(result) == 0

# verifies that base solver cannot catch contradictory statements (indirect lie)
def test_indirect_lie():
    case = load_case(f"{HANDWRITTEN_DIRECTORY}/indirect_lie.json")
    result = find_contradictions_baseline(case)
    print(f"{inspect.currentframe().f_code.co_name}: FLAGGED {result}, EXPECTED {case.lies}")
    assert len(result) == 0

# verifies that the parse time method works as expected
def test_parse_time():
    time = "15:15"
    expected = 915
    result = parse_time(time)
    print(f"{inspect.currentframe().f_code.co_name}: FLAGGED {result}, EXPECTED {expected}")
    assert result == expected