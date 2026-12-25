# Specification: the Pollinations app (live)

Written 25 December 2026. Branch `app-live-models`, `apps/pollinations/`. **Not Pollinations' own service**: the tools of pinkpixel-dev/MCPollinations at `9fd9bc11` (MIT, LICENSE kept, archived), answered by OpenRouter's models.

Tools, 8 of 9: `generateImage, editImage, generateImageFromReference, listImageModels, respondAudio, listAudioVoices, respondText, listTextModels`. Left out: `generateImageUrl`, since a link to an OpenRouter picture leads to an address with the account's id in it; and the arguments enhance, safe, outputPath, format.

## Data

```json
{"live": {"most_usd": 0.06,
          "text": {"model": "deepseek/deepseek-v4.1-flash-1017", "provider": "together/us", "usd_per_million": {"input": 0.375, "output": 1.5}, "max_output_tokens": 2000},
          "audio": {"model": "openai/gpt-audio-mini", "provider": "openai", "usd_per_million": {"input": 0.6, "output": 2.4}, "max_output_tokens": 2000},
          "image": {"model": "black-forest-labs/flux.2-klein-4b", "provider": "black-forest-labs", "usd_first_megapixel": 0.014, "usd_next_megapixel": 0.001}}}
```

The plan named FLUX 3 Klein. FLUX.2 Klein is used because it takes exact pixels (openrouter.ai/docs, Image Generation), which code can check; FLUX 3 answers 400 to them. 1.4 cents for the first megapixel and 0.1 for each further one, made or read (openrouter.ai/black-forest-labs/flux.2-klein-4b), against 0.9 a picture.

## The same in all three

- `live` in the data marks a task as live: `"live" in data` on any file of `use-cases/apps/`. The data is hashed with the task, so another model, price or limit retires its runs. No change in `benchmark/` was needed.
- The model is `author/model` in full: aliases (`~...-latest`), variants (`:free`) and OpenRouter's own routers are refused when the data loads. One provider, no fallback.
- Before each request its highest cost is worked out: one token a byte of text, all of `max_output_tokens`, the fees. If spent + highest > `most_usd`, the tool refuses and nothing is sent. Token prices also go to OpenRouter as `max_price`. A call that costs more than its highest fails the run.
- The key is read from the process at the call, goes only to openrouter.ai, and is cut out of every answer and error text, as is the account's id out of error text.
- Any failure (status, broken connection, a cost that is no number of 0 or more, text that is not valid Unicode, an unfinished answer) fails the run. Nothing is sent after it. Only a request whose connection broke before an answer began is sent again, as benchmark/proxy.py does, up to 3 times. Each lost sending is in `resent` of its call and counts at its highest price in the limit; one that the limit cannot pay for is not sent, and the run fails.
- `calls` in the state: `{tool, request, answer, cost_usd, generation_id}`. `cost_usd` and `generation_id` may be left out, so EXPECTED can hold a call without them.
- A verifier cannot know the text. It can check the request, and that what the agent left is the `answer` in the state. For `./run.sh check`, EXPECTED needs a made-up call in the state and the file or reply that goes with it.

## Our choices

- A picture is a new PNG in the agent's working folder: `fileName`, or the next free `picture-N.png`. A name that is taken is refused. The state holds its name, form, width, height, bytes and SHA-256, never the picture or a link.
- A picture to edit is a PNG or JPEG in that folder, by name or whole path in `imageUrl`, up to 4, 20 MB each. The case's own photos work. Links are refused: the agent downloads first. The request in the state lists them as `input_files`, with size and hash.
- Speech is saved as `speech-N.wav`; the answer has its length and words. The model *answers* the prompt: asked to say one line, it added others every time. So a case checks form and length only.
- Only an error OpenRouter types as one about the picture (`invalid_image`, `image_too_large`, `image_too_small`, `unsupported_image_format`) is the tool's failure, unless the request had to be sent again. Every other fails the run.
- The highest price of a picture: megapixels of 1,000,000 pixels, rounded up, for the picture made and each one read.
- No `hosts` are needed.

## Real calls

| Call | Result | Cost |
|---|---|---|
| Picture 1024x768 | saved, exactly that size, 5 seconds | $0.014 |
| Edit of it | saved, 6 seconds | $0.015, the highest price worked out before |
| Speech | 5.65 seconds of WAV, before it was saved as a file | $0.000367 |

Earlier, with faults now mended: two speech calls ($0.001141), a picture by link ($0.014) and an edit ($0.015).

## Unsure

An edit uploads the whole picture. benchmark/proxy.py says that uploads of 200 to 400 KB from this computer broke 1 to 8 times in 100. A broken one is sent again, so give `most_usd` room for a second sending of each edit. This has been tried on a local server only.

The runner fails a run when a harness reports a tool result over 1 MiB, as codex does when it looks at a large picture (found by nanoagent/app-core, 25 December 2026). Until that is changed, a case should ask for small pictures: 1024x768 came to about 0.5 MB, which is about 0.7 MB as base64 text. Larger ones have not been tried in a harness.
