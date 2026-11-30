"""Every harness's standard profile, measured alike: each step's model calls and tool calls, on this
process's clock, with the tokens the harness accounts for.

A missing ``ttft_s`` means nothing was streamed, not that the first token came at once. ``ttft_s``
is client-observed, so it holds transport and provider queueing as well as prefill.
"""

from __future__ import annotations

import time
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from typing import Any

Clock = Callable[[], float]


def accumulate_usage(total: dict[str, int], delta: Mapping[str, int]) -> None:
    """Add one usage mapping into ``total`` in place."""
    for key, value in delta.items():
        total[key] = total.get(key, 0) + int(value)


def _number(value: Any) -> int | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return int(value)


def _field(value: Any, name: str) -> Any:
    if isinstance(value, Mapping):
        return value.get(name)
    return getattr(value, name, None)


def _first_number(value: Any, *names: str) -> int | None:
    for name in names:
        found = _number(_field(value, name))
        if found is not None:
            return found
    return None


def normalize_usage(raw: Any) -> dict[str, int]:
    """Common provider usage shapes in one, inventing nothing. Cache reads are within the prompt
    tokens and reasoning within the completion tokens, so neither adds to ``total_tokens``; a zero
    the provider reports is kept, so zero differs from unknown."""
    if raw is None:
        return {}
    usage: dict[str, int] = {}
    prompt = _first_number(raw, "prompt_tokens", "input_tokens", "input")
    completion = _first_number(raw, "completion_tokens", "output_tokens", "output")
    total = _first_number(raw, "total_tokens", "totalTokens")
    if prompt is not None:
        usage["prompt_tokens"] = prompt
    if completion is not None:
        usage["completion_tokens"] = completion
    if total is None and prompt is not None and completion is not None:
        total = prompt + completion
    if total is not None:
        usage["total_tokens"] = total
    prompt_details = _field(raw, "prompt_tokens_details") or _field(raw, "input_tokens_details")
    cached = _first_number(prompt_details, "cached_tokens")
    if cached is None:
        cached = _first_number(raw, "cached_tokens", "cache_read_input_tokens", "cacheRead")
    if cached is not None:
        usage["cached_tokens"] = cached
    # OpenRouter reports cache writes beside the cached reads, in prompt_tokens_details.
    cache_write = _first_number(prompt_details, "cache_write_tokens")
    if cache_write is None:
        cache_write = _first_number(raw, "cache_write_tokens", "cache_creation_input_tokens", "cacheWrite")
    if cache_write is not None:
        usage["cache_write_tokens"] = cache_write
    cache_write_1h = _first_number(raw, "cache_write_1h_tokens", "cacheWrite1h")
    if cache_write_1h is not None:
        usage["cache_write_1h_tokens"] = cache_write_1h
    completion_details = _field(raw, "completion_tokens_details") or _field(raw, "output_tokens_details")
    reasoning = _first_number(completion_details, "reasoning_tokens")
    if reasoning is None:
        reasoning = _first_number(raw, "reasoning_tokens", "reasoning")
    if reasoning is not None:
        usage["reasoning_tokens"] = reasoning
    return usage


def messages_usage(input_tokens: int, output_tokens: int, cache_read: int = 0, cache_write: int = 0, reasoning: int | None = None) -> dict[str, int]:
    """Usage from Anthropic Messages' counts, whose input leaves cache reads and writes out: here the
    prompt counts every token sent, cached or not."""
    usage = {
        "prompt_tokens": input_tokens + cache_read + cache_write,
        "completion_tokens": output_tokens,
        "total_tokens": input_tokens + cache_read + cache_write + output_tokens,
        "cached_tokens": cache_read,
        "cache_write_tokens": cache_write,
    }
    if reasoning is not None:
        usage["reasoning_tokens"] = reasoning
    return usage


@dataclass(frozen=True, slots=True)
class ModelCallProfile:
    """One completed model call; a failed attempt is no call, its time is in the step's ``model_s``."""

    duration_s: float
    ttft_s: float | None
    generation_s: float | None
    usage: dict[str, int]

    def to_dict(self) -> dict[str, Any]:
        tokens = self.usage.get("completion_tokens")
        speed = None if tokens is None or not self.generation_s or self.generation_s <= 0 else tokens / self.generation_s
        return {
            "kind": "agent",
            "duration_s": self.duration_s,
            "ttft_s": self.ttft_s,
            "generation_s": self.generation_s,
            "output_tokens_per_second": speed,
            "usage": dict(self.usage),
            "cost": 0.0,
            "error": None,
        }


@dataclass(frozen=True, slots=True)
class ToolCallProfile:
    id: str
    name: str
    duration_s: float
    is_error: bool
    error: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {"id": self.id, "name": self.name, "duration_s": self.duration_s, "is_error": self.is_error, "error": self.error}


@dataclass(frozen=True, slots=True)
class StepProfile:
    """One step: a model call and the tools it asked for."""

    step: int
    duration_s: float
    model_s: float
    tools_s: float
    overhead_s: float
    usage: dict[str, int]
    model_calls: tuple[ModelCallProfile, ...] = ()
    tool_calls: tuple[ToolCallProfile, ...] = ()

    def to_dict(self) -> dict[str, Any]:
        return {
            "step": self.step,
            "duration_s": self.duration_s,
            "model_s": self.model_s,
            "tools_s": self.tools_s,
            "overhead_s": self.overhead_s,
            "usage": dict(self.usage),
            "cost": 0.0,
            "model_calls": [call.to_dict() for call in self.model_calls],
            "tool_calls": [call.to_dict() for call in self.tool_calls],
        }


@dataclass(frozen=True, slots=True)
class RunProfile:
    duration_s: float
    usage: dict[str, int]
    steps: tuple[StepProfile, ...] = ()
    # From the run's start to its first streamed token; None when nothing was streamed.
    ttft_s: float | None = None

    def to_dict(self) -> dict[str, Any]:
        model_s = sum(step.model_s for step in self.steps)
        tools_s = sum(step.tools_s for step in self.steps)
        calls = [call for step in self.steps for call in step.model_calls]
        # Each call's first token to its last, summed; None when no call streamed (e.g. Codex's rollout).
        generation = None if calls and all(call.generation_s is None for call in calls) else sum(call.generation_s or 0.0 for call in calls)
        return {
            "duration_s": self.duration_s,
            "model_s": model_s,
            "tools_s": tools_s,
            "overhead_s": max(0.0, self.duration_s - model_s - tools_s),
            "ttft_s": self.ttft_s,
            "generation_s": generation,
            "usage": dict(self.usage),
            "cost": 0.0,
            "steps": [step.to_dict() for step in self.steps],
        }


@dataclass(slots=True)
class _StreamCall:
    started: float
    first: float | None = None
    ended: float | None = None
    usage: dict[str, int] | None = None
    error: str | None = None


@dataclass(slots=True)
class _StreamStep:
    started: float
    calls: list[_StreamCall]
    tools: list[ToolCallProfile]
    tools_s: float = 0.0


class StreamProfiler:
    """A :class:`RunProfile` of a harness, built from its events as they reach this process and timed
    on this process's clock, so every harness is profiled alike.

    A step is one model call and the tools it asked for: it opens when the call starts and closes
    when the next call starts, or when the harness says the step ended, or at the run's end. Tool
    time is the time at least one tool runs, so tools running together count once. A call's usage
    may come with its end or later (``usage``); a call that reports none has empty usage.
    """

    def __init__(self, *, clock: Clock = time.perf_counter) -> None:
        self._clock = clock
        self._started = clock()
        self._first: float | None = None
        self._steps: list[StepProfile] = []
        self._step: _StreamStep | None = None
        self._running: dict[str, tuple[str, float]] = {}
        self._phase: float | None = None

    def model_start(self, at: float | None = None) -> StepProfile | None:
        """A model call starts, opening a step; returns the step this closed, if one was open. A call
        right after a failed one, with no tools between, retries it: it joins that call's step.

        ``at`` is when the call was asked for, on this profiler's clock, when the harness only shows
        later that it was (e.g. by the start of its stream); the previous step closes then too."""
        now = self._clock() if at is None else at
        step = self._step
        if step is not None and step.calls[-1].error is not None and not step.tools:
            step.calls.append(_StreamCall(now))
            return None
        closed = self.close(at=now)
        self._step = _StreamStep(now, [_StreamCall(now)], [])
        return closed

    def first_token(self) -> None:
        call = self._call()
        if call.first is None:
            call.first = self._clock()
            if self._first is None:
                self._first = call.first

    def model_end(self, usage: Mapping[str, int] | None = None, error: str | None = None) -> None:
        call = self._call()
        if call.ended is None:
            call.ended = self._clock()
        if usage is not None:
            call.usage = dict(usage)
        call.error = error

    def usage(self, usage: Mapping[str, int]) -> None:
        """The usage of the open step's model call, when the harness reports it after the call."""
        self._call().usage = dict(usage)

    def tool_start(self, call_id: str, name: str) -> None:
        if self._step is None:
            raise RuntimeError(f"tool {name} started outside a step")
        now = self._clock()
        if not self._running:
            self._phase = now
        self._running[call_id] = (name, now)

    def tool_end(self, call_id: str, *, is_error: bool, error: str | None = None) -> None:
        assert self._step is not None and self._phase is not None
        name, started = self._running.pop(call_id)
        now = self._clock()
        self._step.tools.append(ToolCallProfile(call_id, name, now - started, is_error, error))
        if not self._running:
            self._step.tools_s += now - self._phase

    @property
    def tools_running(self) -> bool:
        return bool(self._running)

    def close(self, at: float | None = None) -> StepProfile | None:
        """Close the open step, if any, now or ``at``, and return it."""
        step, self._step = self._step, None
        if step is None:
            return None
        if self._running:
            raise RuntimeError(f"step {len(self._steps) + 1} closed with tools still running: {sorted(self._running)}")
        ended = self._clock() if at is None else at
        # A failed attempt is not a completed call: its time is the step's model time, and it is no record.
        model_s = sum((call.ended or ended) - call.started for call in step.calls)
        calls = tuple(
            ModelCallProfile(
                duration_s=(call.ended or ended) - call.started,
                ttft_s=None if call.first is None else call.first - call.started,
                generation_s=None if call.first is None else (call.ended or ended) - call.first,
                usage=dict(call.usage or {}),
            )
            for call in step.calls
            if call.error is None
        )
        usage: dict[str, int] = {}
        for call in calls:
            accumulate_usage(usage, call.usage)
        duration = ended - step.started
        profile = StepProfile(
            step=len(self._steps) + 1,
            duration_s=duration,
            model_s=model_s,
            tools_s=step.tools_s,
            overhead_s=max(0.0, duration - model_s - step.tools_s),
            usage=usage,
            model_calls=calls,
            tool_calls=tuple(step.tools),
        )
        self._steps.append(profile)
        return profile

    def finish(self, usage: Mapping[str, int] | None = None) -> RunProfile:
        """The run's profile, its last step closed. ``usage`` is the run's whole usage when the harness
        reports more than its steps hold (calls it makes outside them); else the steps' sum."""
        self.close()
        total: dict[str, int] = {}
        for step in self._steps:
            accumulate_usage(total, step.usage)
        return RunProfile(
            duration_s=self._clock() - self._started,
            usage=dict(usage) if usage is not None else total,
            steps=tuple(self._steps),
            ttft_s=None if self._first is None else self._first - self._started,
        )

    def _call(self) -> _StreamCall:
        if self._step is None:
            raise RuntimeError("no model call is open")
        return self._step.calls[-1]
