'''
    compares every statement with each piece of evidence
'''
def find_contradictions_baseline(case):
    found = []
    for s in case.statements:
        for e in case.evidence:
            if s.person == e.person and s.time == e.time and s.place != e.place:
                found.append((s, e))
    return found