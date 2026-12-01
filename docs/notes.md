# Notes
## Foundation
**Base solver** `def find_contradictions_baseline(case)`:\
*Successful*: `direct_lie.json`, `no_lie.json`, and `two_lies.json`\
*Fail*: `witness_clash.json`, `indirect_lie.json`\
The base solver is only able to compare the evidence and statements to find the contradictions. It is unable to find the lie between two clashing witness statements.

## Constraint Satisfaction Problems (CSP)
Sources: https://inst.eecs.berkeley.edu/~cs188/textbook/csp/csps.html, https://www.geeksforgeeks.org/artificial-intelligence/constraint-satisfaction-problems-csp-in-artificial-intelligence/ \
*Should fix*: `witness_clash.json`