from utils.case import load_case
from bayes.bayes import analyze

result = analyze(load_case("cases/ranked_witnesses.json"))
print(type(result))
print(result)
print(result["trust"])