from solver import travel_minutes

# variable for each (person, time) and possible places/locations for each
# input: facts (evidence + statements)
def build_domains(facts):
    places = {f.place for f in facts}
    d = {}
    for f in facts:
        key = (f.person, f.time)
        d.setdefault(key, set(places))
        d[key] &= {f.place}
    return d

# checks that putting "var" in "place" does not clash in other places a person has been put
def travel_ok(case, assignment, var, place):
    person, time = var
    for (person2, time2), place2 in assignment.items():
        # if time gap smaller than travel time, it is impossible to have occurred
        if person2 == person and abs(time - time2) < travel_minutes(case, place, place2):
            return False
    return True

# gives every variable a place without breaking a rule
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

# checks whether evidence + statements can be consistent/true together
def is_consistent(case, statements):
    ds = build_domains(case.evidence + statements)
    # empty domain check
    if any(len(ds) == 0 for d in ds.values()):
        return False
    return backtrack(case, ds, {})