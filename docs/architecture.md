# Architecture
This doc covers the codebase and architectural design choices in detail. It explains the project's implementation in approximately the order of development.\
You do not need to read this unless you require additional information outside of the commented code.

## Objective
Courtroom deduction simulators challenge players to find contradictions between factual evidence and witness claims. This project approaches courtroom deduction as a logical reasoning problem with two main elements: evidence and statements. The goal is to develop a program that can generate and solve deduction cases using AI methods.

## Foundation
**Cases** are represented as a class in `case.py`. The primary components are **evidence** and **statements**, both of which are a collection of the **Fact** class in `case.py`. Evidence are considered to be truthful, whereas statements can contain lies. Cases also consist of a known list of **travel** times between two locations and a collection of **witnesses** who act as the source of statements. Finally, each case has its own answer key as **lies**.\
Facts are comprised of four properties: the **person** whom the fact involves, the **time** the fact took place, the **place** the fact was located, and the **source** from which the fact originated from.\
Witnesses are comprised of two properties: their **name** and their **reliability**.

## Methods
### 1. Solver
#### `solver/solver.py`
This method is the most basic of the solvers. It handles cases where a statement directly contradicts a piece of evidence.\
`find_contradictions_baseline(case)` compares every statement in a case to every piece of evidence of said case. If a piece of evidence has the same person and the same time, but it has a different place, the function adds that (statement, evidence) pair to a list of contradictions to return.\
`travel_minutes(case, a, b)` checks if there is a time constraint between two places. It iterates through the case's list of known travel times and checks if there exists the two given places has a known time constraint. Otherwise, there is no time constraint between the two places.\
`find_lies(case, consistent)` looks for the smallest group of statements that can be removed to make a case logically consistent. It systematically generates combinations of statements to remove, starting with one statement at a time and gradually increasing the number of removals. For each combination, it checks whether the remaining statements satisfy the consistency constraints. If so, the removed statements are recorded and returned. The function removed the minimum number of statements to make the case consistent.
#### `csp/csp.py`
This is an AI method that searches for an assignment of variables such that no constraints are broken. The variables, in this project, are `(person, time)` pairs and the domain are the different places. The constraints are the travel time between two locations, evidence, and statements.
`collect_places(case, facts)` obtains each place mentioned in a case. It handles places that are formatted like *!home* that indicate every location but home and *home|park* that indicate home or the park. It iterates through the statements and evidence of a case, noting down any places mentioned. Additionally, it also checks the travel list of a case.\
`allowed_places(place, all_places)` returns the set of permitted places. If a place is denoted as *!home*, the function returns all the places from `collect_places(...)` without *home*. When it encounters a place such as *home|park*, it adds both to a set. Finally, if the place provided just on its own, it returns just that place.\
`build_domains(case, facts)` constructs the CSP domains for hte case. Each variable reprsents a (person, time) pair, and its domain contains the permitted locations that person could occupy at that time. If a (person, time) pair already exists in the domain, the only values that are kept are ones that satisfy existing and new locations. This function ensures all places for a variable are satisfied simultaneously.\
`travel_ok(case, assignment, var, place)` checks whether putting a (person, time) pair at a specific location violates any travel time constraints. It compares the proposed assignment against the person's existing assignments and checks whether there is enough time to travel between the locations.\
`prune(case, domains, assignment, var, place)` performs forward checking by removing locations that are no longer reachable after an assignment. It examines other unassigned variables belonging to the same person and removes any locations that cannot be reached within the available time.\
`solve(case, domains, use_forward_checking, use_mrv, stats)` is the core CSP backtracking algorithm. It recursively assigns locations to unassigned (person, time) pairs while checking that each assignment satisfies the travel constraints. It can optionally use Minimum Remaining Values (MRV) to select the variable with the smallest domain and forward checking to eliminate impossible future assignments. If a valid assignment is found for every variable, it returns `True`. Ohterwise, it backtracks and eventually returns `False`. It also keeps track of the number of search nodes explored.\
`make_csp_checker(use_forward_checking=True, use_mrv=False)` creates a consistency checker that can be passed to the existing lie-detection solver.\
`find_lies_csp(case, use_forward_checking=True, use_mrv=True)` connects the CSP implementation to the existing lie-detection algorithm.
#### `logic/logic.py`
This is an AI method that turns evidence and statements into facts and applies logic rules.\
`fact_to_logic(facts)` converts the fact objects into tuples that can be processed by the logic rules. These are reprsented as ("at", person, time, place) or ("with", person, time, place) depending on how a person's location is presented (ex. Are they at a location or are they with another person?).\
`rule_travel(case, known)` derives new logical facs based on travel time constraints. For every known location fact, it checks other times and locations in the case. If a person would not have enough time to travel between two locations, it derives a `not_at` fact indicating that the person could not be at the other location at that time.\
`rule_with(case, known)` derives location facts from relationship statements. If person A is alleged to be with person B at a specific time, and either person is known to be at a location at that time, the function derives that the other person must also be at that location.\
`RULES` is the list of logical inference rules used. For now, it only includes travel time and relationship rules.\
`apply_rules_derive(case, facts)` repeatedly applies all the logical inference rules to a set of known facts until no new facts can be derived. Each iteration collects new conclusions, removes facts that are already known, and adds remaining conclusions to the known set. Once the rules do not produce new information, it returns the final complete set of derived facts.\
`has_place_clash(known)` checks the derived facts for contradictions involving a person's location. It detects whether someone has been assigned to two different locations at the same time or whetehr a person is simultaneously at and not at the same location. It returns `True` if a location clash is found and `False` otherwise.\
`is_consistent_logic` determines whether the case's evidence and proposed statements can all be true at the same time. It converts the facts into the logical representation, applies the inference rules to derive new facts, and then checks the resulting set for any location contradictions.\
`find_lies_logic(case)` connects the logic-based consistency checker to the existing lie-detection algorithm.
#### `bayes/bayes.py`
This is an AI method used to model each witness's truthfulness and each person's true location as hidden variables. It computs how likely each witness is to be telling the truth and the likelihood of a statement being false.\
`NOISE` represents the small probability that a witness's report differs from what they would normally report, even if they are truthful.\
`DEFAULT_RELIABILITY_WITNESS` sets the assumed reliability of a witness to a default value if it is not provided.\
`likelihood(allowed, place, correct_probability)` calculates how likely an observation is given a specific location. If said location is allowed, it returns the probability that the observation is correct. Otherwise, it returns the probability that the observation is incorrect.\
`reliability_of(case, name)` retrieves the reliability of a witness given their name. It returns the default reliability if the witness does not have one.\
`collect_observations(case, statements, places)` organizes the case's evidence and statements by the (person, time) pair they refer to. It converts the location descriptions into sets of allowed locations and stores evidence alongside its reliability. It separately records witness claims and their sources. It also creates an index connecting each original statement to its corresponding variable, witness, and allowed locations. `with:` relationships are not handled in this model.\
`analyze(case, statements=None)` performs the main Bayesian analysis to estimate witness reliability, possible locations, and the probability that each statement is a lie. It collects and organizes the observations. It considers every possible combination of witnesses being truthful or dishonest. For each combination, it calculates how likely the evidence and claims are under that assumption, taking witness reliability and observation noise into account. These likelihoods are used to calculate posterior probabilities for each witness's truthfulness and each person's possible location. Finally, it uses the location probabilities to estimate the probability that each claim is false. It returns the witness trust probabilities, location probabilities, and statement lie probabilities.\
`bayes_suspects(case, threshold=0.5)` runs `analyze(case)` and retrieves the probability that a statement is a lie. It keeps track of how many times a (person, time) pair is seen. It returns a filtered set of *suspicious* statements whose lie probability exceeds a threshold and was observed more than once.

### `generator.py`
Generates random cases.\
`make_travel(rng)` generates random travel times every pair of locations. It selects a random travel time of 30, 45, or 60 minutes.\
`travel_between(travel_table, place_a, place_b)` searches the travel table for the travel time between places a and b. Order does not matter.\
`make_case(rng, n_people, n_times, name)` constructs a case. It selects random people and times. It generates a random location for every person at every selected time. This creates the true story. A subset of the true story is selected to be the evidence. Statements are created that agree with the story. One of the statements is deliberately fabricated into a lie.\
`works(data)` converts the dictionary into the project's `Case` and `Fact` objects. It passes the case to `find_lies_csp()` to determine whether the CSP solver identifies the planted lie.\
`generate(n, seed)` generates and saves *n* valid cases. Only valid cases are written to JSON files.

## Testing + Validation
### `experiments.py`
This is an experimental evaluation and benchmarking script.\
`flatten(fixes)` combines multiple groups of suspecte lies into one set.\
`run_folder(folder, group, solvers)` evaluates every JSOn case in a specified folder.\
`summarize(df)` takes individual results generated by `run_folder()` and groups them by *case group*, *lie type*, and *solver*.\
`csp_ablation_study(cases)` examines and compares three CSP configurations: plain backtracking, forward checking, and minimum remaining value. The explored search nodes and execution time are recorded.\
`logic_ablation_study(cases)` investigates the contribution of each individual logical rule. It creates configurations containing all logical rules, all rules except the first, and all rules except the secon. Each configuration is measured against the same handwritten cases. It records the solver's ability to detect contradictions.\
`chart_catch_rate(summary)` generates a chart to compare catch rates of the four solvers on generated cases.\
`chart_nodes(ablation)` generates a bar chart comparing the total number of search nodes explored by the three CSP configurations.