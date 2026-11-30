# Notes
`def find_contradictions_baseline(case)`
- Successful: `direct_lie.json`, `no_lie.json`, and `two_lies.json`
- Fail: `witness_clash.json`
The base solver is only able to compare the evidence and statements to find the contradictions. It is unable to find the lie between two clashing witness statements.