"""Check a workspace's answer.json for this task's case, as run.py judges a run.

    .venv/bin/python tasks/bill-split/verify.py <workspace> [case]

It loads the case (use-cases/<case>.json; the only one when none is named), pins the right answer with
the plugin's reference tool, and gives answer.json to the plugin's own verifier (plugin/verifier/), by
the benchmark's plugins.pin and plugins.judge. It prints right or wrong with the verdict, and exits 0 or 1.
"""

import asyncio
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "benchmark"))

import plugins  # noqa: E402
from run import RunConfig  # noqa: E402
from slimconfig import load_config  # noqa: E402


def main(workspace: Path, case_id: str | None) -> int:
    config = load_config(RunConfig, [str(HERE.parent.parent / "benchmark" / "config.yaml")])
    cases = plugins.load_cases(HERE.name)
    if case_id is None:
        [case_id] = cases.ids()
    arguments, refusal = cases.case(case_id)
    plugins.isolate()
    with plugins.prepared_plugin(HERE.name, config.sync_timeout) as root:
        manifest = plugins.load_manifest(root)
        task = manifest.task(cases.task)
        reference, _ = asyncio.run(plugins.pin(manifest, plugins.reference_tool(task), arguments, refusal, config.timeout))
        correct, verdict = plugins.judge(manifest, task, arguments, refusal is not None, reference, workspace.resolve(strict=True))
    print(f"{case_id}: {'right' if correct else 'wrong'} · {verdict}")
    return 0 if correct else 1


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        raise SystemExit(__doc__)
    sys.exit(main(Path(sys.argv[1]), sys.argv[2] if len(sys.argv) == 3 else None))
