# COMP 3106 Final Project: Courtroom AI
Author: Grace Le

## Overview
This is a terminal-based program that generates and solves courtroom cases using three AI methods: constraint satisfaction problem (CSP), logic, and Bayes network. Each case contains a list of evidence (what is considered true) and statements (claims that could be true or false). Please see `docs/architecture.md` for further details (if needed).

## Structure
### Methods
`bayes/` contains the implementation for Bayes network.\
`csp/` contains the implementation for CSP.\
`logic/` contains the implementation for logic.\
`solver/` contains the implementation for the baseline solver (not an AI method).
| Capability | Baseline | CSP | Logic | Bayes |
| --- | --- | --- | --- | --- |
| Statement vs evidence, same person and time | Yes | Yes | Yes | Yes |
| Statement vs statement (no evidence) | No | Yes | Yes | Yes |
| Travel-time constraints | No | Yes | Yes | No |
| `with:` relationships | No | No | Yes | No |
| `a\|b`statements | No | Yes | No | Yes |
| `!place` statements | No | Yes | Yes | Yes |
| Probabilities, witness reliability, evidence types | No | No | No | Yes |
| Names the single liar when it's a tie | No | No | No | Yes |

### Other
`cases/` contains the handwritten and generated court cases in their respective subdirectories. Refer to them for the general structure of a case in JSON format.\
`docs/` contains comprehensive documentation that are not required but would provide extra context.\
`tests/` contains unit and regression tests.\
`utils/` contains general files.

## Run
To run the application, make sure you are in the project's root folder. Make sure you install the requirements in a virtual environment with `pip install -r requirements.txt`.
### Generator
Run `python generator.py` which will generate a specified number of cases (defined in `generator.py`) and save them to `cases/generated`.\
NOTE: Run the generator first before running the demo and experiments since some use generated cases.
### Demo
Run `python demo.py solve CASE_PATH` where `CASE_PATH` is the file path of the case you want the agent to solve. For example, a valid call would be `python demo.py solve cases/handwritten/direct_lie.json`.\
Run `python demo.py play` which will select a random generated case for you to solve.\
Run `python demo.py bayes CASE_PATH` where `CASE_PATH` is the file path of the case you want to run the Bayes algorithm on. For example, a valid call would be `python demo.py bayes cases/handwritten/ranked_witnesses.json`.
### Experiments
Run `python experiments.py` which will output results and statistics to the terminal and save them to `results/`.

## Future Work
To expand on this project, there are a few features I would consider implementing in the future:
* **GUI**: I would like to implement a proper interface instead of the terminal. I would consider turning this into a short playable game with assets for evidence and witness statements as dialogue boxes.
* **NLP**: Generated dialogue and statements would make the cases much more dynamic and interesting. During development, I considered adding a `behaviour` property to witnesses. Ultimately, I didn't go through with it, but NLP would work well with a property that determines the witness's personality or behaviour (ex. Nervous, confident, suspicious, etc).
* **Simulation**: I recently saw a video of different AIs operating a civilization. I would like to potentially do something similar to that where different AIs are put in this courtroom setting. I would be curious to see how they would behave and their success rates. I imagine this kind of work would be most interesting with NLP for witness statements and dialogue.