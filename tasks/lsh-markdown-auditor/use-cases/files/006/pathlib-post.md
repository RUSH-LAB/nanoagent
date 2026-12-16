# Five small things I like about pathlib

I held out on `pathlib` for years. `os.path.join` worked, my fingers knew it, and I saw no reason to change.
Then I inherited a project that used `Path` everywhere and, a month later, I couldn't go back. Here are the
five small things that won me over.

## 1. The slash operator

Joining paths reads like the path itself:

```py
from pathlib import Path

config = Path.home() / ".config" / "myapp" / "settings.toml"
print(config)
```

No more counting commas in `os.path.join` calls.

## 2. Reading and writing in one line

```py
notes = Path("notes.txt")
notes.write_text("buy milk\n")
print(notes.read_text())
```

For small files this replaces the whole `with open(...) as f:` dance.

## 3. Globbing that returns paths

```pycon
>>> from pathlib import Path
>>> sorted(p.name for p in Path("photos").glob("*.jpg"))
['beach.jpg', 'dog.jpg', 'sunset.jpg']
```

And `rglob` does the same thing recursively.

## 4. The parts of a name

```pycon
>>> p = Path("reports/2023/q4-summary.final.pdf")
>>> p.stem
'q4-summary.final'
>>> p.suffix
'.pdf'
>>> p.suffixes
['.final', '.pdf']
```

`stem` only drops the last suffix, which surprised me the first time.

## 5. Making folders without checking first

```py
out = Path("build") / "html"
out.mkdir(parents=True, exist_ok=True)
for page in Path("docs").glob("*.md"):
    target = out / page.with_suffix(".html").name
    target.write_text(render(page.read_text())
```

`exist_ok=True` means I never write the `if not os.path.exists(...)` check again.

## Running the examples

```console
$ python -m pip install markdown
$ python build_site.py
```

If you're still on `os.path`, try converting one script. You won't miss it.
