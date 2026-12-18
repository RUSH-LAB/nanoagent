import type {Line} from "./text.js";

/** The documents one tool output holds, for the cross-document rule (the option dedup_xdoc): each line's document,
 * named by every header above it that opens one, and whether it is quoted history.
 * - A separator line, a title between two runs of = - # or * (or ==> and <==, as head and tail print), opens a
 *   document; separators with a different marker nest, as Markdown headings of different levels do, so a thread's
 *   "==== Message 2 of 6 ====" is a document inside the thread's.
 * - An email header, a From: line with a Date: and a Subject: line among the next four, opens a message, named by
 *   those lines (an Outlook-style quote's header has Sent:, and a >-quoted one starts with >).
 * - A Markdown title, "# Title" between blank lines, opens a document of that name.
 * Inside a message, lines starting with > (with the "On ... wrote:" line above them) and every line from an
 * Outlook-style quote's start (-----Original Message-----, a line of underscores, or a From: line not opening a
 * header) to the message's end are quoted.
 * An output with none of these is one document, so the rule leaves it alone. */
const SEPARATOR = /^\s*(={2,}|-{2,}|#{2,}|\*{2,}|==>)\s+(\S(?:.*\S)?)\s+(?:={2,}|-{2,}|#{2,}|\*{2,}|<==)\s*$/;
const QUOTE_START = /^(-----Original Message-----|_{20,}|From: .*)$/;
const WROTE = /^On .+ wrote:\s*$/;

/** The Date: and Subject: lines among the four after line i, when it has both. */
function header(lines: Line[], i: number): string[] | null {
  const next = lines.slice(i + 1, i + 5).map((each) => each.text).filter((each) => each.startsWith("Date: ") || each.startsWith("Subject: "));
  return next.some((each) => each.startsWith("Date: ")) && next.some((each) => each.startsWith("Subject: ")) ? next : null;
}

export interface Documents {
  name: string[];
  quoted: boolean[];
}

export function documents(lines: Line[]): Documents {
  const name: string[] = [];
  const quoted: boolean[] = [];
  let stack: {marker: string; title: string}[] = [];
  let message: string | null = null;
  let title = "";
  let quoting = false;
  lines.forEach((line, i) => {
    const text = line.text;
    const separator = SEPARATOR.exec(text);
    if (separator) {
      const at = stack.findIndex((entry) => entry.marker === separator[1]);
      stack = [...(at < 0 ? stack : stack.slice(0, at)), {marker: separator[1], title: separator[2]}];
      message = null;
      title = "";
      quoting = false;
    } else if (text.startsWith("From: ") && header(lines, i)) {
      message = [text, ...header(lines, i)!].join("\n");
      title = "";
      quoting = false;
    } else if (message !== null && QUOTE_START.test(text)) {
      quoting = true;
    } else if (/^# \S/.test(text) && (i === 0 || !lines[i - 1].text.trim()) && (i + 1 === lines.length || !lines[i + 1].text.trim())) {
      title = text;
      message = null;
      quoting = false;
    }
    name.push([...stack.map((entry) => entry.title), message ?? "", title].join("\u0000"));
    const introduces = WROTE.test(text) && i + 1 < lines.length && lines[i + 1].text.trimStart().startsWith(">");
    quoted.push(message !== null && (quoting || text.trimStart().startsWith(">") || introduces));
  });
  return {name, quoted};
}
