# kw118-ipv4-header

An original COMP 480/580 verifiable systems task by Kaijian Wang (kw118).

## Tools

| Tool/task | Behavior |
|---|---|
| `inspect_ipv4` | Compute the exact typed domain result. |
| `save_result` | Accept a ComputeOutput as result; write result.json and return path plus result. |
| `ipv4-header` | Agent task: compute, save, then submit the saved output unchanged. |

### Rules and output semantics

Input packet_hex is one entire IPv4 datagram, encoded with two hexadecimal digits per byte and optional ASCII whitespace between bytes. Structural error priority: hex, truncated (<20 bytes), version (not 4), ihl (<5), truncated (IHL exceeds bytes), length (total_length smaller than header or unequal to bytes), reserved_flag. Malformed packets return an error with all numeric fields zero, addresses empty and checksum_valid=false. Valid structures return error="", IHL in 32-bit words, numeric three-bit flags and 13-bit fragment_offset in eight-byte units. Decode network byte order; checksum covers IHL*4 bytes including options. A bad checksum is a normal result. Options remain uninterpreted; no transport checksum or reassembly. Reference: RFC 791 section 3.1; RFC 1071 section 1.

The input/output field shapes and Enum values are declared in contract.py. Invalid semantic inputs raise ValueError (except malformed packet contents, which the inspection task reports explicitly). No model is used to judge results. The verifier independently recomputes the expected answer, compares every result field, and reads the actual result.json. A matching declaration alone is insufficient. Acceptance is binary; the framework score is 1 for valid and 0 for invalid.

### Example task input

```json
{
  "packet_hex": "450000140001000040116ac50102030405060708"
}
```

In RUSH Lab, request the `ipv4-header` task with this structured input. The agent calls `inspect_ipv4`, passes its complete output to save_result, and submits the saved output. A model and RUSH Lab access are needed for this step; pytest does not establish agent success.

## Layout

- contract.py: typed tools, task and outputs.
- src/plugin/: MCP server, computation and file saving.
- verifier/: independent deterministic oracle and artifact checks.
- tests/: public pedagogical task inputs and regression checks, not experiment logs.
- ui/ and product/: schema-based result display and marketplace metadata.

## Develop and run

Requires Git, uv and Python 3.12+. From this repository:

```sh
uv sync --frozen --extra dev --no-editable
uv run --frozen --no-editable pytest -q
uv run --frozen --no-editable ruff check .
uv lock --check
```

Normal (non-editable) installation is intentional: it also checks packaged source imports. After editing source, rerun uv sync with --reinstall-package nanoagent-kw118-ipv4-header. Do not copy another project's virtual environment.

The manifest's runtime remains the official `[uv, run, --frozen, python, -m, plugin]`. The host supplies NANOAGENT_WORKSPACE. No API keys or plugin network hosts are needed. All writes stay in the workspace. Existing symlink destinations are rejected. Runtime files, logs and the milestone report belong outside this repository.

### Validation and limitations

Tests cover the domain boundaries, wrong results, missing/malformed artifacts, schema failures and symlink protection. Fixtures are intentionally small public teaching inputs representing the actual task contract, not hardware performance samples. Tools and oracle use separate implementations. Local correctness does not establish marketplace installation or model behavior; those require recorded real platform runs.
