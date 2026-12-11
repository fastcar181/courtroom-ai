from collections import defaultdict, Counter
from itertools import product
from csp.csp import allowed_places, collect_places
from utils.case import EVIDENCE_TYPES, DEFAULT_RELIABILITY_EVIDENCE

NOISE = 0.02
DEFAULT_RELIABILITY_WITNESS = 0.80

# calculates likelihood of an observation given a hypothesized location
# ensure hypothesized location is allowed. if yes, returns probability that location is correct - otherwise, returns probability it is wrong
def likelihood(allowed, place, correct_probability):
    return correct_probability if place in allowed else 1 - correct_probability

# gets reliability of a witness or default
def reliability_of(case, name):
    witness = case.witnesses.get(name)
    return witness.reliability if witness else DEFAULT_RELIABILITY_WITNESS

# organizes evidence + statements into groups based on (person, time)
def collect_observations(case, statements, places):
    place_set = set(places)
    # each (person, time) pair stores its associated evidence and statements
    by_variable = defaultdict(lambda: {"evidence": [], "claims": []})
    witness_names = set()
    # stores references to original statements and their associated info (for lie prob calcs)
    claim_index = []
    # process evidence of a case first
    for fact in case.evidence:
        # statements involving with: relationships are skipped in the bayesian model here
        if fact.place.startswith("with:"):
            continue
        # retrieve the reliability of evidence
        q = EVIDENCE_TYPES.get(fact.source, DEFAULT_RELIABILITY_EVIDENCE)
        # store each evidence as (allowed locations, evidence reliability)
        by_variable[(fact.person, fact.time)]["evidence"].append((allowed_places(fact.place, place_set), q))
    # go through each witness claim
    for i, fact in enumerate(statements):
        # skip with: relationships again...
        if fact.place.startswith("with:"):
            continue
        # identify who made the claim
        name = fact.source or f"anonymous_{i}"
        # convert the alleged location into set of allowed locations
        allowed = allowed_places(fact.place, place_set)
        var = (fact.person, fact.time)
        # add witness to set
        witness_names.add(name)
        # the claims stores the witness name and allowed locations
        by_variable[var]["claims"].append((name, allowed))
        # add (statement, (person, time), witness name, allowed places)
        claim_index.append((fact, var, name, allowed))
    # return grouped observations, witnesses, and claim info
    return by_variable, sorted(witness_names), claim_index

# bayesian inference function 
def analyze(case, statements=None):
    statements = case.statements if statements is None else statements
    places = sorted(collect_places(case, case.evidence + statements))
    by_variable, witness_names, claim_index = collect_observations(case, statements, places)
    # equal probability to each location initially
    prior_place = 1/len(places)
    # accumulates the total probability weight across every possible witness config
    total = 0.0
    # stores accumulated prob weight of configs where each witness is "truthful"
    truthful_mass = {name: 0.0 for name in witness_names}
    # stores accumulated prob mass for each possible location of every (person, time) pair
    place_mass = {v: {x: 0.0 for x in places} for v in by_variable}
    # enumerate every possible combination of witnesses being truthful or lying
    # generates 2^n configs
    for config in product([True, False], repeat=len(witness_names)):
        # associate each witness with their assumed truth state in current config
        truthful = dict(zip(witness_names, config))
        weight = 1.0
        # calculate prior prob of current witness config
        for name in witness_names:
            # get reliability of witness
            r = reliability_of(case, name)
            # if witness truthful, multiply by r, otherwise multiply by 1-r
            # assumes witness initial truthfulness states are independent
            weight *= r if truthful[name] else 1 - r
        # stores: location scores and normalization values for each (person, time) in config
        per_variable = {}
        # evaluate possible locations for each variable
        for var, obs in by_variable.items():
            scores = {} # unnormalized
            for place in places:
                score = prior_place # start w/ prior prob
                # get all evidence associated with this var
                for allowed, q in obs["evidence"]:
                    # multiply by likelihood of observing evidence if person was at hypothesized place
                    score *= likelihood(allowed, place, q)
                # get all claims associated with this var
                for name, allowed in obs["claims"]:
                    # how likely witness is to make a correct statement in this configuration
                    # truthful: 1 - noise
                    # lying: noise
                    correct_probability = 1 - NOISE if truthful[name] else NOISE
                    # update location score with this likelihood
                    score *= likelihood(allowed, place, correct_probability)
                # save unnormalized score for this place
                scores[place] = score
            # calculate normalization constant
            z = sum(scores.values())
            # save scores and normalization for later
            per_variable[var] = (scores, z)
            # incorporate var's total likelihood into current witnesss config weight
            weight *= z
        # add current config weight to total
        total += weight
        # accumulate prob mass for truthful witnesses
        for name in witness_names:
            # where witness is truthful, contribute to truthful prob mass
            if truthful[name]:
                truthful_mass[name] += weight
        # accumulate prob mass for possible locations
        for var, (scores, z) in per_variable.items():
            for place in places:
                # normalize location score within this var to get
                # conditional prob under current witness config
                # multiplies by config's weight so that more probable configs contribute more
                place_mass[var][place] += weight * scores[place]/z
    # calculate posterior prob that each witness is truthful
    # divides their truthful prob mass by total prob mass of all configs
    trust = {n: m/total for n, m in truthful_mass.items()}
    # calculate posterior prob of each possible location for each (person, time) pair
    place_posterior = {v: {x: m/total for x, m in d.items()} for v, d in place_mass.items()}
    # probability that each statement is a lie
    lie_probability = []
    for fact, var, name, allowed in claim_index:
        # calculate prob that person's actual location belongs to set of locations allowed
        # sum of posterior probs of all locations consistent with the claim
        p_true = sum(place_posterior[var][x] for x in allowed)
        lie_probability.append((fact, 1-p_true))
    return {"trust": trust, "place": place_posterior, "lie_probability": lie_probability}

def bayes_suspects(case, threshold=0.5):
    # retrieve the lie probability of each statement
    probs = analyze(case)["lie_probability"]
    # count how many observations exist for each person at each time
    # count evidence observations
    seen = Counter((f.person, f.time) for f in case.evidence)
    # include witness statements
    seen.update((f.person, f.time) for f, _ in probs)
    # return statements whose lie probability exceeds the threshold if more than one observation exists for that (person, time)
    return {f for f, p in probs if p > threshold + 1e-6 and seen[(f.person, f.time)] > 1}