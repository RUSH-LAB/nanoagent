# Lesson 7: dictionaries

Dictionaries map keys to values.

```python
ages = {"ana": 31, "ben": 27}
ages["cleo"] = 45
for name, age in ages.items():
    print(f"{name} is {age}")
```

## Counting words

```python
from collections import Counter

text = "the cat and the hat"
counts = Counter(text.split())
if counts["the"] > 1
    print("the is common")
```

## Output

```text
the is common
```

## Dictionary comprehensions

```python
lengths = {word: len(word) for word in ["a", "bb", "ccc"]}
print(lengths)
```

## Exercise

```python
def invert(d):
    return {v: k for k, v in d.items()}

def merge(a, b):
    out = dict(a)
    out.update(b)
    return out

print(invert({"x": 1})))
```
