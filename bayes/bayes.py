from collections import defaultdict
from itertools import product
from csp.csp import allowed_places, collect_places

NOISE = 0.02
DEFAULT_RELIABILITY_WITNESS = 0.50
EVIDENCE_RELIABILITY = {"photographic": 0.90, "physical": 0.80}
DEFAULT_RELIABILITY_EVIDENCE = 0.60

def likelihood(allowed, place, correct_probability):
    return correct_probability if place in allowed else 1 - correct_probability

def reliability_of(case, name):
    witness = case.witnesses.get(name)
    return witness.reliability if witness else DEFAULT_RELIABILITY_WITNESS

# group facts
def collect_observations(case, statements, places):
    place_set = set(places)
    by_variable = defaultdict(lambda: {"evidence": [], "claims": []})
    witness_names = set()
    claim_index = []
    for fact in case.evidence:
        # logic handles relationships
        if fact.place.startswith("with:"):
            continue
        q = EVIDENCE_RELIABILITY.get(fact.source, DEFAULT_RELIABILITY_EVIDENCE)
        by_variable[(fact.person, fact.time)]["evidence"].append((allowed_places(fact.place, place_set), q))
    for i, fact in enumerate(statements):
        if fact.place.startswith("with:"):
            continue
        name = fact.source or f"anonymous_{i}"
        allowed = allowed_places(fact.place, place_set)
        var = (fact.person, fact.time)
        witness_names.add(name)
        by_variable[var]["claims"].append((name, allowed))
        claim_index.append((fact, var, name, allowed))
    return by_variable, sorted(witness_names), claim_index

def analyze(case, statements=None):
    statements = case.statements if statements is None else statements
    places = sorted(collect_places(case, case.evidence + statements))
    by_variable, witness_names, claim_index = collect_observations(case, statements, places)
    prior_place = 1/len(places)
    total = 0.0
    truthful_mass = {name: 0.0 for name in witness_names}
    place_mass = {v: {x: 0.0 for x in places} for v in by_variable}
    for config in product([True, False], repeat=len(witness_names)):
        truthful = dict(zip(witness_names, config))
        weight = 1.0
        for name in witness_names:
            r = reliability_of(case, name)
            weight *= r if truthful[name] else 1 - r
        per_variable = {}
        for var, obs in by_variable.items():
            scores = {}
            for place in places:
                score = prior_place
                for allowed, q in obs["evidence"]:
                    score *= likelihood(allowed, place, q)
                for name, allowed in obs["claims"]:
                    correct_probability = 1 - NOISE if truthful[name] else NOISE
                    score *= likelihood(allowed, place, correct_probability)
                scores[place] = score
            z = sum(scores.values())
            per_variable[var] = (scores, z)
            weight *= z
        total += weight
        for name in witness_names:
            if truthful[name]:
                truthful_mass[name] += weight
        for var, (scores, z) in per_variable.items():
            for place in places:
                place_mass[var][place] += weight * scores[place]/z
    trust = {n: m/total for n, m in truthful_mass.items()}
    place_posterior = {v: {x: m/total for x, m in d.items()} for v, d in place_mass.items()}
    lie_probability = []
    for fact, var, name, allowed in claim_index:
        p_true = sum(place_posterior[var][x] for x in allowed)
        lie_probability.append((fact, 1-p_true))
    return {"trust": trust, "place": place_posterior, "lie_probability": lie_probability}
        