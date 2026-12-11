# Concepts
This doc is a detailed explanation of the concepts and methods used in this project. This doc is meant to be a representation of what I learned conceptually rather than specific implementation details. Please see `docs/architecture.md` for comprehensive details on the Python implementation.

## Constraint Satisfaction Problem (CSP)
### Description
Constraint Satisfaction Problems (CSPs) is a special kind of search problem. CSPs include three defining factors:
1. **Variables**: A set of *N* variables *X<sub>1</sub> ... X<sub>N</sub>* where each variable can take on **one** value from a set of values.
2. **Domain**: A set of *d* values *x<sub>1</sub> ... x<sub>d</sub>* which are the possible values a variable can take on.
3. **Constraints**: The defined restrictions on what variables can be assigned what values.

### Solution
CSPs use a **backtracking search** algorithm which uses a **depth-first search (DFS)** strategy. Assignment order doesn't change the answer. The search assigns one variable per level.

### Backtracking Improvements
1. **Forward Checking (FC)**: FC is an inference/filtering heuristic. Whenever a value is assigned to a variable *X<sub>i</sub>*, the domains of unassigned variables that share and violate a constraint are pruned. So, when a new variable is assigned a value, FC prunes the domains of unassigned variables. This prevents unnecessary backtracking. 
2. **Minimum Remaining Value (MRV)**: MRV is an ordering heuristic. When deciding which variable to assign next, the MRV policy chooses the unassigned variable with the fewest valid remaining values. This selected variable is more likely to run out of possible values and backtrack. The goal is to fail fast and catch dead ends early if a variable cannot be assigned.

### Examples
* **Sudoku**
* **N-Queens**: Place *N* queens on an *NxN* chessboard such that no two queens are attacking each other.
* **Map Colouring**: Each region is a variable, the set of colours is the domain, and the constraint is that no neighbouring regions can share the same colour.

### In this Project
* **Variables**: One per (person, time) pair, e.g. (alice, 15:00)
* **Domains**: The places that could be true. Evidence and statements narrow them (unary constraints): `home` means exactly home, `home|park` means either, and `!home` means anywhere except home.
* **Binary Constraint**: The same person at two times needs enough time to travel between two places.
* **Satisfiable or Not**: The CSP only answers whether all can be true at once to find *who* is potentially lying, `find_lies` removes statements in the smallest gorups first until CSP becomes satisfiable.
* **Structure**: Constraints only link one person's variables, so the problem splits into small independent puzzles.
* **Worked Example**: In `cases/handwritten/indirect_lie.json`, the evidence says alice was at the park at midnight. Alice claims she was home a quarter after midnight. It takes half an hour to go from the park to home. The domains are `(alice, 15:00) = {park}` and `(alice, 15:15) = {home}`. The time gap is 15 minutes, which is less than 30, so no assignment works and the case is inconsistent. Removin the statement makes it consistent, so that statement is a suspected contradiction. With forward checking, assigning the park at 15:00 immediately empties the 15:15 domain, so the dead end is found without searching deeper.

### Sources
https://inst.eecs.berkeley.edu/~cs188/textbook/csp/ \
https://www.geeksforgeeks.org/artificial-intelligence/constraint-satisfaction-problems-csp-in-artificial-intelligence/

## Logic
### Description
Logic represents what is known as *facts* then applies *if-then* rules to derive new facts. A contradiction is a derived set of facts that can't hold simultaneously. Here, facts are tuples such as `(at, alice, 15:00, park)` and `(with, alice, 15:00, bob)`.

### Solution
1. **Forward Chaining**: Forward Chaining is data-driven. Start with the known facts, apply every defined logic rule, add what's derived, and repeat until a fall pass adds nothing new. It terminates because the set of possible facts is finite and the known set only grows. 

### In this Project
* **Travel**: If a person A is at X at time , they can't be at Y at time t' when |t - t'| is less than the known trip time from X to Y.
* **With**: If A is with B at time t, A is wherever B is (and vice versa).
* **Clash**: The same person at two places at once, or a person being `at` and `not_at` the same place at a time t.
* **Worked Example 1**: `(at, alice, 15:00, park)` plus a 30-minute trip derives `(not_at, alice, 15:15, home)`. That conflicts with the statement `(at, alice, 15:15, home)`.
* **Worked Example 2**: `(at, bob, 15:00, park)` and `(with, alice, 15:00, bob)` derive `(at, alice, 15:00, park)` in the first pass. That derivation clashes with her claim of being at home.

### Sources
https://inst.eecs.berkeley.edu/~cs188/textbook/logic/

## Bayesian Network
### Description
Bayesian Networks is a probabilistic approach to reasoning under uncertainty. Rather than determining whether something is strictly true or false, it calculates the probability that a hypothesis is true given the available evidence. It uses **Bayes' Theorem**: $P(H|E) = \frac{P(E|H)P(H)}{P(E)}$ where:
* **P(H|E)**: The **posterior probability**, or the probability that a hypothesis is true given the evidence.
* **P(E|H)**: The **likelihood**, or the probability of observing the evidence if the hypothesis is true.
* **P(H)**: The **prior probability**, or the initial probability of the hypothesis before considering the evidence.
* **P(E)**: The **evidence probability**, which normalizes the result so that the posterior probabilities sum to 1.\
When new evidence is considered, the probability of each hypothesis is updated.

### Solution
1. **Prior Probabilities**: Assign initial probabilities to the possible hypotheses. These represent what is believed before considering the available observations.
2. **Likelihood**: Evaluate how likely each observation would be under each hypothesis.
3. **Posterior Probabilities**: Combine the prior probabilities and likelihoods using Bayes' theorem to obtain updated probabilities.
4. **Normalization**: Normalize the probabilities to form a valid probability distribution.
### In this Project
* **Reliability**: A witness and evidence's *reliability* is taken into account. Not everything is equally trustworthy. This allows the model to distinguish between reliable sources, unreliable sources, and unknown sources with a default reliability.
* **Hypotheses**: Each possible location of a (person, time) pair is treated as a hypothesis.
* **Prior**: Each possible location initially receives an equal prior probability, assuming no location is initially preferred.
* **Evidence**: Different categories of evidence contribute likelihoods based on its predefined reliability. More reliable evidence has a greater influence on the resulting probabilities.
* **Witness Reliability**: Each witness has a probability of being truthful.
* **Noise**: Witness staetments are not perfectly accurate. Adds uncertainty.
* **Worked Example**: Alice claims she was at home at 15:00, but a photograph suggests that she was at the park. There are two possible locations for Alice at 15:00: home or the park. Initially, the home and park probabilities are equally 0.5. Photographic evidence has a reliability of 0.98. Thus, the likelihood of observing this evidence is much higher if Alice was actually at the park. The model also considers Alice's witness reliability and whether she is telling the truth of lying. If Alice has a high reliability, her statement is likely to be correct. If she has a low reliability, her statement is likely incorrect. The model calculates the posterior probability that Alice was at the park or at home, the probability that Alice is truthful, and the probability that Alice's statement is a lie.

### Sources
https://inst.eecs.berkeley.edu/~cs188/textbook/bayes-nets/