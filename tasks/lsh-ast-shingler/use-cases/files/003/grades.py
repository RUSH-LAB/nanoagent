PASS = 70
scores = {"ana": 91, "ben": 78, "cho": 85}
cutoffs = {"A": PASS + 20, "B": PASS + 10, "C": PASS}

letters = {name: next(g for g, low in cutoffs.items() if s >= low) for name, s in scores.items()}
passed = [name for name in letters if letters[name] != "C"]
print(letters, passed)
