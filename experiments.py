import csv
import json
import random
import time
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
from utils.case import load_case
from solver.solver import find_contradictions_baseline, find_lies
from csp.csp import find_lies_csp, make_csp_checker
from logic.logic import find_lies_logic
from bayes.bayes import analyze
from generator import make_case
import logic.logic as logic_module

RESULTS = Path("results")
RESULTS.mkdir(exist_ok=True)
SEED = 148

def flatten(fixes):
    # combines all group of suspects into one flattened set
    return {suspect for fix in (fixes or []) for suspect in fix}

# each solver that accepts a case and returns a set of suspected lies/contradictions
SOLVERS = {
    "baseline": lambda c: {statement for statement, _ in find_contradictions_baseline(c)},
    "csp": lambda c: flatten(find_lies_csp(c)),
    "logic": lambda c: flatten(find_lies_logic(c)),
    "bayes": lambda c: {fact for fact, p_lie in analyze(c)["lie_probability"] if p_lie > 0.05}
}

# evaluates every json file in a specified folder
def run_folder(folder, group, solvers=SOLVERS):
    rows = [] # store results
    # get all files ending in.json inside the folder
    for path in sorted(Path(folder).glob("*.json")):
        # retrieve the lie type (direct, indirect)
        lie_type = json.loads(path.read_text()).get("lie_type", "handwritten")
        case = load_case(path)
        lies = set(case.lies)
        # run each solver on the current case
        for name, solver in solvers.items():
            start = time.perf_counter()
            suspects = solver(case)
            seconds = time.perf_counter() - start # measure time for solver to complete
            # evaluation results
            rows.append({
                "group": group,
                "case": case.name,
                "lie_type": lie_type,
                "solver": name,
                "num_statements": len(case.statements),
                "num_lies": len(lies),
                "caught": len(lies & suspects), # find elements that appear in both sets
                "extra": len(suspects-lies), # find what's been identified as a lie but wasn't
                "exact": suspects == lies,
                "seconds": seconds
            })
    return rows

# group individual results from run_folder
def summarize(df):
    table = df.groupby(["group", "lie_type", "solver"]).agg(
        cases=("case", "count"),
        planted=("num_lies", "sum"),
        caught=("caught", "sum"),
        false_alarms=("extra", "sum"),
        exact_rate=("exact", "mean"),
        avg_ms=("seconds", lambda s: 1000*s.mean())
    ).reset_index()
    # proportions of actual lies solver managed to identify with guard to avoid division by 0
    table["catch_rate"] = (table.caught/table.planted).where(table.planted > 0)
    return table

# compare three csp configurations: plain backtracking, forward checking, forward checking + mrv
# record total search nodes explored and total execution time
def csp_ablation_study(cases):
    rows = []
    # go thru each csp variant
    # plain, fc, fc + mrv
    for label, forward_checking, mrv in [("plain", False, False), ("forward checking", True, False), ("forward checking + MRV", True, True)]:
        checker = make_csp_checker(forward_checking, mrv) # fresh checker for variant
        start = time.perf_counter()
        answers = [find_lies(case, consistent=checker) for case in cases] # run csp solver on each case
        # results from study
        rows.append({
            "variant": label,
            "nodes": checker.stats["nodes"], # total search nodes explored across all cases
            "seconds": time.perf_counter() - start, # total execution time across all cases
            "answers": str(answers)
        })
    assert len({row["answers"] for row in rows}) == 1, "csp variants bug" # each csp variant should produce the same answer
    return pd.DataFrame(rows).drop(columns="answers")

# investigates contribution of individual logical rules
def logic_ablation_study(cases):
    # save original list
    all_rules = list(logic_module.RULES)
    # create configs w/ all the rules and removing each rule indvidually
    configs = [("all rules", all_rules)] + [(f"without {rule.__name__}", [r for r in all_rules if r is not rule]) for rule in all_rules]
    rows = []
    try:
        for label, rules in configs:
            logic_module.RULES = rules
            planted = caught = extra = 0
            # evaluate current config against all cases
            for case in cases:
                lies, suspects = set(case.lies), flatten(find_lies_logic(case))
                planted += len(lies)
                caught += len(lies & suspects)
                extra += len(suspects - lies)
            rows.append({"rules": label, "caught": caught, "planted": planted, "false_alarms": extra})
    finally:
        # after experiment, restore original rules
        logic_module.RULES = all_rules
    return pd.DataFrame(rows)

# generate a chart comparing the catch rate of direct and
# indirect lies for each solver and group of cases
def chart_catch_rate(summary):
    gen = summary[(summary.group == "generated") & (summary.planted > 0)]
    pivot = gen.pivot(index="solver", columns="lie_type", values="catch_rate")
    pivot.plot(kind="bar", ylim=(0, 1.05), rot=0)
    plt.ylabel("fraction of planted lies caught")
    plt.title("Catch rate by solver and lie type (generated cases)")
    plt.tight_layout()
    plt.savefig(RESULTS / "catch_rate.png", dpi=150)
    plt.close()

def chart_nodes(ablation):
    ablation.plot(kind="bar", x="variant", y="nodes", legend=False, rot=0)
    plt.ylabel("search nodes visited")
    plt.title("csp search variants")
    plt.tight_layout()
    plt.savefig(RESULTS / "csp_nodes.png", dpi=150)
    plt.close()

if __name__ == "__main__":
    rows = run_folder("cases/handwritten", "handwritten") + run_folder("cases/generated", "generated")
    df = pd.DataFrame(rows)
    df.to_csv(RESULTS / "per_case.csv", index=False)
    summary = summarize(df)
    summary.to_csv(RESULTS / "summary.csv", index=False) # export summary
    print(summary.round(3).to_string(index=False))
    generated = [load_case(p) for p in sorted(Path("cases/generated").glob("*.json"))]
    handwritten = [load_case(p) for p in sorted(Path("cases/handwritten").glob("*.json"))]
    csp_ablation = csp_ablation_study(generated)
    logic_ablation = logic_ablation_study(handwritten)
    csp_ablation.to_csv(RESULTS / "csp_ablation.csv", index=False)
    print(csp_ablation)
    logic_ablation.to_csv(RESULTS / "logic_ablation.csv", index=False)
    print(logic_ablation)
    chart_catch_rate(summary)
    chart_nodes(csp_ablation)