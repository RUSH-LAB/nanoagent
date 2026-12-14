"""Unit tests verifying lossless full-vs-compact JSON equivalence and shared byte limits."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from comp580_bench.cli import EVENTS, MAX_OUTPUT_BYTES, WorkspaceTools, format_tool_result


class TestComp580Bench(unittest.TestCase):
    def test_lossless_equivalence(self) -> None:
        sample = {
            "path": "data.json",
            "data": {
                "unicode": "▁cat αβγ 中文",
                "spaces": "  keep   inner  \n  whitespace  ",
                "nested": [{"a": 1, "b": [True, False, None, 3.25]}],
            },
        }
        full = format_tool_result(sample, "full")
        compact = format_tool_result(sample, "compact")
        self.assertLess(len(compact), len(full))
        self.assertEqual(json.loads(full), json.loads(compact))
        self.assertEqual(json.loads(compact), sample)
        self.assertEqual(list(json.loads(full)["data"].keys()), list(json.loads(compact)["data"].keys()))

    def test_shared_full_size_limit(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tools = WorkspaceTools(Path(tmp), max_bytes=200)
            # Fits compactly (< 200 B) but exceeds 200 B in full indented JSON -> BOTH must reject!
            payload = {"items": [{"k": i, "v": i * 2} for i in range(6)]}
            full_len = len(format_tool_result(payload, "full").encode("utf-8"))
            compact_len = len(format_tool_result(payload, "compact").encode("utf-8"))
            self.assertGreater(full_len, 200)
            self.assertLess(compact_len, 200)

            out_full, err_full = tools.serialize(payload, "full")
            out_compact, err_compact = tools.serialize(payload, "compact")
            self.assertTrue(err_full)
            self.assertTrue(err_compact)
            self.assertEqual(json.loads(out_full), json.loads(out_compact))

    def test_workspace_tools_roundtrip(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp)
            (ws / "sample.json").write_text('{"x": [1, 2, 3]}', encoding="utf-8")
            (ws / "table.csv").write_text("a,b\n1,hello\n2,world\n", encoding="utf-8")
            tools = WorkspaceTools(ws, max_bytes=MAX_OUTPUT_BYTES)

            raw_json, err, code = tools.execute("read_json", {"path": "sample.json"})
            self.assertFalse(err)
            self.assertEqual(code, 0)
            self.assertEqual(raw_json["data"], {"x": [1, 2, 3]})

            raw_csv, err, code = tools.execute("read_csv", {"path": "table.csv"})
            self.assertFalse(err)
            self.assertEqual(raw_csv["columns"], ["a", "b"])
            self.assertEqual(len(raw_csv["rows"]), 2)

            raw_write, err, code = tools.execute("write_file", {"path": "out.csv", "content": "k,v\na,1\n"})
            self.assertFalse(err)
            self.assertEqual((ws / "out.csv").read_text(encoding="utf-8"), "k,v\na,1\n")

            raw_py, err, code = tools.execute("run_python", {"code": "print(2 + 3)"})
            self.assertFalse(err)
            self.assertEqual(raw_py["stdout"].strip(), "5")

            self.assertEqual(EVENTS, {"start", "call_start", "delta", "call_end", "tool_call", "tool_result", "error", "final"})


if __name__ == "__main__":
    unittest.main()
