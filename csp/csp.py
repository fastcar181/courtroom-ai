from solver.solver import travel_minutes, find_lies

def collect_places(case, facts):
    # get each place mentioned in case
    # needed for statements like !park = everywhere except park
    known_places = set()
    for fact in facts:
        # skip "with:" statements since it does not name a place
        if fact.place.startswith("with:"):
            continue
        # lstrip("!") removes a leading "!", then split handles "a|b" options
        # remove leading "!" and split "placeA|placeB"
        known_places |= set(fact.place.lstrip("!").split("|"))
    # check travel table
    for place_a, place_b, _ in case.travel:
        known_places |= {place_a, place_b}
    return known_places

# turns place into set of places
# ex. "park|home" = {"park", "home"}
# ex. "home" = {"home"}
# ex. "!home" = every place except home
def allowed_places(place, all_places):
    # if !placeA, exclude placeA
    if place.startswith("!"):
        return all_places - {place[1:]}
    # if placeA|placeB, include both
    if "|" in place:
        return set(place.split("|"))
    return {place} # otherwise, it is just the place

# variable = (person, time) and domain = set of places person can be at that time
# input: facts = evidence + statements
def build_domains(case, facts):
    # ignore "with:" statements
    # only care about location statements
    facts = [f for f in facts if not f.place.startswith("with:")]
    # gather all possible locations for the case
    all_places = collect_places(case, facts)
    domains = {} # key: (person, time), value:
    for fact in facts:
        # determine the allowed places for each (person, time) pair in the clues
        variable_key = (fact.person, fact.time)
        allowed = allowed_places(fact.place, all_places)
        # if (person, time) pair already in domain, only keep clues that satisfy old and new clues
        if variable_key in domains:
            domains[variable_key] &= allowed
        # otherwise it's first fact for (person, time) pair
        else:
            domains[variable_key] = set(allowed)
    return domains

# checks that putting "var" in "place" does not clash in other places a person has been put
def travel_ok(case, assignment, var, place):
    person, time = var
    for (person2, time2), place2 in assignment.items():
        # if time gap smaller than travel time, it is impossible to have occurred
        if person2 == person and abs(time - time2) < travel_minutes(case, place, place2):
            return False
    return True

# forward checking
# remove impossible values
def prune(case, domains, assignment, var, place):
    person, time = var
    pruned_domains = {}
    for other_var, options in domains.items():
        other_person, other_time = other_var
        # skip variables that have been assigned or that belong to someone else
        if other_var in assignment or other_person != person:
            pruned_domains[other_var] = options
            continue
        # only keep places a person can reach in time
        remaining_options = {remaining_place for remaining_place in options if abs(time - other_time) >= travel_minutes(case, place, remaining_place)}
        if not remaining_options:
            return None # no valid place remains for this (person, time) pair
        pruned_domains[other_var] = remaining_options
    return pruned_domains

# core csp algorithm
def solve(case, domains, use_forward_checking, use_mrv, stats):
    def search(assignment, current_domains):
        stats["nodes"] += 1
        # if each variable has an assigned place, solution has been found
        if len(assignment) == len(current_domains):
            return True
        # pick next unassigned variable
        unassigned_vars = [v for v in current_domains if v not in assignment]
        # with mrv, choose the unassigned variable with the smallest domain
        if use_mrv:
            var = min(unassigned_vars, key=lambda v: len(current_domains[v]))
        # otherwise tke the first unassigned var
        else:
            var = unassigned_vars[0]
        for place in sorted(current_domains[var]):
            # if a travel rule is broken, skip
            if not travel_ok(case, assignment, var, place):
                continue
            assignment[var] = place
            # prune impossible options
            if use_forward_checking:
                next_domains = prune(case, current_domains, assignment, var, place)
            else:
                next_domains = current_domains
            if next_domains is not None and search(assignment, next_domains):
                return True
            del assignment[var]
        return False
    return search({}, domains)

def make_csp_checker(use_forward_checking=True, use_mrv=True):
    stats = {"nodes": 0}
    def checker(case, statements):
        # construct csp domains
        domains = build_domains(case, case.evidence + statements)
        # if a variable has an empty domain, statements are inconsistent
        if any(not options for options in domains.values()):
            return False
        # pass domains to csp solver
        return solve(case, domains, use_forward_checking, use_mrv, stats)
    checker.stats = stats
    return checker

# connect csp to existing lie solver
def find_lies_csp(case, use_forward_checking=True, use_mrv=True):
    return find_lies(case, consistent=make_csp_checker(use_forward_checking, use_mrv))