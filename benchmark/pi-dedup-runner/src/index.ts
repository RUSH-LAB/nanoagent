#!/usr/bin/env node

import {Agent, type AgentEvent, type AgentTool, type ThinkingLevel} from "@earendil-works/pi-agent-core";
import type {AssistantMessage, Message, Usage} from "@earendil-works/pi-ai";
import {setBedrockProviderModule} from "@earendil-works/pi-ai/api/bedrock-converse-stream.lazy";
import {bedrockProviderModule} from "@earendil-works/pi-ai/bedrock-provider";
import {builtinModels} from "@earendil-works/pi-ai/providers/all";
import {createCodingTools, formatSkillsForPrompt, loadSkills, SessionManager} from "@earendil-works/pi-coding-agent";
import {createMcpToolName, McpClient, normalizeMcpInputSchema, StdioTransport, toLlmContent} from "@earendil-works/pi-mcp";
import {appendFileSync, writeFileSync} from "node:fs";
import {homedir} from "node:os";
import {join} from "node:path";
import {Cleaner} from "./dedup/cleaner.js";
import {type Mode, MODES, note} from "./dedup/config.js";
import {Profiler} from "./profile.js";

export {Profiler};

// The version of PI the bundle holds and the code hash of this runner's src/, <release>+<8 hex>, defined at build
// time (build.mjs).
declare const PI_VERSION: string;

interface RunnerRequest {
  input: string;
  messages?: unknown[];
  instructions?: string | null;
  metadata?: Record<string, unknown> | null;
  workspace?: string | null;
}

interface Envelope {
  protocol: string;
  request: RunnerRequest;
  options?: Record<string, unknown>;
}

export interface PiOptions {
  provider: string;
  model: string;
  apiKeyEnv?: string;
  // The provider's endpoint, in place of the one pi-ai's catalog gives the model.
  baseUrl?: string;
  thinkingLevel: ThinkingLevel;
  systemPrompt: string;
  awsRegion?: string;
  awsProfile?: string;
  temperature?: number;
  maxTokens?: number;
  // The model's context window, in place of the one pi-ai's catalog gives the model.
  contextWindow: number;
  // What the model takes as input, in place of what pi-ai's catalog says (its `input`): PI's read tool and
  // pi-ai send an image only to a model that takes images.
  input: ("text" | "image")[];
  // "coding": PI's own coding tools (read, bash, edit, write) in the request's workspace; else none.
  tools?: "coding";
  // A variant's MCP servers (the benchmark's run.mcp_servers), whose tools PI gets besides its own.
  mcpServers: Record<string, {command: string; args: string[]}>;
  // The run's folder of raw records, where the runner keeps PI's events and messages as PI gives them.
  raw: string;
  // What the context cleaner does to each tool result before the model sees it (src/dedup/): nothing (off),
  // repetition removal (repeats), filler removal (filler), both, or both with tagged references (both-tagged).
  dedup: Mode;
  // Modes with references only (repeats, both, both-tagged): the note on references appended to the system prompt
  // (dedup_note) and a same-output rule: cross-document (dedup_xdoc) or local (dedup_same_output: local, any
  // reference into the same tool output replacing at least dedup_same_output_min_tokens); and, in any cleaning mode,
  // the recall tool (dedup_recall, on unless false).
  dedupNote: boolean;
  dedupXdoc: boolean;
  dedupLocal: number | null;
  dedupRecall: boolean;
}

// The runner ships as one bundle (build.mjs), so Bedrock's implementation is bundled rather than
// imported at run time from a file of pi-ai's that is not there.
setBedrockProviderModule(bedrockProviderModule);

const THINKING_LEVELS = new Set<ThinkingLevel>([
  "off", "minimal", "low", "medium", "high", "xhigh", "max",
]);

export function parseOptions(value: Record<string, unknown> = {}): PiOptions {
  const provider = value.provider;
  const model = value.model;
  const apiKeyEnv = value.api_key_env;
  const baseUrl = value.base_url;
  const thinkingLevel = value.thinking_level ?? "off";
  const systemPrompt = value.system_prompt ?? "You are a helpful assistant.";
  const awsRegion = value.aws_region;
  const awsProfile = value.aws_profile;
  const temperature = value.temperature;
  const maxTokens = value.max_tokens;
  const contextWindow = Number(value.context_window);
  if (!Number.isInteger(contextWindow) || contextWindow < 1) throw new Error("context_window must be a positive integer");
  const input = String(value.input_modalities ?? "").split(",");
  if (!input.includes("text") || input.some((modality) => modality !== "text" && modality !== "image")) {
    throw new Error("input_modalities must hold text and maybe image");
  }
  const tools = value.tools;
  const mcpServers = value.mcp_servers === undefined ? {} : JSON.parse(String(value.mcp_servers));
  const raw = value.raw;
  const dedup = value.dedup;
  const dedupNote = value.dedup_note ?? false;
  const dedupXdoc = value.dedup_xdoc ?? false;
  const dedupRecall = value.dedup_recall ?? true;
  const sameOutput = value.dedup_same_output;
  const sameOutputMin = value.dedup_same_output_min_tokens;
  if (typeof raw !== "string" || !raw) throw new Error("PI option 'raw' is required");
  if (typeof provider !== "string" || !provider) throw new Error("PI option 'provider' is required");
  if (typeof model !== "string" || !model) throw new Error("PI option 'model' is required");
  if (apiKeyEnv !== undefined && (typeof apiKeyEnv !== "string" || !apiKeyEnv)) {
    throw new Error("PI option 'api_key_env' must be a non-empty string");
  }
  if (baseUrl !== undefined && (typeof baseUrl !== "string" || !baseUrl)) {
    throw new Error("PI option 'base_url' must be a non-empty string");
  }
  if (typeof thinkingLevel !== "string" || !THINKING_LEVELS.has(thinkingLevel as ThinkingLevel)) {
    throw new Error("PI option 'thinking_level' is invalid");
  }
  if (typeof systemPrompt !== "string") throw new Error("PI option 'system_prompt' must be a string");
  if (awsRegion !== undefined && (typeof awsRegion !== "string" || !awsRegion)) {
    throw new Error("PI option 'aws_region' must be a non-empty string");
  }
  if (awsProfile !== undefined && (typeof awsProfile !== "string" || !awsProfile)) {
    throw new Error("PI option 'aws_profile' must be a non-empty string");
  }
  if (temperature !== undefined && (typeof temperature !== "number" || temperature < 0 || temperature > 2)) {
    throw new Error("PI option 'temperature' must be a number from 0 to 2");
  }
  if (maxTokens !== undefined && (!Number.isInteger(maxTokens) || (maxTokens as number) < 1)) {
    throw new Error("PI option 'max_tokens' must be a positive integer");
  }
  if (tools !== undefined && tools !== "coding") throw new Error("PI option 'tools' must be 'coding' when set");
  if (typeof dedup !== "string" || !MODES.has(dedup as Mode)) throw new Error("PI option 'dedup' must be one of off, repeats, filler, both or both-tagged");
  for (const [name, flag] of [["dedup_note", dedupNote], ["dedup_xdoc", dedupXdoc], ["dedup_recall", dedupRecall]] as const) {
    if (typeof flag !== "boolean") throw new Error(`PI option '${name}' must be true or false`);
  }
  for (const [name, flag] of [["dedup_note", dedupNote], ["dedup_xdoc", dedupXdoc]] as const) {
    if (flag && dedup !== "repeats" && dedup !== "both" && dedup !== "both-tagged") throw new Error(`PI option '${name}' needs dedup repeats, both or both-tagged, not ${dedup}`);
  }
  if (!dedupRecall && dedup === "off") throw new Error("PI option 'dedup_recall' needs a cleaning mode: off has no recall tool");
  if (sameOutput !== undefined && sameOutput !== "local") throw new Error("PI option 'dedup_same_output' must be 'local' when set");
  if ((sameOutput === undefined) !== (sameOutputMin === undefined)) throw new Error("PI options 'dedup_same_output' and 'dedup_same_output_min_tokens' go together");
  if (sameOutputMin !== undefined && (!Number.isInteger(sameOutputMin) || (sameOutputMin as number) < 1)) throw new Error("PI option 'dedup_same_output_min_tokens' must be a positive integer");
  if (sameOutput !== undefined && dedup !== "repeats" && dedup !== "both" && dedup !== "both-tagged") throw new Error(`PI option 'dedup_same_output' needs dedup repeats, both or both-tagged, not ${dedup}`);
  if (sameOutput !== undefined && dedupXdoc) throw new Error("PI options 'dedup_same_output' and 'dedup_xdoc' are one or the other");
  return {
    provider,
    model,
    apiKeyEnv: apiKeyEnv as string | undefined,
    baseUrl: baseUrl as string | undefined,
    thinkingLevel: thinkingLevel as ThinkingLevel,
    systemPrompt,
    awsRegion: awsRegion as string | undefined,
    awsProfile: awsProfile as string | undefined,
    temperature: temperature as number | undefined,
    maxTokens: maxTokens as number | undefined,
    contextWindow,
    input: input as ("text" | "image")[],
    tools,
    mcpServers,
    raw,
    dedup: dedup as Mode,
    dedupNote: dedupNote as boolean,
    dedupXdoc: dedupXdoc as boolean,
    dedupLocal: sameOutput === undefined ? null : sameOutputMin as number,
    dedupRecall: dedupRecall as boolean,
  };
}

export function usageFields(usage: Usage): {usage: Record<string, number>; cost: number} {
  const normalized: Record<string, number> = {
    // PI splits uncached input, cache reads, and cache writes. taskbench follows the
    // OpenAI convention where prompt_tokens is the full input and cached_tokens is a subset.
    prompt_tokens: usage.input + usage.cacheRead + usage.cacheWrite,
    completion_tokens: usage.output,
    total_tokens: usage.totalTokens,
    cached_tokens: usage.cacheRead,
    cache_write_tokens: usage.cacheWrite,
  };
  if (usage.cacheWrite1h !== undefined) normalized.cache_write_1h_tokens = usage.cacheWrite1h;
  if (usage.reasoning !== undefined) normalized.reasoning_tokens = usage.reasoning;
  return {
    usage: normalized,
    cost: usage.cost.total,
  };
}

export function messageText(message: AssistantMessage): string {
  return message.content
    .filter((part): part is Extract<typeof part, {type: "text"}> => part.type === "text")
    .map((part) => part.text)
    .join("");
}

export function promptText(request: RunnerRequest): string {
  const transcript = (request.messages ?? []).map((message, index) => {
    if (!message || typeof message !== "object") {
      throw new Error(`request.messages[${index}] must be an object`);
    }
    const row = message as {role?: unknown; content?: unknown};
    if (row.role !== "user" && row.role !== "assistant") {
      throw new Error(`request.messages[${index}] must have a user or assistant role`);
    }
    if (typeof row.content !== "string") {
      throw new Error(`request.messages[${index}].content must be a string`);
    }
    return `${row.role === "user" ? "User" : "Assistant"}:\n${row.content}`;
  });
  return transcript.length
    ? `Conversation history:\n\n${transcript.join("\n\n")}\n\nCurrent user request:\n${request.input}`
    : request.input;
}

/** PI's coding tools in the request's workspace, when the options ask for them. */
function codingTools(options: PiOptions, request: RunnerRequest) {
  if (options.tools !== "coding") return [];
  if (!request.workspace) throw new Error("PI's coding tools need request.workspace");
  return createCodingTools(request.workspace);
}

/** The tools of a variant's MCP servers, each started in the workspace by PI's own MCP client (pi-mcp, as PI's CLI
 * starts its servers) and named as PI's CLI names them (mcp__<server>__<tool>); a server that does not start fails the
 * run. The clients, closed once the run ends. */
async function mcpTools(options: PiOptions, request: RunnerRequest): Promise<{tools: AgentTool[]; clients: McpClient[]}> {
  const tools: AgentTool[] = [];
  const clients: McpClient[] = [];
  for (const [server, {command, args}] of Object.entries(options.mcpServers)) {
    const client = new McpClient({name: "pi-runner", version: PI_VERSION});
    clients.push(client);
    await client.connect(new StdioTransport({command, args, cwd: request.workspace ?? process.cwd()}));
    for (const tool of await client.listTools()) {
      tools.push({
        name: createMcpToolName(server, tool.name, (name) => tools.some((other) => other.name === name)),
        label: `${server}/${tool.name}`,
        description: tool.description?.trim() || `MCP tool ${tool.name} from server ${server}`,
        parameters: normalizeMcpInputSchema(tool.inputSchema),
        execute: async (_id, params, signal) => {
          const result = await client.callTool(tool.name, params as Record<string, unknown>, {signal});
          return {content: toLlmContent(result), details: undefined, ...(result.isError ? {isError: true} : {})};
        },
      });
    }
  }
  return {tools, clients};
}

/** What PI's own buildSystemPrompt adds to a custom system prompt when it has its coding tools: the skills it
 * finds in its home (~/.pi/agent/skills) and the workspace (.pi/skills), then the working directory. Without
 * that line the only absolute path the model knows is the skill's, so it writes its files there. A skill PI
 * cannot load (it drops it, with a diagnostic) fails the run. */
function codingSection(options: PiOptions, request: RunnerRequest): string {
  if (options.tools !== "coding") return "";
  const {skills, diagnostics} = loadSkills({cwd: request.workspace!, agentDir: join(homedir(), ".pi", "agent"), skillPaths: [], includeDefaults: true});
  if (diagnostics.length) throw new Error(`PI could not load its skills: ${diagnostics.map((entry) => `${entry.path}: ${entry.message}`).join("; ")}`);
  return `${formatSkillsForPrompt(skills)}\nCurrent working directory: ${request.workspace!.replace(/\\/g, "/")}\n`;
}

/** A tool's result: its text parts as they are, any other part (an image) as its JSON. */
function resultText(result: {content?: {type: string; text?: string}[]} | undefined): string {
  return (result?.content ?? []).map((part) => (part.type === "text" ? part.text ?? "" : JSON.stringify(part))).join("");
}

function write(event: Record<string, unknown>): void {
  process.stdout.write(`${JSON.stringify(event)}\n`);
}

async function readEnvelope(): Promise<Envelope> {
  let input = "";
  for await (const chunk of process.stdin) input += chunk.toString();
  const value = JSON.parse(input.trim()) as Envelope;
  if (!value || value.protocol !== "taskbench.runner.v1" || typeof value.request !== "object") {
    throw new Error("unsupported runner protocol");
  }
  if (typeof value.request.input !== "string" || !value.request.input.trim()) {
    throw new Error("request.input must be a non-empty string");
  }
  return value;
}

async function main(): Promise<void> {
  let agent: Agent | undefined;
  let clients: McpClient[] = [];
  let cleaner: Cleaner | undefined;
  try {
    const envelope = await readEnvelope();
    const options = parseOptions(envelope.options);
    if (options.awsRegion) process.env.AWS_REGION = options.awsRegion;
    if (options.awsProfile) process.env.AWS_PROFILE = options.awsProfile;
    const models = builtinModels();
    const found = models.getModel(options.provider, options.model);
    if (!found) throw new Error(`PI model not found: ${options.provider}/${options.model}`);
    const model = {...found, contextWindow: options.contextWindow, input: options.input, ...(options.baseUrl ? {baseUrl: options.baseUrl} : {})};
    // pi-ai's own error for a provider with no key says only that it is "not configured".
    const keyed = options.apiKeyEnv
      ? Boolean(process.env[options.apiKeyEnv])
      : (await models.getAvailable()).some((available) => available.provider === model.provider);
    if (!keyed) {
      const provider = models.getProviders().find((entry) => entry.id === model.provider)?.name ?? model.provider;
      throw new Error(`No ${provider} API key is set${options.apiKeyEnv ? ` (${options.apiKeyEnv})` : ""}: add one to run ${model.name}`);
    }
    const instructions = envelope.request.instructions?.trim();
    const base = options.systemPrompt + codingSection(options, envelope.request);
    const prompted = instructions ? `${base.trim()}\n\nApplication instructions:\n${instructions}` : base;
    const systemPrompt = options.dedupNote ? `${prompted.trimEnd()}\n\n${note(options.dedup === "both-tagged", options.dedupRecall)}` : prompted;
    const mcp = await mcpTools(options, envelope.request);
    clients = mcp.clients;
    // The cleaner, unless off, with its recall tool unless dedup_recall is false; a failure of it aborts the run,
    // which then fails with dedup_error.
    cleaner = options.dedup === "off" ? undefined : new Cleaner(options.dedup, options.raw, () => agent?.abort(), {xdoc: options.dedupXdoc, local: options.dedupLocal, recall: options.dedupRecall});
    agent = new Agent({
      initialState: {systemPrompt, model, thinkingLevel: options.thinkingLevel, tools: [...codingTools(options, envelope.request), ...mcp.tools, ...(cleaner?.tools() ?? [])]},
      ...(cleaner ? {transformContext: cleaner.transform} : {}),
      // The run's sampling settings go with every model call.
      streamFn: (callModel, context, streamOptions) => models.streamSimple(callModel, context, {
        ...streamOptions,
        ...(options.temperature === undefined ? {} : {temperature: options.temperature}),
        ...(options.maxTokens === undefined ? {} : {maxTokens: options.maxTokens}),
      }),
      getApiKey: options.apiKeyEnv ? () => process.env[options.apiKeyEnv!] : undefined,
    });
    process.once("SIGTERM", () => agent?.abort());
    // The model the agent runs, as PI holds it.
    const held = agent.state.model;
    writeFileSync(join(options.raw, "pi.model.json"), JSON.stringify({provider: held.provider, id: held.id, contextWindow: held.contextWindow, input: held.input, maxTokens: held.maxTokens}));

    const profiler = new Profiler();
    const passed = (step: Record<string, unknown> | undefined) => {
      if (step) write({type: "step", step: step.step, cost: 0, usage: step.usage, metrics: step});
    };
    const toolArguments = new Map<string, unknown>();
    let cost = 0;
    // PI's own records: its session file, kept as PI's coding agent keeps one (every message as it ends), and
    // its events, each as PI gives it but a message update's running copy of the message so far (the sum of
    // the deltas before it, which would grow the file with the square of the reply).
    const session = SessionManager.create(envelope.request.workspace ?? process.cwd(), join(options.raw, "pi-session"));
    const events = join(options.raw, "pi.events.jsonl");
    agent.subscribe((event: AgentEvent) => {
      const recorded = event.type === "message_update"
        ? {type: event.type, assistantMessageEvent: {...event.assistantMessageEvent, partial: undefined}}
        : event;
      appendFileSync(events, `${JSON.stringify(recorded)}\n`);
      if (event.type === "message_end" && ["user", "assistant", "toolResult"].includes(event.message.role)) {
        session.appendMessage(event.message as Message);
      }
      // Every kind of event pi-agent-core 1.8.0 gives (AgentEvent, its dist/types.d.ts) and every kind of update of a
      // streaming reply (pi-ai 1.8.0's AssistantMessageEvent): the switches are exhaustive, so a kind the installed
      // types add fails the build, and one outside them fails the run (a listener's throw fails PI's run with its message).
      switch (event.type) {
        case "turn_start":
          passed(profiler.modelStart());
          break;
        case "message_start":
          // A user or tool-result message: the prompt (handed over as the prompt event) or a tool's result (tool_execution_end).
          if (event.message.role === "assistant") write({type: "call"});
          break;
        case "message_update": {
          const update = event.assistantMessageEvent;
          switch (update.type) {
            case "text_delta":
              profiler.firstToken();
              write({type: "delta", kind: "content", text: update.delta});
              break;
            case "thinking_delta":
              profiler.firstToken();
              write({type: "delta", kind: "reasoning", text: update.delta});
              break;
            case "toolcall_delta":
              // A tool call's arguments as they stream: the call comes whole at tool_execution_start.
              profiler.firstToken();
              break;
            case "start":
            case "text_start":
            case "text_end":
            case "thinking_start":
            case "thinking_end":
            case "toolcall_start":
            case "toolcall_end":
            case "done":
            case "error":
              // A block's bounds, and the reply's end: its deltas carry the text, and message_end its end, error included.
              break;
            default:
              throw new Error(`PI streamed an update of a kind the relay does not know: ${JSON.stringify(update satisfies never).slice(0, 500)}`);
          }
          break;
        }
        case "message_end":
          // A user or tool-result message: the prompt or a tool's result, as at message_start.
          if (event.message.role === "assistant") {
            const message = event.message;
            const failed = message.stopReason === "error" || message.stopReason === "aborted";
            profiler.modelEnd(usageFields(message.usage).usage, failed ? message.errorMessage ?? message.stopReason : null);
            if (failed) write({type: "note", kind: "error", text: message.errorMessage ?? message.stopReason});
            cost += message.usage.cost.total;
          }
          break;
        case "tool_execution_start":
          toolArguments.set(event.toolCallId, event.args);
          profiler.toolStart(event.toolCallId, event.toolName);
          write({type: "tool_start", id: event.toolCallId, name: event.toolName});
          break;
        case "tool_execution_update":
          // A running tool's partial result: its whole result comes at tool_execution_end.
          break;
        case "tool_execution_end":
          profiler.toolEnd(event.toolCallId, event.isError);
          write({
            type: "tool",
            id: event.toolCallId,
            name: event.toolName,
            arguments: toolArguments.get(event.toolCallId) ?? {},
            output: resultText(event.result),
            is_error: event.isError,
          });
          break;
        case "turn_end":
          passed(profiler.close());
          break;
        case "agent_start":
        case "agent_end":
          // The run's bounds: the runner hands over the prompt and reads the final message itself.
          break;
        default:
          throw new Error(`PI gave an event of a kind the relay does not know: ${JSON.stringify(event satisfies never).slice(0, 500)}`);
      }
    });

    const prompt = promptText(envelope.request);
    write({type: "prompt", text: prompt, system: systemPrompt});
    await agent.prompt(prompt);
    if (cleaner?.failure) {
      write({type: "error", code: "dedup_error", version: PI_VERSION, error: `the context cleaner failed: ${cleaner.failure}`});
      return;
    }
    const final = [...agent.state.messages].reverse().find(
      (message): message is AssistantMessage => message.role === "assistant",
    );
    if (!final) throw new Error("PI completed without an assistant message");
    if (final.stopReason === "error" || final.stopReason === "aborted") {
      write({type: "error", code: `pi_${final.stopReason}`, version: PI_VERSION, error: final.errorMessage ?? final.stopReason});
      return;
    }
    const profile = profiler.finish();
    write({
      type: "done",
      version: PI_VERSION,
      answer: messageText(final),
      steps: (profile.steps as unknown[]).length,
      usage: profile.usage,
      cost,
      error: null,
      metrics: {...profile, reported: {cost}},
    });
  } catch (error) {
    write({type: "error", code: "pi_error", version: PI_VERSION, error: error instanceof Error ? error.message : String(error)});
  } finally {
    cleaner?.summarize();
    await Promise.all(clients.map((client) => client.close()));
  }
}

await main();
