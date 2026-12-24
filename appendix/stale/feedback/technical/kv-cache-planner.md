# [ ] kv-cache-planner

**Decision: Technical. A real and valuable need, but too technical for the released set: sizing an AI model's memory on a graphics card (model size, memory per conversation, how many conversations fit) is a job for AI engineers, not an everyday need. Kept, not dropped, outside the release**

Author: Rixin Liu (RixinLiu)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, GPU memory sizing

Difficulty: Medium
  - Reason: The agent must read the right numbers from the settings file (filling in the ones it leaves out and ignoring the rest), count the model's numbers exactly (shared input and output tables, extra bias numbers), mix units correctly (GiB is 1024³ bytes, GB is 1000³), and handle a model that does not fit at all

Skill summary: Someone about to run an AI chat model on their own graphics card asks whether it fits and how many conversations it can handle at once; from the model's published settings file and the card's memory, it works out how much memory the model itself takes, how much extra memory each word of a conversation needs, and how many conversations fit at once; for example, Llama 3.1 8B (about 8 billion numbers, 16 GB) on an 80 GiB H100 with 4 GiB held back leaves room for 61 conversations of 8,192 words each, at 1 GiB per conversation

Background (non-technical general description): AI chat models run on graphics cards, which have a fixed amount of memory. The model itself takes part of it, and every conversation in progress needs more, growing with each word, to remember what was said so far. Before running a model, people check whether it fits on their card and how many conversations it can serve at the same time, using the settings file published with the model (for example on Hugging Face, where open models are shared). AI engineers and hobbyists running models on their own computers ask this

## [ ] Task prompt

- Example: I'm serving the model whose config is attached on one 80 GiB H100. vLLM keeps about 4 GiB for itself (CUDA context, activations). Each request needs room for 8192 tokens and the KV cache stays in the model's own dtype. How many concurrent sequences can I fit? Please show the sizes along the way.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone serving a language model on a GPU can use it, and it can work together with other deployment and sizing skills
- Unique and specific to the task prompt: No
  - Reason: It works for any model config.json and any GPU, not just these five
- Reasonable: Yes
  - Reason: People running AI models do need to know whether a model fits on a graphics card and how many conversations it can serve, but only AI engineers ask
- Why this specific skill: It fixes the standard way to count a model's numbers and its memory per word from the settings file, and which units mean what, so every answer comes out the same
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the six sizes the prompts ask for. The expected values are computed by plan.py from the case's config.json and the GPU, reserved memory, context and KV dtype copied from the prompt (checked against each prompt). The six labelled lines and plain digits are stated in the skill's Output format
- Too vague, what it would miss: Not too vague; every one of the six numbers is compared exactly as text
- Corner cases: None found; case 3 has negative usable bytes and max batch 0, and plan.py keeps the sign and returns 0 as the skill says

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #78 (RixinLiu, rl165): Tasks (rl165, yw251): cases 006-010 for seven kept tasks and three new deterministic tasks

- Merged: yes (the merge keeps staff's removal of bpe-tokenize and cipher-crack)
- What changed: cases 006–010 (use-cases/006–010.json, their files/006–010/, verifiers/verifier_006–010.py); skill and solver unchanged
- Review points it touches: Decision (technical, kept outside the release): unchanged by this PR. Verifier: the 10-case check passes on the merged branch
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

| Field | Before (staff review, old version) | Now (current task) |
|---|---|---|
| Decision | Technical: a real need, but sizing a model's GPU memory is a job for AI engineers, kept outside the release | Still holds: PR #78 added only cases 006-010; the audience and the job are unchanged |
| Task prompt | Natural (001: "I'm serving the model whose config is attached on one 80 GiB H100…") | 007 is natural ("Trying to squeeze the attached model onto a 24 GiB card…"); 008 and 010 read like a spec ("compute the exact parameter count, byte figures, and batch capacity"), and 006/010 hint the trap ("this multi-head model", "our multi-query attention checkpoint") |
| Skills | Bundle; fixes the Llama-style parameter count, KV size and units | Unchanged (`skill/plan-kv-cache/SKILL.md` not in the PR diff) |
| Verifier | Six labelled lines compared exactly; values computed by plan.py from config.json and the prompt's GPU, reserve, context, KV dtype | Same: verifier_006-010 call `lines()` with arguments that match each prompt (checked); the skill states every rule plan.py uses |
| Use cases | 001-005 | 001-010; 006 (MHA by default, head_dim, bias, fp8), 007 (weights fit, one 64k sequence does not: max batch 0), 009 (float32 KV) add new paths; 008 and 010 are weak (below). Configs 006, 007, 009, 010 are not published models (e.g. 007 is a 40-layer Llama, 009 a 2560-wide Qwen2) |
| Difficulty | Medium | Medium; unchanged |

- Open points from the staff review: the staff review raised no verifier issue; the only point, too technical for the release, is still open and is by design (Decision above).
- New problems:
  - 008 repeats 003: `use-cases/files/008/config.json` is the same Llama 70B as 003 (diff only adds keys at their defaults), same answer shape (negative usable bytes, max batch 0; parameters 70553706496 in both).
  - 010's bfloat16 KV dtype has no effect: the weights are float16, also 2 bytes (`use-cases/files/010/config.json`), so taking the weights' dtype by mistake still passes; 008's bfloat16 equals its own torch_dtype too.
  - 006 is labelled `Gemma2ForCausalLM` (`use-cases/files/006/config.json:3`) but is not a real Gemma 2 config (no num_key_value_heads, attention_bias true, vocab 128000), and the skill's Llama formula does not count Gemma 2's extra norms, so the expected count is not the real model's.
  - The verifiers' docstrings name the trap each case tests (e.g. `verifiers/verifier_010.py:1` "MQA (kv_heads=1), omitted optional booleans"); not seen by the agent, harmless.
- **Suggested decision: technical** — The new cases are verified correctly and the task is unchanged, so the decision stays technical. If it is ever released, replace 008 and 010, and 006 with a real config.
