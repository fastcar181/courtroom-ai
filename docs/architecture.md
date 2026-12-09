# Architecture
This doc covers the codebase and architectural design choices in detail. It explains the project's implementation in approximately the order of development.

## Components

### 0. Utils

#### Case
**Cases** are represented as a class in `case.py`. Cases are made up of **Facts**, in the form of a list of Facts as evidence, a list of Facts as witness statements, a list of Facts as the planted lies, and a list of travel times between places.

### 1. Solver

#### Baseline
`solver/solver.py` is the most basic of the four solvers. This solves cases where a statement directly contradicts a piece of evidence. For example, Person A claims to be at home at midnight, but there exists evidence of Person A being at school at midnight. This solver compares every witness statement directly against each piece of evidence and flags any that disagree about the same person at the same time.

#### Constraint Satisfaction Problem (CSP)
`csp/csp.py` is an AI method used to assign values to variables while ensuring constraints and rules are not broken. It treats each (person, time) pair as an unknown with a set of possible places. It searches for a consistent set of locations that satisfies the evidence, statements, and travel-time constraints. It flags statements whose removal makes the search succeed.

#### Logic
`logic/logic.py` is an AI method that turns evidence and statements into facts and applies rules like travel time and handles "was with" alibis repeatedly until nothing new can be derived. It checks the derived facts for any contradictions.

#### Bayesian Network
`bayes/bayes.py` is an AI method used to model each witness's truthfulness and each person's true location as hidden variables. It computs how likely each witness is to be telling the truth and the likelihood of a statement being false.

### 2. Generator

#### Generator
`generator.py` invents a true story, derives evidence and truthful statements from it, plants one lie, and keeps the case only if the CSP solver can find the planted lie.

## Testing + Validation

### Experiments