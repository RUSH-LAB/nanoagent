// The run viewer: a grid of task / use case × model · harness, and one run on a full-window page: result.json's
// given, transcript.json's entries, then result.json's result, workspace and efficiency, each collapsible.
// Every label is the name of the field or entry type it shows.
// #run=<folder>&section=transcript opens a run at that section; &skill=open expands the skill.
import {useEffect, useState} from 'react';
import {createRoot} from 'react-dom/client';
import {Theme} from '@astryxdesign/core/theme';
import {neutralTheme} from '@astryxdesign/theme-neutral/built';
import {Button} from '@astryxdesign/core/Button';
import {CodeBlock} from '@astryxdesign/core/CodeBlock';
import {Collapsible} from '@astryxdesign/core/Collapsible';
import {EmptyState} from '@astryxdesign/core/EmptyState';
import {Markdown} from '@astryxdesign/core/Markdown';
import {MetadataList, MetadataListItem} from '@astryxdesign/core/MetadataList';
import {Selector} from '@astryxdesign/core/Selector';
import {Spinner} from '@astryxdesign/core/Spinner';
import {Heading, Text} from '@astryxdesign/core/Text';
import './app.css';

const sec = (x) => `${Number(x).toFixed(x < 10 ? 2 : 1)} s`;
const usd = (x) => `$${Number(x).toFixed(4)}`;
const num = (x) => Number(x).toLocaleString();
const SEP = '\u0000';
const SECTIONS = ['given', 'transcript', 'result', 'workspace', 'efficiency'];
const OPEN = {given: true, transcript: false, result: true, workspace: false, efficiency: false};
const STORED = 'viewer.sections';

// Which sections are open, kept in localStorage across runs; the defaults when it can't be read.
function storedSections() {
  try {
    return {...OPEN, ...JSON.parse(localStorage.getItem(STORED) ?? '{}')};
  } catch {
    return OPEN;
  }
}

async function api(path) {
  const response = await fetch(path);
  if (!response.ok) throw new Error(`${path}: ${response.status} ${await response.text()}`);
  return response.json();
}

const fromHash = () => {
  const params = new URLSearchParams(location.hash.slice(1));
  return {run: params.get('run'), section: params.get('section'), skill: params.get('skill') === 'open'};
};

// Text shown whole, never cut: a tall block scrolls inside its frame and its header collapses it.
// Plain text wraps; JSON and code keep their lines and scroll sideways inside the block.
function Block({value, title, language}) {
  const code = typeof value === 'string' ? value : JSON.stringify(value, null, 2);
  const lang = language ?? (typeof value === 'string' ? 'plaintext' : 'json');
  return (
    <CodeBlock code={code} title={title} language={lang} isWrapped={lang === 'plaintext'} width="100%" size="sm"
      hasLanguageLabel={false} isCollapsible collapsibleThreshold={2} maxHeight={560} />
  );
}

function App() {
  const [data, setData] = useState(null);
  const [filters, setFilters] = useState({task: null, model: null, harness: null, outcome: null});
  const [open, setOpen] = useState(fromHash);

  useEffect(() => {
    const load = () => api('/api/runs').then(setData);
    load();
    const timer = setInterval(load, 5000);
    return () => clearInterval(timer);
  }, []);
  useEffect(() => {
    history.replaceState(null, '', open.run
      ? `#${new URLSearchParams({run: open.run, ...(open.section && {section: open.section}), ...(open.skill && {skill: 'open'})})}` : location.pathname);
  }, [open]);

  if (data == null) return <div className="center"><Spinner label="Loading runs" /></div>;
  // The server serves only runs of each task's current code.
  const runs = data.runs;
  const uniq = (key) => [...new Set(runs.map((r) => r[key]))].sort();
  const shown = runs.filter((r) => Object.entries(filters).every(([k, v]) => !v || r[k] === v));
  const filter = (key, label, options) => (
    <Selector label={label} isLabelHidden size="sm" width={180} hasClear placeholder={label} options={options} value={filters[key]} onChange={(v) => setFilters({...filters, [key]: v})} />
  );
  return (
    <div className="page">
      <header className="top">
        <Heading level={1} weight="semibold">Benchmark runs</Heading>
        <div className="filters">
          {filter('task', 'task', uniq('task'))}
          {filter('model', 'model', uniq('model'))}
          {filter('harness', 'harness', uniq('harness'))}
          {filter('outcome', 'outcome', ['right', 'wrong', 'error'])}
        </div>
      </header>
      <main>
        {shown.length ? <Grid runs={shown} openRun={open.run} onOpen={(run) => setOpen({run, section: null, skill: false})} />
          : <EmptyState title={data.runs.length ? 'No run matches the filters' : 'No runs yet'} />}
      </main>
      {open.run != null && (
        <div className="runpage" role="dialog" aria-label="Run">
          <Run key={open.run} id={open.run} section={open.section} skill={open.skill}
            onSkill={(skill) => setOpen({...open, skill})} onClose={() => setOpen({run: null, section: null, skill: false})} />
        </div>
      )}
    </div>
  );
}

function Grid({runs, openRun, onOpen}) {
  const cols = [...new Set(runs.map((r) => `${r.model}${SEP}${r.harness}`))].sort();
  const rows = [...new Set(runs.map((r) => `${r.task}${SEP}${r.case}`))].sort();
  // A cell's runs (repeats, or several code hashes), latest first.
  const at = new Map();
  for (const r of runs) {
    const key = `${r.task}${SEP}${r.case}${SEP}${r.model}${SEP}${r.harness}`;
    at.set(key, [...(at.get(key) ?? []), r].sort((a, b) => b.started_at.localeCompare(a.started_at)));
  }
  return (
    <div className="grid-wrap">
      <table className="grid">
        <thead>
          <tr>
            <th className="row" />
            {cols.map((c) => {
              const [model, harness] = c.split(SEP);
              return <th key={c}><div className="col-harness">{harness}</div><div className="col-model">{model}</div></th>;
            })}
          </tr>
        </thead>
        <tbody>
          {rows.map((key) => {
            const [task, kase] = key.split(SEP);
            return (
              <tr key={key}>
                <th className="row"><span className="task">{task}</span> / <span className="case">{kase}</span></th>
                {cols.map((c) => {
                  const cell = at.get(`${key}${SEP}${c}`);
                  return <td key={c}>{cell && <Cell runs={cell} openRun={openRun} onOpen={onOpen} />}</td>;
                })}
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}

// The latest run by default; with several, a count that picks another.
function Cell({runs, openRun, onOpen}) {
  const [picked, setPicked] = useState(null);
  const r = runs.find((x) => x.run === (runs.some((y) => y.run === openRun) ? openRun : picked)) ?? runs[0];
  return (
    <div className="cellbox">
      <button type="button" className={`cell ${r.outcome}${r.run === openRun ? ' open' : ''}`} title={`task_code_hash ${r.task_code_hash} · benchmark_code_hash ${r.benchmark_code_hash} · started_at ${r.started_at} · seconds.total ${sec(r.latency)} · cost_usd ${usd(r.cost)}`} onClick={() => onOpen(r.run)}>
        {r.outcome}
      </button>
      {runs.length > 1 && (
        <label className="count" title="Pick another run of this cell">
          ×{runs.length}
          <select value={r.run} onChange={(e) => { setPicked(e.target.value); onOpen(e.target.value); }}>
            {runs.map((x) => <option key={x.run} value={x.run}>started_at {x.started_at} · task_code_hash {x.task_code_hash} · benchmark_code_hash {x.benchmark_code_hash} · outcome {x.outcome}</option>)}
          </select>
        </label>
      )}
    </div>
  );
}

function Run({id, section, skill, onSkill, onClose}) {
  const [d, setD] = useState(null);
  const [failed, setFailed] = useState(null);
  const [opened, setOpened] = useState(() => ({...storedSections(), ...(section && {[section]: true})}));
  useEffect(() => {
    api(`/api/run?run=${encodeURIComponent(id)}`).then(setD, (e) => setFailed(String(e)));
  }, [id]);
  useEffect(() => {
    if (d && (skill || section)) document.getElementById(skill ? 's-skill' : `s-${section}`)?.scrollIntoView();
  }, [d, section]);
  useEffect(() => {
    const close = (e) => e.key === 'Escape' && onClose();
    addEventListener('keydown', close);
    return () => removeEventListener('keydown', close);
  }, [onClose]);
  const toggle = (name, isOpen) => {
    const next = {...opened, [name]: isOpen};
    setOpened(next);
    try {
      localStorage.setItem(STORED, JSON.stringify(next));
    } catch {
      // Storage blocked: the choice lasts until the page reloads.
    }
  };
  if (failed) return <div className="pad"><EmptyState title="The run could not be read" description={failed} /></div>;
  if (!d) return <div className="center"><Spinner label="Loading run" /></div>;
  const jump = (name) => {
    if (!opened[name]) toggle(name, true);
    requestAnimationFrame(() => document.getElementById(`s-${name}`).scrollIntoView({behavior: 'smooth'}));
  };
  const fold = (name, children) => <Section name={name} isOpen={opened[name]} onToggle={(isOpen) => toggle(name, isOpen)}>{children}</Section>;
  return (
    <div className="detail">
      <div className="dhead">
        <div className="dtitle">
          <Button label="← All runs" size="sm" variant="secondary" onClick={onClose} />
          <Heading level={2} weight="semibold">{d.run.task} / {d.run.case} · {d.run.model} · {d.run.harness}</Heading>
        </div>
        <code className="folder">{d.folder} · task_code_hash {d.run.task_code_hash} · benchmark_code_hash {d.run.benchmark_code_hash}</code>
        <nav className="jump">{SECTIONS.map((name) => <button key={name} type="button" onClick={() => jump(name)}>{name}</button>)}</nav>
      </div>
      <div className="dbody">
        {fold('given', <>
          <Block title="user_prompt" value={d.given.user_prompt} />
          <Skill text={d.given.skill.text} isOpen={skill} onOpenChange={onSkill} />
        </>)}
        {fold('transcript', <Trace entries={d.entries} modelCalls={d.model_calls} />)}
        {fold('result', <>
          <Pairs items={[['verifier', <code key="v">tasks/{d.run.task}/{d.result.verifier}</code>]]} />
          {d.result.error != null && <Block title="error" value={d.result.error} />}
          <Block title="check" value={d.result.check} />
          <Block title="final_message" value={d.result.final_message} />
          <div className="compare">
            <Block title="expected" value={d.result.expected} />
            <Block title="answer_json" value={d.result.answer_json} />
          </div>
        </>)}
        {fold('workspace', <Block title="workspace" value={d.workspace} />)}
        {fold('efficiency', (
          <Pairs items={[
            ...Object.entries(d.efficiency.seconds).map(([k, v]) => [`seconds.${k}`, v == null ? 'null' : sec(v)]),
            ...Object.entries(d.efficiency.tokens).map(([k, v]) => [`tokens.${k}`, num(v)]),
            ['cost_usd', usd(d.efficiency.cost_usd)],
            ['model_calls', num(d.efficiency.model_calls)],
            ['tool_calls', num(d.efficiency.tool_calls)],
          ]} />
        ))}
      </div>
    </div>
  );
}

// SKILL.md: the name and description from its frontmatter, then its body as markdown.
function Skill({text, isOpen, onOpenChange}) {
  const match = text.match(/^---\n([\s\S]*?)\n---\n([\s\S]*)$/);
  if (!match) throw new Error('SKILL.md has no frontmatter');
  const field = (name) => {
    const value = match[1].match(new RegExp(`^${name}:\\s*(.+)$`, 'm'));
    if (!value) throw new Error(`SKILL.md's frontmatter has no ${name}`);
    return value[1].trim();
  };
  return (
    <div id="s-skill" className="skill">
      <Collapsible isOpen={isOpen} onOpenChange={onOpenChange} trigger={(
        <div className="skill-head">
          <Text size="xs" color="secondary">skill</Text>
          <Heading level={4} weight="semibold">{field('name')}</Heading>
          <Text color="secondary">{field('description')}</Text>
        </div>
      )}>
        <div className="skill-text"><Markdown contentWidth="100%">{match[2]}</Markdown></div>
      </Collapsible>
    </div>
  );
}

function Section({name, isOpen, onToggle, children}) {
  return (
    <section id={`s-${name}`} className="section">
      <Collapsible chevronPosition="start" isOpen={isOpen} onOpenChange={onToggle} trigger={<Heading level={3} weight="semibold">{name}</Heading>}>
        <div className="section-body">{children}</div>
      </Collapsible>
    </section>
  );
}

function Pairs({items}) {
  return (
    <MetadataList label={{position: 'start', width: 140}}>
      {items.map(([label, value]) => <MetadataListItem key={label} label={label}>{value}</MetadataListItem>)}
    </MetadataList>
  );
}

// The 15 types an entry of transcript.json can have (run.Transcript); any other is shown as an error.
const TYPES = new Set(['system_prompt', 'tool_definitions', 'user_prompt', 'assistant_reasoning', 'assistant_message', 'assistant_tool_call', 'tool_result',
  'injected_system_message', 'injected_user_message', 'injected_developer_message', 'harness_error', 'harness_retry', 'context_compaction',
  'subagent_started', 'subagent_finished']);

// transcript.json's entries in time order, grouped: each model call (model_calls) holds the entries it
// produced, from its sent; each tool execution holds its tool_result, from its started_at; every other entry
// is a row of its own at its t. An entry with no such place (an unknown type, an entry of a model call
// model_calls lacks, a tool_result with no assistant_tool_call) is a row marked as an error.
function traceGroups(entries, modelCalls) {
  const indexed = entries.map((e, i) => ({...e, i}));
  const calls = new Map(modelCalls.map((c) => [c.model_call, {kind: 'call', call: c, entries: [], at: c.sent, i: Infinity}]));
  const called = new Set(indexed.filter((e) => e.type === 'assistant_tool_call').map((e) => e.tool_call_id));
  const items = [...calls.values()];
  for (const e of indexed) {
    if (!TYPES.has(e.type)) items.push({kind: 'entry', entry: e, why: `unknown entry type ${JSON.stringify(e.type)}`, at: e.t, i: e.i});
    else if (e.type === 'tool_result') {
      items.push({kind: 'tool', entry: e, why: called.has(e.tool_call_id) ? null : `no assistant_tool_call with tool_call_id ${e.tool_call_id}`, at: e.started_at ?? e.t, i: e.i});
    } else if (e.model_call != null && calls.has(e.model_call)) {
      const group = calls.get(e.model_call);
      group.entries.push(e);
      group.i = Math.min(group.i, e.i);
    } else if (e.model_call != null) items.push({kind: 'entry', entry: e, why: `model_calls has no model call ${e.model_call}`, at: e.t, i: e.i});
    else items.push({kind: 'entry', entry: e, at: e.t, i: e.i});
  }
  return items.sort((x, y) => x.at - y.at || x.i - y.i);
}

const seconds = (x) => (x == null ? null : `${Number(x).toFixed(2)} s`);

// The trace: model calls and tool executions as groups, every other entry as a row, in time order.
function Trace({entries, modelCalls}) {
  if (!entries.length) return <Text color="secondary">The harness recorded no entries.</Text>;
  return (
    <div className="timeline">
      {traceGroups(entries, modelCalls).map((item) => {
        if (item.kind === 'call') {
          return (
            <div key={`call-${item.call.model_call}`} className="group assistant">
              <GroupHead label={`model call ${item.call.model_call}`} family="model" fields={[['sent', seconds(item.call.sent)], ['ended', seconds(item.call.ended)]]} />
              {item.entries.map((e) => <Entry key={e.i} e={e} />)}
            </div>
          );
        }
        if (item.kind === 'tool') {
          const e = item.entry;
          return (
            <div key={e.i} className={`group ${e.is_error || item.why ? 'error' : 'tool'}`}>
              <GroupHead label="tool execution" family={e.is_error || item.why ? 'error' : 'tool'} fields={[['tool_call_id', e.tool_call_id], ['started_at', seconds(e.started_at)], ['t', seconds(e.t)]]} />
              <Entry e={e} why={item.why} />
            </div>
          );
        }
        return <Entry key={item.entry.i} e={item.entry} why={item.why} alone />;
      })}
    </div>
  );
}

// A group's heading: its label as a badge colored like its entries (a model call blue, a tool execution
// green), then its fields, read as every entry's are.
function GroupHead({label, family, fields}) {
  return (
    <div className="group-head">
      <span className="group-label"><span className={`group-badge ${family}`}>{label}</span></span>
      <span className="ev-details">{fields.map(([name, v]) => <Field key={name} name={name} value={v} />)}</span>
    </div>
  );
}

// Tool-call arguments arrive as a JSON string; shown indented when they parse, as sent when they don't.
function parsed(args) {
  try {
    return JSON.parse(args);
  } catch {
    return args;
  }
}

// The family of an entry type, which colors it: setup, the model's output, a tool's execution, a turn the
// harness added, or an event of the harness.
const FAMILY = {
  system_prompt: 'setup', tool_definitions: 'setup', user_prompt: 'setup',
  assistant_reasoning: 'model', assistant_message: 'model', assistant_tool_call: 'model',
  tool_result: 'tool',
  injected_system_message: 'injected', injected_user_message: 'injected', injected_developer_message: 'injected',
  harness_error: 'error', harness_retry: 'event', context_compaction: 'event',
  subagent_started: 'event', subagent_finished: 'event',
};

// A header cell: a field of the entry (its name muted) and its value; a null value says it was not reported.
// The type's value is a badge colored by its family; a boolean reads green when false is good (is_error).
function Field({name, value}) {
  let shown = <span className="field-value">{String(value)}</span>;
  if (value == null) shown = <span className="field-value missing">not reported</span>;
  else if (name === 'type') shown = <span className={`type-badge ${FAMILY[value] ?? 'error'}`}>{value}</span>;
  else if (name === 'is_error') shown = <span className={`field-value ${value === 'true' ? 'bad' : 'good'}`}>{value}</span>;
  else if (name === 't') shown = <span className="field-value time">{value}</span>;
  return <span className="field"><span className="field-name">{name}</span>{shown}</span>;
}

// The fields of an entry beyond t and type, in a fixed order per type; tool_definitions shows how many tools its content lists.
function details(e) {
  if (e.type === 'assistant_tool_call') return [['content.name', e.content.name], ['tool_call_id', e.tool_call_id]];
  if (e.type === 'tool_result') return [['tool_call_id', e.tool_call_id], ['exit_code', e.exit_code], ['is_error', String(e.is_error)]];
  if (e.type === 'tool_definitions') return [['number of tools', e.content.length]];
  if (e.type === 'subagent_started') return [['subagent_id', e.subagent_id], ['tool_call_id', e.tool_call_id]];
  if (e.type === 'subagent_finished') return [['subagent_id', e.subagent_id]];
  return [];
}

// One entry: a header row of t, type and its details, then its whole content; alone, it is a row of its own, outside any group.
function Entry({e, why, alone}) {
  const value = e.type === 'assistant_tool_call' ? parsed(e.content.arguments) : e.type === 'subagent_started' ? parsed(e.content) : e.content;
  const tone = why || e.type === 'harness_error' ? 'error' : e.type.startsWith('injected_') || e.type === 'harness_retry' ? 'injected' : '';
  return (
    <div className={`ev${alone ? ' alone' : ''} ${tone}`} data-entry={e.i}>
      <div className="ev-head">
        <span className="ev-t"><Field name="t" value={seconds(e.t)} /></span>
        <span className="ev-type"><Field name="type" value={e.type} /></span>
        <span className="ev-details">{details(e).map(([name, v]) => <Field key={name} name={name} value={v} />)}</span>
      </div>
      <div className="ev-body">
        {why && <Text size="sm">error: {why}</Text>}
        <Block title="content" value={value} />
      </div>
    </div>
  );
}

createRoot(document.getElementById('root')).render(
  <Theme theme={neutralTheme}>
    <App />
  </Theme>,
);
