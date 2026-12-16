// pi-repl and pi-py: PI with one tool, `python`, in place of its read, bash, edit and write. In pi-repl the tool runs
// code in one Python interpreter that lives for the whole run, so what one call defines (variables, imports, functions,
// data read from a file or fetched from a service) is still there at the next; in pi-py each call gets a new
// interpreter, so nothing is kept, and the two differ in that alone (and in the one sentence of the tool's description
// that says so). Its output is cut as PI's bash tool cuts a command's
// (the last 2000 lines or 50KB, the full output kept in a temp file), and like PI's bash it has a timeout only when the
// model gives one.

import type {AgentTool} from "@earendil-works/pi-agent-core";
import {DEFAULT_MAX_BYTES, DEFAULT_MAX_LINES, formatSize, truncateTail} from "@earendil-works/pi-coding-agent";
import {spawn, type ChildProcessWithoutNullStreams} from "node:child_process";
import {mkdtempSync, writeFileSync} from "node:fs";
import {tmpdir} from "node:os";
import {join} from "node:path";
import {createInterface, type Interface} from "node:readline";

// The interpreter's side. It reads one request a line on its stdin ({"code": ...}) and answers one line on its stdout
// ({"output": ..., "error": ...}); while a request runs, its file descriptors 0, 1 and 2 point elsewhere (no input; the
// output to a temp file), so neither the code nor a program it starts can touch the protocol. A final expression's
// value is printed, as in an interactive session. Each request's code is registered in linecache, so a traceback shows
// its lines.
const DRIVER = String.raw`
import ast, json, linecache, os, sys, tempfile, traceback
requests = os.fdopen(os.dup(0), "r", encoding="utf-8")
replies = os.fdopen(os.dup(1), "w", encoding="utf-8")
null = os.open(os.devnull, os.O_RDWR)
os.dup2(null, 0)
os.dup2(null, 1)
os.dup2(null, 2)
scope = {"__name__": "__main__", "__builtins__": __builtins__}
for number, line in enumerate(requests, 1):
    code = json.loads(line)["code"]
    name = "<python-%d>" % number
    linecache.cache[name] = (len(code), None, code.splitlines(True), name)
    error = False
    with tempfile.TemporaryFile() as out:
        sys.stdout.flush()
        sys.stderr.flush()
        os.dup2(out.fileno(), 1)
        os.dup2(out.fileno(), 2)
        try:
            tree = ast.parse(code, name, "exec")
            last = tree.body.pop() if tree.body and isinstance(tree.body[-1], ast.Expr) else None
            exec(compile(tree, name, "exec"), scope)
            if last is not None:
                value = eval(compile(ast.Expression(last.value), name, "eval"), scope)
                if value is not None:
                    print(repr(value))
        except SystemExit as stop:
            error = stop.code not in (None, 0)
            print("SystemExit: %s" % stop.code)
        except BaseException as failure:
            error = True
            # The traceback from the code's own frames: not this driver's, nor ast's for a syntax error.
            frames = None if isinstance(failure, SyntaxError) else failure.__traceback__.tb_next
            traceback.print_exception(type(failure), failure, frames)
        finally:
            sys.stdout.flush()
            sys.stderr.flush()
            os.dup2(null, 1)
            os.dup2(null, 2)
        out.seek(0)
        output = out.read().decode("utf-8", "replace")
    replies.write(json.dumps({"output": output, "error": error}) + "\n")
    replies.flush()
`;

// After an interrupt for a timeout, how long the code has to stop before the interpreter is killed.
const INTERRUPT_GRACE_MS = 5_000;

interface Outcome {
  output: string;
  error: boolean;
  // Why the call ended other than by the code finishing: a timeout, an abort, or the interpreter exiting.
  status?: string;
}

class Interpreter {
  private child?: ChildProcessWithoutNullStreams;
  private replies?: Interface;
  private pending?: (reply: Outcome) => void;
  private stderr = "";
  // The calls waiting their turn: one interpreter runs one call's code at a time, in the order they came.
  private queue: Promise<unknown> = Promise.resolve();

  constructor(private readonly cwd: string) {}

  private start(): ChildProcessWithoutNullStreams {
    // python3 is the task's environment's: the run's sandbox puts it first on PATH.
    const child = spawn("python3", ["-c", DRIVER], {cwd: this.cwd, env: process.env});
    this.stderr = "";
    child.stderr.on("data", (chunk: Buffer) => {
      this.stderr = (this.stderr + chunk.toString()).slice(-2000);
    });
    this.replies = createInterface({input: child.stdout});
    this.replies.on("line", (line) => {
      const reply = JSON.parse(line) as {output: string; error: boolean};
      this.settle({output: reply.output, error: reply.error});
    });
    child.on("exit", (code, signal) => {
      if (this.child === child) this.child = undefined;
      const how = signal ? `was killed (${signal})` : `exited with code ${code}`;
      this.settle({output: "", error: true, status: `The Python interpreter ${how}, so its variables are gone; the next call starts a new one.${this.stderr ? `\n${this.stderr}` : ""}`});
    });
    this.child = child;
    return child;
  }

  private settle(outcome: Outcome): void {
    const pending = this.pending;
    this.pending = undefined;
    pending?.(outcome);
  }

  run(code: string, timeoutSeconds: number | undefined, signal: AbortSignal | undefined): Promise<Outcome> {
    const turn = this.queue.then(() => this.runNow(code, timeoutSeconds, signal));
    this.queue = turn.catch(() => undefined);
    return turn;
  }

  private runNow(code: string, timeoutSeconds: number | undefined, signal: AbortSignal | undefined): Promise<Outcome> {
    const child = this.child ?? this.start();
    return new Promise<Outcome>((resolve) => {
      const timers: NodeJS.Timeout[] = [];
      let status: string | undefined;
      const onAbort = () => {
        status = "Aborted";
        child.kill("SIGKILL");
      };
      this.pending = (outcome) => {
        for (const timer of timers) clearTimeout(timer);
        signal?.removeEventListener("abort", onAbort);
        resolve(status ? {...outcome, error: true, status: status + (outcome.status ? `. ${outcome.status}` : "")} : outcome);
      };
      if (signal?.aborted) return onAbort();
      signal?.addEventListener("abort", onAbort, {once: true});
      if (timeoutSeconds !== undefined) {
        timers.push(setTimeout(() => {
          // An interrupt stops the code and keeps the interpreter's variables; a kill, if the code does not stop, loses them.
          status = `Code timed out after ${timeoutSeconds} seconds`;
          child.kill("SIGINT");
          timers.push(setTimeout(() => child.kill("SIGKILL"), INTERRUPT_GRACE_MS));
        }, timeoutSeconds * 1000));
      }
      child.stdin.write(`${JSON.stringify({code})}\n`);
    });
  }

  close(): void {
    this.child?.kill("SIGKILL");
    this.child = undefined;
  }
}

function invalidTimeout(timeout: unknown): boolean {
  return timeout !== undefined && (typeof timeout !== "number" || !Number.isFinite(timeout) || timeout <= 0);
}

// The one sentence of the tool's description in which pi-repl and pi-py differ.
const KEPT = "Variables, imports, functions and data stay defined between calls, so build on earlier results instead of redoing them.";
const NOT_KEPT = "Each call starts a new interpreter, so nothing defined in one call is kept for the next: each call does all it needs.";

/** The python tool in `cwd`, its interpreter kept for the whole run (`persistent`) or new for each call, and a close
 * that ends its interpreter. */
export function pythonTool(cwd: string, persistent: boolean): {tool: AgentTool; close: () => void} {
  // pi-repl's one interpreter for the run; pi-py makes one for each call (so its calls can run at once, as PI's bash
  // commands can) and ends it when the call does.
  const persistentInterpreter = persistent ? new Interpreter(cwd) : undefined;
  let saved = 0;
  const tool: AgentTool = {
    name: "python",
    label: "python",
    description: `Run Python code in ${persistent ? "a persistent" : "a new"} interpreter in the current working directory. ${persistent ? KEPT : NOT_KEPT} Use it for everything: files (open, os, pathlib), shell commands (subprocess) and web requests (urllib). Returns what the code prints and the value of a final expression. Output is truncated to last ${DEFAULT_MAX_LINES} lines or ${DEFAULT_MAX_BYTES / 1024}KB (whichever is hit first). If truncated, full output is saved to a temp file. Optionally provide a timeout in seconds.`,
    parameters: {
      type: "object",
      properties: {
        code: {type: "string", description: "Python code to run"},
        timeout: {type: "number", description: "Timeout in seconds (optional, no default timeout)"},
      },
      required: ["code"],
    },
    // One interpreter runs one call at a time; pi-py's calls each have their own.
    ...(persistent ? {executionMode: "sequential" as const} : {}),
    execute: async (_id, params, signal) => {
      const {code, timeout} = params as {code?: unknown; timeout?: unknown};
      if (typeof code !== "string") throw new Error("code must be a string");
      if (invalidTimeout(timeout)) throw new Error("Invalid timeout: must be a positive number of seconds");
      const interpreter = persistentInterpreter ?? new Interpreter(cwd);
      let outcome: Outcome;
      try {
        outcome = await interpreter.run(code, timeout as number | undefined, signal);
      } finally {
        if (!persistent) interpreter.close();
      }
      // Cut as PI's bash cuts a command's output, with the same note.
      const truncation = truncateTail(outcome.output);
      let text = truncation.truncated ? truncation.content : outcome.output;
      if (truncation.truncated) {
        const path = join(mkdtempSync(join(tmpdir(), "pi-python-")), `output-${++saved}.txt`);
        writeFileSync(path, outcome.output);
        const start = truncation.totalLines - truncation.outputLines + 1;
        text += truncation.truncatedBy === "lines"
          ? `\n\n[Showing lines ${start}-${truncation.totalLines} of ${truncation.totalLines}. Full output: ${path}]`
          : `\n\n[Showing lines ${start}-${truncation.totalLines} of ${truncation.totalLines} (${formatSize(DEFAULT_MAX_BYTES)} limit). Full output: ${path}]`;
      }
      if (outcome.status) text = `${text.trimEnd() ? `${text.trimEnd()}\n\n` : ""}${outcome.status}`;
      if (outcome.error) throw new Error(text || "(no output)");
      return {content: [{type: "text", text: text || "(no output)"}], details: undefined};
    },
  };
  return {tool, close: () => persistentInterpreter?.close()};
}
