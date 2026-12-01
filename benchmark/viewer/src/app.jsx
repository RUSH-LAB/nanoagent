// The run viewer: a grid of task / use case × model · harness, and one run on a full-window page: its task
// (system prompt, user prompt, skill), trace, output, check and efficiency, in that order, each collapsible.
// #run=<folder>&section=trace opens a run at that section; &skill=open expands the skill.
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
import {Switch} from '@astryxdesign/core/Switch';
import {Spinner} from '@astryxdesign/core/Spinner';
import {Heading, Text} from '@astryxdesign/core/Text';
import './app.css';

const sec = (x) => `${Number(x).toFixed(x < 10 ? 2 : 1)} s`;
const usd = (x) => `$${Number(x).toFixed(4)}`;
const num = (x) => Number(x).toLocaleString();
const SEP = '\u0000';
const SECTIONS = [['task', 'Task'], ['trace', 'Trace'], ['output', 'Output'], ['check', 'Check'], ['efficiency', 'Efficiency']];
const OPEN = {task: true, trace: false, output: true, check: true, efficiency: false};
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
  const [old, setOld] = useState(false);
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
  // Only runs of each plugin's current code hash, unless old versions are asked for.
  const runs = data.runs.map((r) => ({...r, old: r.codehash !== data.current[r.task]})).filter((r) => old || !r.old);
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
          {filter('task', 'Task', uniq('task'))}
          {filter('model', 'Model', uniq('model'))}
          {filter('harness', 'Harness', uniq('harness'))}
          {filter('outcome', 'Outcome', ['right', 'wrong', 'error'])}
          <Switch label="show old versions" value={old} onChange={setOld} />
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
      <button type="button" className={`cell ${r.outcome}${r.run === openRun ? ' open' : ''}`} title={`${r.codehash} · ${r.started_at} · ${sec(r.latency)} · ${usd(r.cost)}`} onClick={() => onOpen(r.run)}>
        {r.outcome}
      </button>
      {runs.length > 1 && (
        <label className="count" title="Pick another run of this cell">
          ×{runs.length}
          <select value={r.run} onChange={(e) => { setPicked(e.target.value); onOpen(e.target.value); }}>
            {runs.map((x) => <option key={x.run} value={x.run}>{x.started_at} · {x.old ? 'old version · ' : ''}{x.codehash} · {x.outcome}</option>)}
          </select>
        </label>
      )}
      {r.old && <span className="old">old version · {r.codehash}</span>}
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
          <Heading level={2} weight="semibold">{d.task} / {d.case} · {d.model} · {d.harness}</Heading>
        </div>
        <code className="folder">{d.run} · {d.codehash} · {d.current ? 'current version' : 'old version'}</code>
        <nav className="jump">{SECTIONS.map(([name, label]) => <button key={name} type="button" onClick={() => jump(name)}>{label}</button>)}</nav>
      </div>
      <div className="dbody">
        {fold('task', <>
          <Block title="System prompt · as sent to the model" value={d.system_prompt ?? 'the harness made no model request'} />
          <Block title={`Tools · ${d.tools.length} as sent to the model`} value={d.tools} />
          <Block title="User prompt" value={d.prompt} />
          <Skill text={d.skill} isOpen={skill} onOpenChange={onSkill} />
        </>)}
        {fold('trace', <Trace entries={d.trace} />)}
        {fold('output', <Output d={d} />)}
        {fold('check', <>
          <Pairs items={[['verifier', <code key="v">{d.verifier}</code>]]} />
          {d.check === null ? <Block title="check(workspace) did not run: the run failed" value={d.error} /> : <Block title="check(workspace) returned:" value={d.check} />}
          <Block title="Workspace at the end (given: the case's input files; judged: the files check reads; other: what the harness left)" value={d.workspace} />
          <div className="compare">
            <Block title="EXPECTED" value={d.expected} />
            <Output d={d} />
          </div>
        </>)}
        {fold('efficiency', (
          <Pairs items={[
            ['latency', sec(d.efficiency.latency)],
            ['model time', sec(d.efficiency.model)],
            ['tool time', sec(d.efficiency.tools)],
            ['overhead', sec(d.efficiency.overhead)],
            ['tokens', `${num(d.efficiency.input_tokens)} in · ${num(d.efficiency.output_tokens)} out`],
            ['cost', usd(d.efficiency.cost)],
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
          <Text size="xs" color="secondary">Skill</Text>
          <Heading level={4} weight="semibold">{field('name')}</Heading>
          <Text color="secondary">{field('description')}</Text>
        </div>
      )}>
        <div className="skill-text"><Markdown contentWidth="100%">{match[2]}</Markdown></div>
      </Collapsible>
    </div>
  );
}

function Output({d}) {
  return d.error != null ? <Block title="error" value={d.error} />
    : <Block title="answer.json" value={d.output ?? 'none'} />;
}

function Section({name, isOpen, onToggle, children}) {
  const label = SECTIONS.find(([n]) => n === name)[1];
  return (
    <section id={`s-${name}`} className="section">
      <Collapsible chevronPosition="start" isOpen={isOpen} onOpenChange={onToggle} trigger={<Heading level={3} weight="semibold">{label}</Heading>}>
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

// transcript.json's entries as a tree holding each entry exactly once: an agent's entries in time order, a
// tool_result right under its assistant_tool_call, a subagent's entries under its subagent_started and its
// subagent_finished closing them. An entry with no such place (an unknown type, a result with no call, a
// finish with no start, an agent never started) is an error node.
function traceTree(entries) {
  const indexed = entries.map((e, i) => ({...e, i}));
  const byAgent = Map.groupBy(indexed, (e) => e.agent);
  const placed = new Set();
  const take = (e) => {
    placed.add(e.i);
    return e;
  };
  const unplaced = (agent, test) => byAgent.get(agent).find((x) => !placed.has(x.i) && test(x));
  const build = (agent) => (byAgent.get(agent) ?? []).flatMap((e) => {
    if (placed.has(e.i)) return [];
    if (!TYPES.has(e.type)) return [{kind: 'error', entry: take(e), why: `unknown entry type ${JSON.stringify(e.type)}`}];
    if (e.type === 'assistant_tool_call') {
      take(e);
      const result = unplaced(agent, (r) => r.type === 'tool_result' && r.tool_call_id === e.tool_call_id);
      return [{kind: 'call', entry: e, result: result && take(result)}];
    }
    if (e.type === 'tool_result') return [{kind: 'error', entry: take(e), why: `no assistant_tool_call with tool_call_id ${e.tool_call_id}`}];
    if (e.type === 'subagent_started') {
      take(e);
      const children = build(e.subagent_id);
      const finish = unplaced(agent, (f) => f.type === 'subagent_finished' && f.subagent_id === e.subagent_id);
      return [{kind: 'subagent', entry: e, children, finish: finish && take(finish)}];
    }
    if (e.type === 'subagent_finished') return [{kind: 'error', entry: take(e), why: `no subagent_started for subagent ${e.subagent_id}`}];
    return [{kind: 'entry', entry: take(e)}];
  });
  const tree = build('main');
  for (const e of indexed) {
    if (!placed.has(e.i)) tree.push({kind: 'error', entry: take(e), why: `agent ${JSON.stringify(e.agent)} has no subagent_started`});
  }
  return tree;
}

// The trace: every entry of transcript.json, each labelled by its type, its time and its model call.
function Trace({entries}) {
  if (!entries.length) return <Text color="secondary">The harness recorded no entries.</Text>;
  return <Nodes nodes={traceTree(entries)} />;
}

function Nodes({nodes}) {
  return <div className="timeline">{nodes.map((n) => <Node key={n.entry.i} node={n} />)}</div>;
}

function Node({node}) {
  const {kind, entry} = node;
  if (kind === 'call') {
    return (
      <div className="pair">
        <Entry e={entry} />
        <div className="nested">{node.result ? <Entry e={node.result} /> : <Missing text={`no tool_result for ${entry.tool_call_id}`} />}</div>
      </div>
    );
  }
  if (kind === 'subagent') {
    return (
      <div className="pair">
        <Entry e={entry} />
        <div className="nested">
          <Nodes nodes={node.children} />
          {node.finish ? <Entry e={node.finish} /> : <Missing text={`no subagent_finished for ${entry.subagent_id}`} />}
        </div>
      </div>
    );
  }
  return <Entry e={entry} why={node.why} />;
}

function Missing({text}) {
  return <div className="ev error"><Text size="sm">error: {text}</Text></div>;
}

// Tool-call arguments arrive as a JSON string; shown indented when they parse, as sent when they don't.
function parsed(args) {
  try {
    return JSON.parse(args);
  } catch {
    return args;
  }
}

// One entry: its type, time and model call, the metadata it carries, and its whole content.
function Entry({e, why}) {
  const head = [why ? `error: ${why} · ${e.type}` : e.type, `t ${Number(e.t).toFixed(2)} s`, e.model_call == null ? 'no model call' : `model call ${e.model_call}`];
  if (e.type === 'assistant_tool_call') head.push(e.content.name, e.tool_call_id);
  if (e.type === 'tool_result') head.push(e.tool_call_id, e.exit_code == null ? 'no exit code' : `exit ${e.exit_code}`, ...(e.is_error ? ['is_error'] : []));
  if (e.type === 'subagent_started' || e.type === 'subagent_finished') head.push(e.subagent_id);
  const value = e.type === 'assistant_tool_call' ? parsed(e.content.arguments) : e.type === 'subagent_started' ? parsed(e.content) : e.content;
  const tone = why || e.type === 'harness_error' || (e.type === 'tool_result' && e.is_error) ? 'error'
    : e.type.startsWith('assistant_') ? 'assistant' : e.type.startsWith('injected_') || e.type === 'harness_retry' ? 'injected' : '';
  return (
    <div className={`ev ${tone}`} data-entry={e.i}>
      <Block title={head.join(' · ')} value={value} />
    </div>
  );
}

createRoot(document.getElementById('root')).render(
  <Theme theme={neutralTheme}>
    <App />
  </Theme>,
);
