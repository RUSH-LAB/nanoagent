# Verified result history for pure structured tasks

Repeated requests to a deterministic, pure task can ask the agent to reconstruct and submit the same result again. This research example allows a caller to reuse a previously verified structured result when the complete input, task sources, model, settings, and harness version match. A hit is accepted only after the caller's independent input validator and output verifier check the current request again.

`step1_history.py` is an opt-in library. Its default is `enabled=False`; importing it makes no model requests and registers no production hooks. It does not alter NanoAgent's agent loop, plugin runner, desktop application, relay, or page kit. It is not a released RUSH desktop feature. The example has no runtime configuration parser, command-line options, or new dependencies; callers should obtain their experiment settings from their existing YAML configuration.

## Eligibility and boundaries

The initial scope is deliberately limited to five audited PolicyCheck main tasks:

| Plugin | Main task |
|---|---|
| `pc-coverage-timeline` | `resolve-coverage` |
| `pc-claim-allocation` | `allocate-claims` |
| `pc-payment-ledger` | `reconcile-ledger` |
| `pc-evidence-audit` | `audit-evidence` |
| `pc-recheck-planner` | `plan-rechecks` |

These tasks return complete structured values derived from supplied inputs. Reuse is suitable only while their implementations remain pure: no external state, clock-dependent behavior, required side effects, or workspace artifacts that need to be recreated. The ID allowlist does not prove that a changed implementation is still pure; a new source revision needs another eligibility review. Other task IDs and local tool-only tasks are rejected. The corresponding plugin implementations and real-model evaluation inputs are provided separately with the research artifacts, not duplicated here.

This implementation is POSIX-only: it uses `fcntl.flock` and `O_NOFOLLOW`. It has not been validated for Windows. It is a local research cache, not a general multi-tenant storage service or a security boundary against an attacker controlling the process or directory ancestors. Use a private directory on a trusted local filesystem. The cache stores complete inputs and outputs; callers own data retention and privacy decisions.

## Interface and correct integration

From code running at the NanoAgent project root:

```python
from examples.verified_history.step1_history import (
    HistoryIdentity,
    InvalidCachedOutput,
    VerifiedHistory,
)
```

`HistoryIdentity(plugin_id, task_id, arguments, source_digest, model, settings, harness_version)` snapshots its JSON values at construction. Its SHA-256 key includes every field. The caller supplies a digest covering all plugin implementation, contract, manifest/instructions, verifier, and dependency-lock sources. Supply the actual model identity and all relevant sampling/limit settings, and change `harness_version` whenever the effective runner changes. Do not put API keys, attempt tokens, or account credentials into `settings`.

`VerifiedHistory(directory, enabled=False, max_entries=128, max_entry_bytes=2 * 1024 * 1024)` creates no directory when disabled. `lookup` still runs the supplied input validator in both modes. Its callbacks are synchronous:

```python
cache = VerifiedHistory(episode_directory, enabled=history_enabled)
found = cache.lookup(
    identity,
    validate_input=validate_current_input,
    verify_output=verify_current_output,
)
if found.hit:
    output, verdict = found.output, found.verdict
else:
    outcome = await run_original_task()
    output, verdict = outcome.output, outcome.verdict
    stored = cache.store(identity, output, verdict)
```

The example above assumes the caller supplies the normal, unchanged task execution as `run_original_task`, plus independent deterministic callbacks. For a NanoAgent integration, input checking includes the input contract and `nanoagent.plugin.verifier.verify_input`; output checking includes the output contract and `verify_task(manifest, task_id, arguments, output, None, workspace)` for these no-reference tasks. Keep the original verifier's isolated helper process and determinism checks. Do not replace them with a model judge or with comparison against an expected answer visible to the agent.

`store` accepts only an object output and a verdict with `valid is True` and numeric `score == 1`. The verdict must come from that just-completed independent task verification. The library trusts its caller to supply this fresh verdict; it cannot cryptographically establish its provenance. Never preload reference/oracle outputs or fabricated verdicts. Disk entries contain only identity and output; a saved verdict is neither stored nor trusted. Every cache hit receives a new independent verdict.

If output contract validation raises a known schema error, a caller may translate that specific error to `InvalidCachedOutput`; this produces an observable `invalid_output` miss. Unexpected verifier or infrastructure exceptions propagate so the recorder can retain a failed attempt. Missing, corrupt, mismatched, or rejected cache entries are declared misses followed by the caller's original task execution; they are never counted as successful answers.

## Exactness, bounds, and measurements

Canonical JSON sorts object keys but preserves JSON value types, array order, and exact Unicode. It rejects non-finite numbers, non-string object keys, bytes, tuples, and duplicate keys read from disk. Mutating the caller's original dictionaries after identity construction cannot change its key. A changed input, source digest, model, settings, task, or harness namespace produces a different entry.

Writes use a temporary file, `fsync`, and atomic replacement under a process lock. The entry count and serialized byte size are bounded. Eviction removes the oldest inserted matching cache entries; unrelated files are preserved. Directory and entry symlinks are rejected, but this is not a claim of comprehensive filesystem hardening against hostile users.

Use a fresh empty cache directory for each model/trial episode, make warm/cold status explicit, and keep failed attempts. A verified warm hit has zero model calls; a cold miss still executes the original task and incurs its ordinary costs plus cache bookkeeping. Include input validation, cache I/O, hit verification, and storage in end-to-end latency. `Lookup.lookup_s` already contains `verifier_s`; do not add them twice. Provider prompt caching is a separate mechanism and should be reported separately from application-level verified-result reuse.

## Validation

The self-contained suite uses only Python's standard library and synthetic callback verdicts. From the NanoAgent project root, run:

```sh
bash examples/verified_history/runs/step1_tests.sh
```

It executes **49 unittest cases** covering allowlisting, JSON identity exactness, immutable snapshots, disabled behavior, strict verdict acceptance, fresh verification, changed-identity misses, corruption, unexpected verifier failures, size/capacity limits, concurrent/atomic writes, and symlink rejection. It creates only temporary cache directories and makes no model requests. Its successful result is a storage/control-flow check, not a model benchmark score.

The external research bundle adds five integration checks using the actual plugin verifiers, giving 54 checks in that broader suite. Real-model results, gateway provenance, budgets, and failure accounting are separate evidence and must not be inferred from these unit tests. No desktop build or desktop feature acceptance is claimed by this example-only contribution.
