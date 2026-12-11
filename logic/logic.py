from solver.solver import find_lies, travel_minutes

# converts fact objects to tuples for logic rules
def fact_to_logic(facts):
    out = set()
    for f in facts:
        if f.place.startswith("with:"):
            out.add(("with", f.person, f.time, f.place[5:]))
        elif f.place.startswith("!"):
            out.add(("not_at", f.person, f.time, f.place[1:]))
        elif "|" in f.place:
            continue
        else:
            out.add(("at", f.person, f.time, f.place))
    return out

# whether someone can be at a place at a separate time than given place and time
def rule_travel(case, known):
    facts = case.evidence + case.statements
    places = {f.place for f in facts}
    times = {f.time for f in facts}
    new = set()
    for kind, p, t, x in known:
        if kind != "at":
            continue
        for t2 in times:
            for y in places:
                if y!= x and abs(t - t2) < travel_minutes(case, x, y):
                    new.add(("not_at", p, t2, y))
    return new

# a being with b means a is wherever b is and vice versa
# derives "at" facts
def rule_with(case, known):
    new = set()
    for kind, a, t, b in known:
        if kind != "with":
            continue
        for k2, p, t2, x in known:
            if k2 == "at" and t2 == t:
                if p == b:
                    new.add(("at", a, t, x))
                if p == a:
                    new.add(("at", b, t, x))
    return new

RULES = [rule_travel, rule_with]

# apply rules over and over to derive new facts
def apply_rules_derive(case, facts):
    known = set(facts)
    while True:
        new = set()
        for rule in RULES:
            new |= rule(case, known)
        new -= known
        if not new:
            return known
        known |= new

# check for contradictions
def has_place_clash(known):
    seen = {}
    for kind, p, t, x in known:
        if kind == "at":
            if seen.setdefault((p, t), x) != x:
                return True
            if ("not_at", p, t, x) in known:
                return True
    return False

# can evidence + statements be true all at once?
# derives everything then looks for a clash
def is_consistent_logic(case, statements):
    known = apply_rules_derive(case, fact_to_logic(case.evidence + statements))
    return not has_place_clash(known)

# find suspected lies
def find_lies_logic(case):
    return find_lies(case, consistent=is_consistent_logic)