# Architecture
This doc covers the codebase and architectural design choices in detail. It explains the project's implementation in approximately the order of development.

## Case
**Cases** are represented as a class in the `case.py` file. **Facts** make up a Case, which are represented as a class with properties of a person, time, and place. Cases are comprised of a list of Facts as evidence, a list of Facts as witness statements, a list of Facts as the lies (answer key), and a list of travel times between places.

## Solver
`solver.py` includes methods for the most basic case solver. The most basic case to solve would be one where a statement directly contradicts evidence. For example, Person A claims to be at home at midnight, but there exists evidence of Person A being at school at midnight. This solver does not implement an AI method, and it simply checks each statement against the evidence.

## Constraint Satisfaction Problem (CSP)
**CSP** is an AI method used to assign values to variables while ensuring constraints and rules are not broken. In the context of this project, CSP is used to determine whether a (person, time) pair can be assigned a place value that does not break any existing pairings.

## Logic
