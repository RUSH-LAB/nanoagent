---
name: plan-reruns
description: Work out which stages of a DVC pipeline must rerun after some params changed, and which can be reused from the cache, from dvc.yaml and dvc.lock.
---

# Which pipeline stages rerun after a params change

You get a DVC pipeline, `dvc.yaml`, whose stages each list a `cmd`, the files they read (`deps`), the files they write (`outs`) and the params they read (`params`, dotted names from `params.yaml` such as `train.lr`), the lock file of the last run, `dvc.lock`, and the params the person changed. Nothing but those params changed. Parse the YAML in code.

## The rules

1. A stage depends on another stage when one of its `deps` is one of the other stage's `outs`. A dep that no stage writes (a source file, raw data) links nothing.
2. A stage is cached when `dvc.lock` has an entry for it. A stage missing from the lock file (the last run never got to it) must run.
3. A stage must rerun when it reads a changed param, when it is not cached, or when it depends, directly or through other stages, on a stage that must rerun.
4. Every other stage is reused from the cache, including the stages upstream of a rerun stage: a change never sends work upstream.

## Output format

End your reply with two lines inside `<answer>` and `</answer>`:

```
Rerun: clean, fit, report
Reuse: download, lint
```

`Rerun:` lists every stage that must rerun, in an order they can run in: each after every stage it depends on that also reruns (any such order is fine). `Reuse:` lists every other stage, sorted by name. Stage names are exactly as in `dvc.yaml`, joined by `, `; a list with no stage is `none`. Nothing else goes inside the block.
