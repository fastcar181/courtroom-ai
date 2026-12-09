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

RESULTS = Path("results")
RESULTS.mkdir(exist_ok=True)
SEED = 148

def flatten(fixes):
    return {suspect for fix in (fixes or []) for suspect in fix}

SOLVERS = {
    "baseline": lambda c: {statement for statement, _ in find_contradictions_baseline(c)},
    "csp": lambda c: flatten(find_lies_csp(c)),
    "logic": lambda c: flatten(find_lies_logic(c)),
    "bayes": lambda c: {fact for fact, p_lie in analyze(c)["lie_probability"] if p_lie > 0.05}
}

def run_folder(folder, group, solvers=SOLVERS):
    rows = []
    for path in sorted(Path(folder).glob("*.json")):
        lie_type = json.loads(path.read_text()).get("lie_type", "handwritten")
        case = load_case(path)
        lies = set(case.lies)
        for name, solver in solvers.items():
            start = time.perf_counter()
            suspects = solver(case)
            seconds = time.perf_counter() - start
            rows.append({
                "group": group,
                "case": case.name,
                "lie_type": lie_type,
                "solver": name,
                "num_statements": len(case.statements),
                "num_lies": len(lies),
                "caught": len(lies & suspects),
                "extra": len(suspects-lies),
                "exact": suspects == lies,
                "seconds": seconds
            })
    return rows

def summarize(df):
    table = df.groupby(["group", "lie_type", "solver"]).agg(
        cases=("case", "count"),
        planted=("num_lies", "sum"),
        caught=("caught", "sum"),
        false_alarms=("extra", "sum"),
        exact_rate=("exact", "mean"),
        avg_ms=("seconds", lambda s: 1000*s.mean())
    ).reset_index()
    table["catch_rate"] = (table.caught/table.planted).where(table.planted > 0)
    return table

rows = run_folder("cases/handwritten", "handwritten") + run_folder("cases/generated", "generated")
df = pd.DataFrame(rows)
df.to_csv(RESULTS / "per_case.csv", index=False)
summary = summarize(df)
summary.to_csv(RESULTS / "summary.csv", index=False)
print(summary.round(3).to_string(index=False))