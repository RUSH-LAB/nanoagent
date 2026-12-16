# csvtidy

Small helpers for cleaning CSV exports.

## Install

```bash
pip install csvtidy
```

## Usage

1. Load a file:

   ```python
   from csvtidy import load
   rows = load("export.csv")
   ```

2. Drop empty columns:

   ```python
   from csvtidy import drop_empty
   rows = drop_empty(rows)
     print(len(rows))
   ```

3. Save it again:

   ~~~python
   from csvtidy import save
   save(rows, "clean.csv")
   ~~~

## Configuration

~~~~python
OPTIONS = {
    "delimiter": ",",
    "encoding": "utf-8",
~~~
    "strip": True,
}
~~~~

## Changelog

- 0.3: added drop_empty
