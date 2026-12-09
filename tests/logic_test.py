from utils.case import Case, Fact
from logic.logic import fact_to_logic, rule_travel, rule_with, apply_rules_derive, has_place_clash, find_lies_logic

def make_case(name="", evidence=(), statements=(), travel=()):
    return Case(name=name, evidence=list(evidence), statements=list(statements), travel=list(travel))

PARK_HOME_30 = [("park", "home", 30)]

def test_plain_fact_becomes_at_tuple():
    facts = fact_to_logic([Fact("Alice", "15:00", "park")])
    assert facts == {("at", "alice", 900, "park")}

def test_with_place_becomes_with_tuple():
    facts = fact_to_logic([Fact("alice", "15:00", "with:bob")])
    assert facts == {("with", "alice", 900, "bob")}

def test_travel_rule_derives_not_at_when_gap_too_short():
    case = make_case(
        name="travel_rule_derives_not_at_when_gap_too_short",
        evidence=[Fact("alice", "15:00", "park")],
        statements=[Fact("alice", "15:15", "home")],
        travel=PARK_HOME_30,
    )
    known = fact_to_logic(case.evidence)
    assert ("not_at", "alice", 915, "home") in rule_travel(case, known)

def test_travel_rule_allows_exact_travel_time():
    case = make_case(
        name="travel_rule_allows_exact_travel_time",
        evidence=[Fact("alice", "15:00", "park")],
        statements=[Fact("alice", "15:30", "home")],
        travel=PARK_HOME_30,
    )
    known = fact_to_logic(case.evidence)
    # exactly 30 minutes elapsed, so home at 15:30 must not be ruled out
    assert ("not_at", "alice", 930, "home") not in rule_travel(case, known)

def test_travel_rule_one_minute_short_is_ruled_out():
    case = make_case(
        name="travel_rule_one_minute_short_is_ruled_out",
        evidence=[Fact("alice", "15:00", "park")],
        statements=[Fact("alice", "15:29", "home")],
        travel=PARK_HOME_30,
    )
    known = fact_to_logic(case.evidence)
    assert ("not_at", "alice", 929, "home") in rule_travel(case, known)

def test_with_rule_copies_location_to_the_other_person():
    case = make_case()
    known = {("at", "bob", 900, "park"), ("with", "alice", 900, "bob")}
    assert ("at", "alice", 900, "park") in rule_with(case, known)


def test_with_rule_works_in_reverse():
    case = make_case()
    known = {("at", "alice", 900, "park"), ("with", "alice", 900, "bob")}
    assert ("at", "bob", 900, "park") in rule_with(case, known)

def test_forward_chain_settles():
    case = make_case(
        name="forward_chain_settles",
        evidence=[Fact("alice", "15:00", "park")],
        statements=[Fact("alice", "15:15", "home")],
        travel=PARK_HOME_30,
    )
    once = apply_rules_derive(case, fact_to_logic(case.evidence + case.statements))
    twice = apply_rules_derive(case, once)
    assert twice == once

def test_forward_chain_handles_two_hop_chain():
    case = make_case()
    start = {
        ("at", "carol", 900, "park"),
        ("with", "bob", 900, "carol"),
        ("with", "alice", 900, "bob"),
    }
    result = apply_rules_derive(case, start)
    # needs round 1 (bob is at the park) before round 2 (alice is too)
    assert ("at", "alice", 900, "park") in result

def test_clash_two_places_at_once():
    known = {("at", "alice", 900, "park"), ("at", "alice", 900, "home")}
    assert has_place_clash(known) is True

def test_clash_at_and_not_at_same_place():
    known = {("at", "alice", 900, "park"), ("not_at", "alice", 900, "park")}
    assert has_place_clash(known) is True

def test_no_clash_when_consistent():
    known = {("at", "alice", 900, "park"), ("not_at", "alice", 900, "home")}
    assert has_place_clash(known) is False

def test_logic_no_statements_means_no_lies():
    case = make_case(evidence=[Fact("alice", "15:00", "park")])
    assert find_lies_logic(case) == []

def test_logic_catches_indirect_lie():
    lie = Fact("alice", "15:15", "home")
    case = make_case(
        name="logic_catches_indirect_lie",
        evidence=[Fact("alice", "15:00", "park")],
        statements=[lie],
        travel=PARK_HOME_30,
    )
    assert find_lies_logic(case) == [(lie,)]

def test_logic_no_false_alarm_at_exact_travel_time():
    case = make_case(
        name="logic_no_false_alarm_at_exact_travel_time",
        evidence=[Fact("alice", "15:00", "park")],
        statements=[Fact("alice", "15:30", "home")],
        travel=PARK_HOME_30,
    )
    assert find_lies_logic(case) == []

def test_logic_catches_with_chain():
    liar = Fact("alice", "15:00", "home")
    case = make_case(
        name="logic_catches_with_chain",
        evidence=[Fact("bob", "15:00", "park")],
        statements=[Fact("alice", "15:00", "with:bob"), liar],
    )
    suspects = {s for fix in find_lies_logic(case) for s in fix}
    assert liar in suspects