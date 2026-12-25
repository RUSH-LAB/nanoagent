"""Pictures, speech and text through the tools of MCPollinations. This is not Pollinations' own service: OpenRouter's
models answer. Every call but the lists is a live request that costs money, and two runs differ.

The tools are 8 of the 9 of https://github.com/pinkpixel-dev/MCPollinations at 9fd9bc11 (1.3.1, MIT, see LICENSE; src/services/),
which is archived. generateImageUrl is left out: a link to an OpenRouter picture leads to an address with the account's id in it. Changed:

  * the models are the case's, one for text, one for pictures, one for speech, by their OpenRouter names, and no others;
  * a picture is saved as a new PNG in the agent's working folder, under fileName or the next picture-N.png, and is not in the
    answer. outputPath and format are left out, enhance and safe too, which these models do not have;
  * a picture to edit is a PNG or JPEG in the working folder, by its name in imageUrl, up to 4, where the connector takes links;
  * the connector plays the speech and leaves no file. Here it is saved as speech-N.wav, with its length and words in the answer.
    The model may add words to a line it is asked to say, so a case checks form and length only;
  * the voices leave out amuch and dan, which are not among OpenAI's (openai-python, chat_completion_audio_param.py);
  * width and height are multiples of 16 from 256 to 2048, at most 4 million pixels, which FLUX.2 makes as asked (openrouter.ai/docs).

The key is OPENROUTER_API_KEY of the benchmark's own process: it is in no answer, error or state. A request that could
pass the spending limit is refused before it is sent; any other failure of the service fails the run, with no other
model. Only a request whose connection breaks before an answer begins is sent again, as benchmark/proxy.py does, up to 3
times, and counts at its highest price in the limit.

The data: ``live`` {``most_usd``, the most all requests of a run may cost; ``text`` and ``audio``, each {``model``,
``provider`` (OpenRouter's tag), ``usd_per_million`` {input, output}, its list prices, ``max_output_tokens``}; ``image``
{``model``, ``provider``, ``usd_first_megapixel`` of the picture made and ``usd_next_megapixel``, for each further one made or
read}}; and ``calls``, which a case leaves out: {tool, request as sent, answer, cost_usd, generation_id, resent}, apart from the cost
of the agent's own model. The answer of a picture is {file, form, width, height, bytes, sha256}, and so is each of the
``input_files`` in the request of an edit; of speech {file, seconds, bytes, sha256, transcript, cut_off}; of text {text,
finish_reason, model}. ``live`` marks a live task.
"""

import base64
import hashlib
import http.client
import io
import json
import math
import os
import re
import struct
import wave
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


IMAGE = shape({"model": MODEL, "provider": TEXT, "usd_first_megapixel": MONEY, "usd_next_megapixel": MONEY}, {})
DATA = shape({"live": shape({"most_usd": MONEY, "text": shape(TOKENS, {}), "audio": shape(TOKENS, {}), "image": IMAGE}, {})}, {"calls": CALLS})
VOICES = ["alloy", "echo", "fable", "onyx", "nova", "shimmer", "coral", "verse", "ballad", "ash", "sage"]
RATE = 24000  # samples a second of OpenAI's pcm16


def measured(data: bytes) -> dict:
    """The form, size and hash of a picture, from the header of a PNG or the frame of a JPEG."""
    facts, at = {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}, 2
    if data[:8] == b"\x89PNG\r\n\x1a\n" and len(data) >= 24:
        return {"form": "png"} | dict(zip(("width", "height"), struct.unpack(">II", data[16:24]))) | facts
    while data[:2] == b"\xff\xd8" and data[at:at + 1] == b"\xff" and at + 9 <= len(data):
        if 0xC0 <= data[at + 1] <= 0xCF and data[at + 1] not in (0xC4, 0xC8, 0xCC):
            return {"form": "jpeg"} | dict(zip(("height", "width"), struct.unpack(">HH", data[at + 5:at + 9]))) | facts
        at += 1 if data[at + 1] == 0xFF else 2 + int.from_bytes(data[at + 2:at + 4])  # any number of FF may come before a marker
    raise ToolError("the file is not a PNG or JPEG picture")


def streamed(data: bytes) -> dict:
    """The answer a stream of chat chunks adds up to, its speech as bytes. No chunk of gpt-audio-mini's has a finish_reason: a
    whole answer has the time its audio expires, and then [DONE] (seen 2026-12-25)."""
    chunks = [json.loads(line[6:]) for line in data.decode().split("\n") if line.startswith("data: {")]
    if wrong := next((chunk for chunk in chunks if "error" in chunk), None):
        return wrong
    parts = [choice["delta"].get("audio") or {} for chunk in chunks for choice in chunk.get("choices", [])]
    return {
        "speech": base64.b64decode("".join(part.get("data") or "" for part in parts), validate=True),
        "transcript": "".join(part.get("transcript") or "" for part in parts),
        "whole": any("expires_at" in part for part in parts) and data.rstrip().endswith(b"data: [DONE]"),
        "usage": next((chunk["usage"] for chunk in chunks if chunk.get("usage")), None),
    }


class Pollinations(App):
    # The errors of an edit when the agent's picture is at fault.
    faults = {"invalid_image", "image_too_large", "image_too_small", "unsupported_image_format"}
    broken = False

    def check_state(self) -> None:
        if found := problem(DATA, self.state, "the data", {}):
            raise ValueError(found)
        if spent(self.state.get("calls", [])) > self.state["live"]["most_usd"] + SLACK:
            raise ValueError("the calls cost more than most_usd")

    def normalize_arguments(self, tool: dict, arguments: dict) -> dict:
        """An empty argument counts as not given: some models fill in every field."""
        return {name: value for name, value in arguments.items() if value not in ("", [], None)}

    def using(self, kind: str, model: str) -> dict:
        using = self.state["live"][kind]
        if model and model != using["model"]:
            raise ToolError(f"There is no {kind} model {model!r}. Available: {using['model']}")
        return using

    def free(self, name: str, kind: str, ending: str) -> str:
        """The name of a new file: the agent's, or the next that is not taken."""
        while True:
            chosen = f"{name.removesuffix(ending) or f'{kind}-{self.new_number()}'}{ending}"
            try:
                self.check_new_file(chosen)
                return chosen
            except ToolError:
                if name:
                    raise

    def picture(self, tool: str, said: str, given: str, prompt: str, names: str | list[str], model, seed, width, height, fileName) -> str:
        using, name = self.using("image", model), self.free(fileName, "picture", ".png")
        if width % 16 or height % 16 or not 256 <= min(width, height) <= max(width, height) <= 2048 or width * height > 4_000_000:
            raise ToolError(f"width and height must be multiples of 16 from 256 to 2048, at most 4000000 pixels together, not {width} and {height}")
        if len(names := [names] if isinstance(names, str) else names) > 4:
            raise ToolError(f"imageUrl must name at most 4 pictures, not {len(names)}")
        files = [self.read_file(each) for each in names]
        read = [{"file": each.rsplit("/")[-1]} | measured(data) for each, data in zip(names, files)]
        chosen = {} if seed is None else {"seed": seed}
        body = {"model": using["model"], "prompt": prompt, "size": f"{width}x{height}", "output_format": "png"} | chosen
        body |= {"provider": {"order": [using["provider"]], "allow_fallbacks": False}}
        links = [f"data:image/{size['form']};base64,{base64.b64encode(data).decode()}" for data, size in zip(files, read)]
        sent = body | ({"input_references": [{"type": "image_url", "image_url": {"url": link}} for link in links]} if links else {})

        def keep(answer: dict) -> dict:
            self.state["calls"][-1]["request"] = body | ({"input_files": read} if read else {})
            png = base64.b64decode(answer["data"][0]["b64_json"], validate=True)
            if (size := measured(png))["form"] != "png":
                raise RuntimeError(f"the picture is not a PNG but a {size['form']}")
            self.path = self.new_file(name, png)
            return {"file": name} | size

        megapixels = [math.ceil(width * height / 1e6) - 1, *(math.ceil(size["width"] * size["height"] / 1e6) for size in read)]
        made = self.ask(tool, "/images", sent, using["usd_first_megapixel"] + sum(megapixels) * using["usd_next_megapixel"], json.loads, keep)
        about = {"prompt": prompt, "width": made["width"], "height": made["height"], "model": using["model"]} | chosen
        said = f'{said}: "{prompt}"' + (f"\n{given}: {', '.join(names)}" if names else "")
        return f"{said}\n\nImage metadata: {json.dumps(about, indent=2, ensure_ascii=False)}\n\nImage saved to: {self.path}"

    def generateImage(self, prompt, model="", seed=None, width=1024, height=1024, fileName="") -> str:
        return self.picture("generateImage", "Generated image from prompt", "", prompt, [], model, seed, width, height, fileName)

    def editImage(self, prompt, imageUrl, model="", seed=None, width=1024, height=1024, fileName="") -> str:
        return self.picture("editImage", "Edited image from prompt", "Input image", prompt, imageUrl, model, seed, width, height, fileName)

    def generateImageFromReference(self, prompt, imageUrl, model="", seed=None, width=1024, height=1024, fileName="") -> str:
        said = "Generated image from reference", "Reference image"
        return self.picture("generateImageFromReference", *said, prompt, imageUrl, model, seed, width, height, fileName)

    def listImageModels(self) -> str:
        return json.dumps([self.state["live"]["image"]["model"]])

    def respondAudio(self, prompt, voice="alloy", seed=None) -> str:
        using = self.state["live"]["audio"]
        if voice not in VOICES:
            raise ToolError(f"There is no voice {voice!r}. Available: {', '.join(VOICES)}")
        messages, output, name = [{"role": "user", "content": prompt}], using["max_output_tokens"], self.free("", "speech", ".wav")
        body = pinned(using) | {"messages": messages, "max_tokens": output}
        chosen = {} if seed is None else {"seed": seed}
        body |= {"modalities": ["text", "audio"], "audio": {"voice": voice, "format": "pcm16"}, "stream": True} | chosen

        def keep(answer: dict) -> dict:
            if not answer["whole"] or not answer["speech"]:
                raise RuntimeError(f"the speech did not finish: {len(answer['speech'])} bytes came")
            with wave.open(held := io.BytesIO(), "wb") as file:
                file.setparams((1, 2, RATE, 0, "NONE", None))
                file.writeframes(answer["speech"])
            wav, seconds = held.getvalue(), round(len(answer["speech"]) / 2 / RATE, 2)
            self.path = self.new_file(name, wav)
            made = {"file": name, "seconds": seconds, "bytes": len(wav), "sha256": hashlib.sha256(wav).hexdigest()}
            return made | {"transcript": answer["transcript"], "cut_off": answer["usage"]["completion_tokens"] >= output}

        made = self.ask("respondAudio", "/chat/completions", body, most_usd(using, messages, output), streamed, keep)
        told = {"prompt": prompt, "voice": voice, "model": using["model"]} | chosen
        length = f"{made['seconds']} seconds" + (f", cut off at {output} tokens" if made["cut_off"] else "")
        about = f"Transcript: {made['transcript']}\n\nAudio metadata: {json.dumps(told, ensure_ascii=False)}"
        return f"Audio has been generated: {length}.\n\n{about}\n\nAudio saved to: {self.path}"

    def listAudioVoices(self) -> str:
        return json.dumps({"voices": VOICES}, indent=2)

    def respondText(self, prompt, model="", seed=None, temperature=None, top_p=None, system="") -> str:
        using = self.using("text", model)
        messages, output = [{"role": "system", "content": system}, {"role": "user", "content": prompt}][not system:], using["max_output_tokens"]
        body = pinned(using) | {"messages": messages, "max_tokens": output, "seed": seed, "temperature": temperature, "top_p": top_p}
        body = {name: value for name, value in body.items() if value is not None}
        answer = self.ask("respondText", "/chat/completions", body, most_usd(using, messages, output), json.loads, said)
        return (answer["text"] or "(no text returned)") + (f"\n\n(cut off at {output} tokens)" if answer["finish_reason"] == "length" else "")

    def listTextModels(self) -> str:
        return json.dumps({"models": [self.state["live"]["text"]["model"]]}, indent=2)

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
