import argparse
import random
from pathlib import Path
from utils.case import load_case
from solver.solver import find_contradictions_baseline, find_lies
from csp.csp import find_lies_csp, make_csp_checker
from logic.logic import find_lies_logic
from utils.helper import minutes_to_time
from bayes.bayes import analyze, DEFAULT_RELIABILITY_WITNESS, reliability_of
import time

def format_fact(fact):
    tag = f"[{fact.source}] " if fact.source else ""
    return f"{tag}{fact.person:6} {minutes_to_time(fact.time)}  {fact.place}"

def print_case(case):
    print(f"\nCASE: {case.name}")
    print(f"\nEVIDENCE:")
    if not case.evidence:
        print(" (none)")
    for fact in case.evidence:
        print("  " + format_fact(fact))
    print()
    print("STATEMENTS")
    for i, fact in enumerate(case.statements, 1):
        print(f"  {i}. " + format_fact(fact))
    for place_a, place_b, minutes in case.travel:
        print(f"TRAVEL  {place_a} <-> {place_b}: {minutes} min")

# each solver's output into printable line
def describe_baseline(case):
    found = sorted({format_fact(s) for s, _ in find_contradictions_baseline(case)})
    return "suspect -> " + "; ".join(found) if found else "no contradiction found"

# csp + logic
def describe_fixes(fixes):
    if fixes is None:
        return "evidence contradicts itself"
    if not fixes:
        return "no contradiction found"
    if len(fixes) == 1:
        return "suspect -> " + "; ".join(format_fact(suspect) for suspect in fixes[0])
    # several suspects found - can't tell which one is a lie
    options = [" + ".join(format_fact(suspect) for suspect in fix) for fix in fixes]
    return "clash detected, uncertain who: " + " OR ".join(options)

def describe_bayes(case, threshold=0.5, tolerance=1e-6):
    result = analyze(case)
    probs = result["lie_probability"]
    suspects = [fact for fact, p_lie in result["lie_probability"] if p_lie > threshold]
    if suspects:
        return "suspect -> " + "; ".join(format_fact(suspect) for suspect in suspects)
    ties = [f for f, p in probs if abs(p-threshold) <= tolerance]
    if ties:
        return "tie, equal reliability so can't pick: " + " OR ".join(format_fact(t) for t in ties)
    return "no statement is more likely false than true"

# run baseline, csp, and logic solvers on the case
def run_solvers(case):
    return {
        "baseline": describe_baseline(case),
        "csp": describe_fixes(find_lies_csp(case)),
        "logic": describe_fixes(find_lies_logic(case)),
        "bayes": describe_bayes(case)
    }

# run all solvers on one case sent from args
def cmd_solve(args):
    case = load_case(args.file)
    print_case(case)
    print()
    for name, result in run_solvers(case).items():
        print(f"{name:9}: {result if result else 'no contradiction found'}")
    print("\nANSWER KEY:", "; ".join(format_fact(fact) for fact in case.lies) if case.lies else "no lies")

# allow user to play a generated case
def cmd_play(args):
    # chooses random case from generated cases
    files = sorted(Path("cases/generated").glob("*.json"))
    if not files:
        raise SystemExit("no generated cases found. run the generator first.")
    case = load_case(random.choice(files))
    print_case(case)
    while True:
        try:
            pick = int(input("\nWhich statement is the lie? (number) "))
            if 1 <= pick <= len(case.statements):
                break
        except ValueError:
            pass
        print(f"Please enter a number from 1 to {len(case.statements)}.")
    # convert to list index-based numbers
    guess = case.statements[pick - 1]
    print("Your guess has been saved.", end="", flush=True)
    # a fake loading dot dot dot moment for dramatic effect
    print()
    for _ in range(3):
        time.sleep(1)
        print(".", end="", flush=True)
    print()
    print("You were correct!" if guess in case.lies else "You didn't quite get it.")
    print()
    for name, result in run_solvers(case).items():
        print(f"{name:9}: {result if result else 'no contradiction found'}")

# to show bayes net numbers for a case
def cmd_bayes(args):
    case = load_case(args.file)
    print_case(case)
    result = analyze(case)
    print("\nWITNESS TRUST (before -> after)")
    for name, posterior in sorted(result["trust"].items()):
        print(f"    {name:8} {reliability_of(case, name):.2f} -> {posterior:.2f}")
    print("\nCHANCE EACH STATEMENT IS FALSE")
    for fact, p_lie in sorted(result["lie_probability"], key=lambda pair: -pair[-1]):
        print(f"    {p_lie:5.0%} {format_fact(fact)}    (said by {fact.source or 'unknown'})")

# compare csp search variants using num search nodes visited
def cmd_nodes(args):
    cases = [load_case(path) for path in sorted(Path(args.folder).glob("*.json"))]
    print(f"{len(cases)} cases in {args.folder}\n")
    variants = [
        ("plain backtracking", False, False),
        ("forward checking", True, False),
        ("forward checking + MRV", True, True)
    ]
    for label, use_forward_checking, use_mrv in variants:
        checker = make_csp_checker(use_forward_checking, use_mrv)
        for case in cases:
            find_lies(case, consistent=checker)
        print(f"{label:24} nodes visited: {checker.stats['nodes']}")

def main():
    parser = argparse.ArgumentParser(description="COMP 3106 Courtroom Solver Demo")
    sub = parser.add_subparsers(required=True)
    p = sub.add_parser("solve", help="run all solvers on a case")
    p.add_argument("file")
    p.set_defaults(func=cmd_solve)
    p = sub.add_parser("play", help="guess the lie in a generated case")
    p.set_defaults(func=cmd_play)
    p = sub.add_parser("bayes", help="show Bayesian network probabilities for a case")
    p.add_argument("file")
    p.set_defaults(func=cmd_bayes)
    p = sub.add_parser("nodes", help="comapre csp search variants on a folder")
    p.add_argument("folder")
    p.set_defaults(func=cmd_nodes)
    args = parser.parse_args()
    args.func(args)

if __name__ == "__main__":
    main()