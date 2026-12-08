# COMP 3106 Final Project

## Modes
### Solve
In your terminal, move into the project's root folder.
* Run `python demo.py solve CASE_PATH` where `CASE_PATH` is the exact file path of the case you want the agent to solve.
### Play
In your terminal, move into the project's root folder.
1. Generate the cases by running `python generator.py`. This saves 20 randomly-generated cases into the `cases/generated` directory.
2. Play by running `python demo.py play`. This picks one of the generated cases and displays it out for the user to spot the contradiction.