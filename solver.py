'''
    this function compares every statement with each piece of evidence to find direct contradictions
'''
def find_contradictions_baseline(case):
    found = []
    for s in case.statements:
        for e in case.evidence:
            if s.person == e.person and s.time == e.time and s.place != e.place:
                found.append((s, e))
    return found

'''
    this function checks the time to get from place a to place b (or vice versa)
    using info from case
'''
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

'''
    this function builds domains
    one variable for each (person, time) pair and the possible places for each variable
    input: facts (evidence + statements)
'''
def domains(facts):
    places = {f.place for f in facts}
    d = {}
    for f in facts:
        key = (f.person, f.time)
        d.setdefault(key, set(places))
        d[key] &= {f.place}
    return d

'''
    this function checks that putting "var" in "place" does not clash in other places a person has been put
'''
def travel_ok(case, assignment, var, place):
    person, time = var
    for (person2, time2), place2 in assignment.items():
        # if time gap smaller than travel time, it is impossible to have occurred
        if person2 == person and abs(time - time2) < travel_minutes(case, place, place2):
            return False
    return True

'''
    this function gives every variable a place without breaking a rule
'''
def backtrack(case, domains, assignment):
    if len(assignment) == len(domains):
        return True
    # pick unassigned variable
    var = next(v for v in domains if v not in assignment)
    for place in domains[var]:
        if travel_ok(case, assignment, var, place):
            assignment[var] = place
            if backtrack(case, domains, assignment):
                return True
            del assignment[var]
    return False