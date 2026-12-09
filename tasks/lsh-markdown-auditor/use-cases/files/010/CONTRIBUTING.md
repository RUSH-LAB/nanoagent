# Contributing to tinyretry

Thanks for helping out! This page explains how we write code and docs. Please read it before opening a pull request.

## Code style

We format with `ruff format` and keep functions short. Public functions get a docstring with a usage example.
For example, this is how `retry` itself is documented:

```python
def retry(times=3, delay=0.5):
    """Retry the wrapped function when it raises.

    Example:

        ```
        @retry(times=5)
        def fetch():
            ...
        ```
    """
    def wrap(func):
        return func
    return wrap
```  

## Writing examples in the docs

Every example in `docs/` must run as written. Keep them small:

~~~PYTHON
from tinyretry import retry


@retry(times=2, delay=0)
def flaky():
    raise ValueError("nope")
~~~~

## Testing

Tests live in `tests/` and use pytest. A new feature needs a test that fails without it.

```python
def test_gives_up_after_the_last_try():
    calls = []

    @retry(times=3, delay=0)
    def always_fails():
        calls.append(1)
        raise RuntimeError

    with pytest.raises(RuntimeError):
        always_fails()
    assert len(calls) == 3
```

## Changelog entries

Add a line to `CHANGELOG.md` under "Unreleased". Use this template in the release script:

```python
ENTRY = """
## {version}

- {summary}
"
print(ENTRY.format(version="0.4.0", summary="added jitter"))
```

## Async support

Async retries are planned for 0.5. The example will go here once the API settles:

```python
```

## Configuration file

Projects can set defaults in `pyproject.toml`:

```toml
[tool.tinyretry]
times = 4
delay = 0.25
```
