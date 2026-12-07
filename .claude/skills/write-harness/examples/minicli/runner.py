# minicli's runner, as it goes in benchmark/harnesses.py, before RUNNERS (which gets "minicli": run_minicli).
# It uses what harnesses.py already has: emit, emit_step, required, stream_child, done, HarnessFailure,
# StreamProfiler and normalize_usage (import it from profiler beside the others).
#
# minicli: the minicli CLI, the release pyproject.toml pins, in the benchmark's Python environment. A model call
# runs from its call_start to its call_end, its first token at its first delta.

# Every kind of event minicli 0.1.0 prints: EVENTS in minicli.py at its pinned commit. On an upgrade, list them again.
MINICLI_EVENTS = {"start", "call_start", "delta", "call_end", "tool_call", "tool_result", "error", "final"}


class MinicliRelay:
    def __init__(self) -> None:
        self.profiler = StreamProfiler()
        self.version: str | None = None
        self.final: str | None = None
        self.failure: str | None = None
        self.arguments: dict[str, Any] = {}

    def __call__(self, event: dict[str, Any]) -> None:
        kind = event.get("type")
        if kind not in MINICLI_EVENTS:
            raise RuntimeError(f"minicli printed an event of a kind the relay does not know: {json.dumps(event)[:500]}")
        if kind == "start":
            self.version = event["version"]
        elif kind == "call_start":
            emit_step(self.profiler.model_start())
            emit({"type": "call"})
        elif kind == "delta":
            self.profiler.first_token()
            emit({"type": "delta", "kind": event["kind"], "text": event["text"]})
        elif kind == "call_end":
            self.profiler.model_end(normalize_usage(event["usage"]))
        elif kind == "tool_call":
            self.arguments[event["id"]] = event["arguments"]
            self.profiler.tool_start(event["id"], event["name"])
            emit({"type": "tool_start", "id": event["id"], "name": event["name"]})
        elif kind == "tool_result":
            failed = event["exit_code"] != 0
            self.profiler.tool_end(event["id"], is_error=failed)
            emit({"type": "tool", "id": event["id"], "name": "bash", "arguments": self.arguments[event["id"]], "output": event["output"], "is_error": failed, "exit_code": event["exit_code"]})
        elif kind == "error":
            self.failure = event["message"]
            self.profiler.model_end(error=event["message"])
            emit({"type": "note", "kind": "error", "text": event["message"]})
        elif kind == "final":
            self.final = event["text"]


def run_minicli(workspace: Path, prompt: str, options: dict[str, Any]) -> dict[str, Any]:
    version = installed_version("minicli")
    command = [
        str(Path(sys.executable).parent / "minicli"),
        "--model", required(options, "model"), "--base-url", required(options, "base_url"),
        "--api-key-env", required(options, "api_key_env"), "--system-prompt", required(options, "system_prompt"),
    ]
    relay = MinicliRelay()
    emit({"type": "prompt", "text": prompt})
    raw = Path(required(options, "raw"))
    status, diagnostics = stream_child(command, cwd=workspace, input_text=prompt, on_event=relay, env={}, tee=raw / "stdout")
    if relay.version != version:
        raise HarnessFailure(f"minicli {relay.version} ran, not the installed {version}: {diagnostics}", relay.version)
    emit_step(relay.profiler.close())
    failed = status != 0 or relay.final is None
    return done(version, relay.final or "", relay.profiler.finish(), f"minicli failed with status {status}: {relay.failure or diagnostics}" if failed else None, None)
