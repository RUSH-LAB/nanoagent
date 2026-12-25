"""Deep research: one question, answered from the live web by Perplexity's model through OpenRouter. Every call is a live
request that costs money, and two runs differ.

MCP-Persona's tasks name the tool deep-research of a server deep-research that Smithery hosted; its page is gone and its
list was never in their repository. So the name is theirs, and the description, the argument and the form of the answer
are ours: the text, then its sources, numbered as the text cites them ([1]), from the url_citation annotations OpenRouter
gives (openrouter.ai/docs, Web Search).

The key is OPENROUTER_API_KEY of the benchmark's own process: it is in no answer, error or state. A request that could
pass the spending limit is refused before it is sent; any failure of the service fails the run, with no other model.
Only a request whose connection breaks before an answer begins is sent again, as benchmark/proxy.py does, up to 3 times,
and counts at its highest price in the limit.

The data: ``live`` {``most_usd``, the most all requests of a run may cost; ``research`` {``model``, ``provider``
(OpenRouter's tag), ``usd_per_million`` {input, output} and ``usd_per_request``, its list prices, ``max_output_tokens``,
the most of one answer}}; and ``calls``, which a case leaves out: {tool, request as sent, answer {text, finish_reason,
model, sources [{title, url}]}, cost_usd, generation_id, resent}, apart from the cost of the agent's own model. ``live`` marks a
task as one with live answers.
"""

import http.client
import json
import os
import re
from collections.abc import Callable

from apps import App, ToolError, problem
from proxy import RESENDS, Response, Unanswered

SECONDS = 300  # that the service may be silent
SLACK = 1e-9  # USD, more than sums of prices are off by
TEXT, MONEY = {"type": "string", "minLength": 1}, {"type": "number", "minimum": 0}
# author/model alone: no ~latest alias, no :variant. OpenRouter's own routers pick a model each time.
MODEL = {"type": "string", "pattern": "^(?!openrouter/)[a-z0-9-]+/[a-z0-9.-]+$"}


def shape(needed: dict, maybe: dict) -> dict:
    return {"type": "object", "properties": needed | maybe, "required": list(needed), "additionalProperties": False}


COUNT, ANY = {"type": "integer", "minimum": 1}, {"type": "object"}
TOKENS = {"model": MODEL, "provider": TEXT, "usd_per_million": shape({"input": MONEY, "output": MONEY}, {}), "max_output_tokens": COUNT}
RESENT = {"type": "array", "items": shape({"error": TEXT, "most_usd": MONEY}, {})}
CALL = shape({"tool": TEXT, "request": ANY, "answer": ANY}, {"cost_usd": MONEY, "generation_id": {"type": "string"}, "resent": RESENT})
CALLS = {"type": "array", "items": CALL}


def connect() -> http.client.HTTPSConnection:
    return http.client.HTTPSConnection("openrouter.ai", timeout=SECONDS)


def posted(path: str, body: dict, key: str, most: float, left: float) -> tuple[int, str, bytes, list[dict]]:
    """The status, generation id and body of OpenRouter's answer to one request, the key cut out, and the times it was sent before.
    It is sent again as benchmark/proxy.py does, only when no answer had begun, and while ``left`` pays for every sending."""
    resent = []
    while True:
        connection, sent = connect(), False
        connection.response_class = Response
        try:
            connection.request("POST", f"/api/v1{path}", json.dumps(body), {"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
            sent = True
            response = connection.getresponse()
            data = response.read().replace(key.strip().encode(), b"[key]")
            return response.status, response.getheader("X-Generation-Id") or "", data, resent
        except (OSError, Unanswered) as error:
            if (sent and isinstance(error, OSError)) or len(resent) == RESENDS or most * (len(resent) + 2) > left + SLACK:
                raise
            resent.append({"error": f"{type(error).__name__}: {error}", "most_usd": most})
        finally:
            connection.close()


def fault(data: bytes) -> tuple[str, str]:
    """The type of an error, "" when it gives none, and its words (openrouter.ai/docs, Errors, Typed Error Codes)."""
    try:
        error = json.loads(data)["error"]
        return str((error.get("metadata") or {}).get("error_type", "")), str(error["message"])
    except (ValueError, KeyError, TypeError, AttributeError):
        return "", data.decode(errors="replace")


def spent(calls: list[dict]) -> float:
    """What the calls cost, a request that broke before an answer at its most, as it may have been charged."""
    return sum(call.get("cost_usd", 0) + sum(lost["most_usd"] for lost in call.get("resent", [])) for call in calls)


def most_usd(using: dict, messages: list[dict], output: int) -> float:
    """The most a request can cost: a token of text is at least one byte, and 100 a message are more than its frame takes."""
    written = sum(len(message["content"].encode()) + 100 for message in messages)
    return (written * using["usd_per_million"]["input"] + output * using["usd_per_million"]["output"]) / 1e6


def pinned(using: dict) -> dict:
    """The fields that hold a request to its model, its one provider and its prices, above which OpenRouter does not send it on."""
    prices = {"prompt": using["usd_per_million"]["input"], "completion": using["usd_per_million"]["output"]}
    return {"model": using["model"], "provider": {"order": [using["provider"]], "allow_fallbacks": False, "max_price": prices}}


def said(answer: dict) -> dict:
    """The message of a chat answer."""
    [choice] = answer["choices"]
    if choice.get("error") or choice["finish_reason"] not in ("stop", "length"):
        raise RuntimeError(f"the model did not finish: {json.dumps(choice)[:500]}")
    return {"text": choice["message"].get("content") or "", "finish_reason": choice["finish_reason"], "model": answer["model"]}


DATA = shape({"live": shape({"most_usd": MONEY, "research": shape(TOKENS | {"usd_per_request": MONEY}, {})}, {})}, {"calls": CALLS})


class DeepResearch(App):
    faults = frozenset()  # no error is the agent's doing
    broken = False

    def check_state(self) -> None:
        if found := problem(DATA, self.state, "the data", {}):
            raise ValueError(found)
        if spent(self.state.get("calls", [])) > self.state["live"]["most_usd"] + SLACK:
            raise ValueError("the calls cost more than most_usd")

    def deep_research(self, query: str) -> str:
        if not query.strip():
            raise ToolError("query: must be a question or topic, not empty")
        using, messages = self.state["live"]["research"], [{"role": "user", "content": query}]
        output = using["max_output_tokens"]

        def keep(answer: dict) -> dict:
            cited = [note["url_citation"] for note in answer["choices"][0]["message"].get("annotations") or [] if note["type"] == "url_citation"]
            return said(answer) | {"sources": [{"title": one.get("title") or "", "url": one["url"]} for one in cited]}

        most = most_usd(using, messages, output) + using["usd_per_request"]
        answer = self.ask("deep-research", "/chat/completions", pinned(using) | {"messages": messages, "max_tokens": output}, most, json.loads, keep)
        text = (answer["text"] or "(no text returned)") + (f"\n\n(cut off at {output} tokens)" if answer["finish_reason"] == "length" else "")
        sources = [f"[{number}] {source['title']} {source['url']}" for number, source in enumerate(answer["sources"], 1)]
        return "\n".join([text, "", "Sources:", *sources]) if sources else text

    def ask(self, tool: str, path: str, body: dict, most: float, read: Callable[[bytes], dict], keep: Callable[[dict], dict]) -> dict:
        """What ``keep`` takes of the answer to one request, which costs ``most`` USD at the most, kept in the state with the
        request and its cost. Whatever goes wrong fails the run, and nothing is sent after it, but for an error of ``faults``."""
        if self.broken:
            raise RuntimeError("an earlier request failed, so nothing more is sent")
        limit, calls = self.state["live"]["most_usd"], self.state.setdefault("calls", [])
        if most > (left := limit - spent(calls)) + SLACK:
            raise ToolError(f"Not sent: this request could cost up to ${most:.4f}, and ${max(left, 0):.4f} of the ${limit:.4f} spending limit is left")
        key, self.broken = os.environ["OPENROUTER_API_KEY"], True
        try:
            status, generation, data, resent = posted(path, body, key, most, left)
            if status != 200:
                kind, words = fault(data)
                # A ToolError undoes the state, and with it what the lost sendings may have cost.
                self.broken = kind not in self.faults or bool(resent)
                raise RuntimeError(f"OpenRouter answered POST {path} with {status}: {kind} {words[:500]}") if self.broken else ToolError(words)
            answer = read(data)
            if "error" in answer or problem(MONEY, (answer.get("usage") or {}).get("cost"), "cost", {}):
                raise RuntimeError(f"OpenRouter's answer to POST {path} has an error or no cost: {repr(answer)[:500]}")
            call = {"tool": tool, "request": body, "answer": {}, "cost_usd": answer["usage"]["cost"], "generation_id": generation}
            calls.append(call := call | ({"resent": resent} if resent else {}))
            if call["cost_usd"] > most + SLACK:
                raise RuntimeError(f"a request that costs ${most:.6f} at the most by the prices in the data cost ${call['cost_usd']:.6f}")
            kept = keep(answer)
            if wrong := problem({}, kept, "the answer", {}):
                raise RuntimeError(wrong)
        except Exception as error:  # its words can hold the key, such as a header's that is not valid, or the account's id
            words = re.sub(r"\buser_\w+", "[account]", str(error).replace(key.strip(), "[key]"))
            raise (RuntimeError(f"{type(error).__name__}: {words}") if self.broken else ToolError(words)) from None
        call["answer"], self.broken = kept, False
        return kept
