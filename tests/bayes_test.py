from utils.case import load_case
from bayes.bayes import analyze

HANDWRITTEN_DIRECTORY = "cases/handwritten"

result = analyze(case = load_case(f"{HANDWRITTEN_DIRECTORY}/ranked_witnesses.json"))
print(type(result))
print(result)
print(result["trust"])