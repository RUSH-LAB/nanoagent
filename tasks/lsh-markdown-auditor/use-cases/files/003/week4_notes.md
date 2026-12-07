# Week 4 notes: generators

How to show a code block in Markdown:

````markdown
```python
def broken(
```
````

## A generator

```python
def countdown(n):
    while n > 0:
        yield n
        n -= 1
```

## yield from

```python
def chain(*iterables):
    for it in iterables:
        yield from it
```

## Generator expressions

```python
squares = (x * x for x in range(10))
total = sum(squares
