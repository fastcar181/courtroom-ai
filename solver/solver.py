from itertools import combinations

# compares every statement with each piece of evidence to find direct contradictions/lies
def find_contradictions_baseline(case):
    found = []
    for s in case.statements:
        for e in case.evidence:
            if s.person == e.person and s.time == e.time and s.place != e.place:
                found.append((s, e))
    return found

# checks the time to get from place a to place b (or vice versa) using info from case (travel property)
def travel_minutes(case, a, b):
    # if places a and b are the same, there's no travel time
    if a == b:
        return 0
    # check each noted travel time from case
    # in the form of (place a, place b, minutes to travel between a and b)
    for x, y, minutes in case.travel:
        # if matching set found, the travel minutes constraint is found
        if {x, y} == {a, b}:
            return minutes
    return 0 # otherwise no constraint

# returns the suspected contradictions/lies by removing statements + checking if the case is consistent; [] if no contradictions found
def find_lies(case, consistent):
    statements = case.statements
    if consistent(case, statements):
        return []
    # find smallest group of statements to remove to make case consistent
    for i in range(1, len(statements) + 1):
        fixes = []
        # generate every possible combination of i statements to remove
        for drop in combinations(statements, i):
            kept = [s for s in statements if s not in drop]
            # if case is consistent, the removed i statements were the problem
            if consistent(case, kept):
                fixes.append(drop)
        # return minimum number of removals
        if fixes:
            return fixes
    return None