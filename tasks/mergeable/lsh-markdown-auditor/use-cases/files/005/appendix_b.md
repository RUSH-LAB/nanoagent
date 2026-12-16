# Appendix B: code listings

## Listing B.1

~~~python
import json

def load(path):
    with open(path) as f:
        return json.load(f)
~~~

## Listing B.2

````python
def show(rows):
    print("```")
    for row in rows:
        print(row)
```
    return len(rows)
````

## Listing B.3

```python
class Point:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def __repr__(self):
        return f"Point({self.x}, {self.y})"

    def dist(self, other):
        return ((self.x - other.x) ** 2 + (self.y - other.y) ** 2) ** 0.5
    def bad(self):
    return 0
```

## Listing B.4

```python3
print("tagged python3, not python")
x = = 1
```
