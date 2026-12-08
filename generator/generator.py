import json
import random
import time
from pathlib import Path
from utils.case import Case, Fact
from utils.helper import parse_time, minutes_to_time
from csp.csp import find_lies_csp

PEOPLE = ["alice", "bob", "david", "michael", "jennifer"]
PLACES = ["home", "park", "library", "restaurant", "office"]
TIMES = ["09:00", "12:00", "15:00", "18:00"]

# construct a random travel table
def make_travel(rng):
    place_pairs = [(place_a, place_b) for i, place_a in enumerate(PLACES) for place_b in PLACES[i+1:]]
    return [[a, b, rng.choice([30, 45, 60])] for a, b in place_pairs]

def travel_between(travel_table, place_a, place_b):
    for x, y, minutes in travel_table:
        if {x, y} == {place_a, place_b}:
            return minutes
    return 0

def make_case(rng, n_people=3, n_times=3, name="gen"):
    # get random n people and n times
    people = rng.sample(PEOPLE, n_people)
    times = rng.sample(TIMES, n_times)
    travel_table = make_travel(rng)
    # construct true story
    true_story = {(person, time): rng.choice(PLACES) for person in people for time in times}
    # evidence as subset of facts
    # 1/3 true story is evidence
    keys = list(true_story) # each (person, time) pair
    num_evidence = max(1, len(keys) // 3)
    evidence_keys = set(rng.sample(keys, num_evidence))
    evidence = [[person, time, true_story[(person, time)]] for (person, time) in sorted(evidence_keys)]
    # have each statement be true
    statements = [[person, time, true_story[(person, time)]] for (person, time) in keys]
    # turn one statement into a lie
    liar_key = rng.choice(sorted(evidence_keys))
    liar_person, liar_time = liar_key
    true_place = true_story[liar_key]
    lie_place = rng.choice([place for place in PLACES if place != true_place])
    lie_type = rng.choice(["direct", "indirect"])
    # have witness state they were at a different place from true
    # direct lie
    if lie_type == "direct":
        statements = [[person, time, lie_place] if (person, time) == liar_key else [person, time, place] for person, time, place in statements]
        planted_lie = [liar_person, liar_time, lie_place]
    # indirect lie
    # generate a statement at a different time and place where the travel time is impossible
    else:
        minutes_needed = travel_between(travel_table, true_place, lie_place)
        minutes_later = rng.randint(5, minutes_needed-1) # shorter time than needed
        lie_time = minutes_to_time(parse_time(liar_time) + minutes_later)
        planted_lie = [liar_person, lie_time, lie_place]
        statements.append(planted_lie)
    return {
        "name": name,
        "lie_type": lie_type,
        "evidence": evidence,
        "statements": statements,
        "travel": travel_table,
        "lies": [planted_lie],
    }

# quality_check
# keeps a case if the csp solver can find planted lie
def works(data):
    case = Case(
        evidence=[Fact(*fact) for fact in data["evidence"]],
        statements=[Fact(*fact) for fact in data["statements"]],
        travel=[tuple(entry) for entry in data["travel"]]
    )
    planted_lie = Fact(*data["lies"][0])
    return find_lies_csp(case) == [(planted_lie,)]

def generate(n, seed=0):
    rng = random.Random(seed)
    output_path = Path("cases/generated")
    output_path.mkdir(parents=True, exist_ok=True)
    kept = tried = 0
    while kept < n:
        tried += 1
        data = make_case(rng, name=f"gen_{kept:04d}")
        # quality check the generated case
        if works(data):
            (output_path / f"{data['name']}.json").write_text(json.dumps(data, indent=2))
            kept += 1
    print(f"kept {kept} of {tried} generated cases")

if __name__ == "__main__":
    start= time.perf_counter()
    generate(20)
    print(f"took {time.perf_counter() - start:.2f} seconds")