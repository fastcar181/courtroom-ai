import argparse
import random
from pathlib import Path
from utils.case import load_case
from solver.solver import find_contradictions_baseline
from csp.csp import find_lies_csp
from logic.logic import find_lies_logic
from utils.helper import minutes_to_time
from bayes.bayes import analyze, DEFAULT_RELIABILITY_WITNESS

def format_fact(fact):
    return f"[{fact.source}] {fact.person:6} {minutes_to_time(fact.time)}  {fact.place}"

def suspects(fixes):
    return sorted({format_fact(s) for fix in (fixes or []) for s in fix})

# run baseline, csp, and logic solvers on the case
def run_solvers(case):
    return {
        "baseline": sorted({format_fact(s) for s, _ in find_contradictions_baseline(case)}),
        "csp": suspects(find_lies_csp(case)),
        "logic": suspects(find_lies_logic(case)),
    }

def print_case(case):
    print(f"\nCASE: {case.name}\n\nEVIDENCE")
    for fact in case.evidence:
        print("  " + format_fact(fact))
    print("STATEMENTS")
    for i, fact in enumerate(case.statements, 1):
        print(f"  {i}. " + format_fact(fact))
    for place_a, place_b, minutes in case.travel:
        print(f"TRAVEL  {place_a} <-> {place_b}: {minutes} min")

# solves a specific case
def cmd_solve(args):
    case = load_case(args.file)
    print_case(case)
    print()
    for name, found in run_solvers(case).items():
        print(f"{name:9}: {found if found else 'no contradiction found'}")
    print("answer key:", [format_fact(fact) for fact in case.lies])

# allow user to play
def cmd_play(args):
    # chooses random case from generated cases
    path = random.choice(sorted(Path("cases/generated").glob("*.json")))
    case = load_case(path)
    print_case(case)
    pick = int(input("\nWhich statement is the lie? (number) "))
    # convert to list index-based numbers
    guess = case.statements[pick - 1]
    print("You were RIGHT!" if guess in case.lies else "You were not quite there.")
    for name, found in run_solvers(case).items():
        print(f"{name:9}: {found if found else 'no contradiction found'}")

def cmd_bayes(args):
    case = load_case(args.file)
    print_case(case)
    result = analyze(case)
    print("\nWITNESS TRUST (before -> after)")
    for name, p in sorted(result["trust"].items()):
        before = case.witnesses[name].reliability if name in case.witnesses else DEFAULT_RELIABILITY_WITNESS
        print(f"    {name:8} {before:.2f} -> {p:.2f}")
    print("\nCHANCE EACH STATEMENT IS FALSE")
    for fact, p in sorted(result["lie_probability"], key=lambda pair: -pair[-1]):
        print(f"    {p:5.0%} {format_fact(fact)}    (said by {fact.source or 'unknown'})")

parser = argparse.ArgumentParser()
sub = parser.add_subparsers(required=True)
p = sub.add_parser("solve")
p.add_argument("file")
p.set_defaults(func=cmd_solve)
p = sub.add_parser("play")
p.set_defaults(func=cmd_play)
p = sub.add_parser("bayes")
p.add_argument("file")
p.set_defaults(func=cmd_bayes)
args = parser.parse_args()
args.func(args)