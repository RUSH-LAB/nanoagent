// The run viewer: a grid of task case × model · harness, and one run in a drawer: its task, trace,
// output, check and efficiency, in that order. #run=<folder>&section=trace opens a run at a section.
import {useEffect, useState} from 'react';
import {createRoot} from 'react-dom/client';
import {Theme} from '@astryxdesign/core/theme';
import {neutralTheme} from '@astryxdesign/theme-neutral/built';
import {Button} from '@astryxdesign/core/Button';
import {CodeBlock} from '@astryxdesign/core/CodeBlock';
import {Drawer} from '@astryxdesign/core/Drawer';
import {EmptyState} from '@astryxdesign/core/EmptyState';
import {MetadataList, MetadataListItem} from '@astryxdesign/core/MetadataList';
import {Selector} from '@astryxdesign/core/Selector';
import {Spinner} from '@astryxdesign/core/Spinner';
import {Heading, Text} from '@astryxdesign/core/Text';
import './app.css';

const sec = (x) => `${Number(x).toFixed(x < 10 ? 2 : 1)} s`;
const usd = (x) => `$${Number(x).toFixed(4)}`;
const num = (x) => Number(x).toLocaleString();
const SEP = '\u0000';
const SECTIONS = [['task', 'Task'], ['trace', 'Trace'], ['output', 'Output'], ['check', 'Check'], ['efficiency', 'Efficiency']];

async function api(path) {
  const response = await fetch(path);
  if (!response.ok) throw new Error(`${path}: ${response.status} ${await response.text()}`);
  return response.json();
}

const fromHash = () => {
  const params = new URLSearchParams(location.hash.slice(1));
  return {run: params.get('run'), section: params.get('section')};
};

// Text shown whole, never cut: a tall block scrolls inside its frame and its header collapses it.
function Block({value, title, language}) {
  const code = typeof value === 'string' ? value : JSON.stringify(value, null, 2);
  return (
    <CodeBlock code={code} title={title} language={language ?? (typeof value === 'string' ? 'plaintext' : 'json')} isWrapped width="100%" size="sm"
      hasLanguageLabel={false} isCollapsible collapsibleThreshold={2} maxHeight={560} />
  );
}

function App() {
  const [runs, setRuns] = useState(null);
  const [filters, setFilters] = useState({task: null, model: null, harness: null, outcome: null});
  const [open, setOpen] = useState(fromHash);

  useEffect(() => {
    const load = () => api('/api/runs').then(setRuns);
    load();
    const timer = setInterval(load, 5000);
    return () => clearInterval(timer);
  }, []);
  useEffect(() => {
    history.replaceState(null, '', open.run ? `#${new URLSearchParams({run: open.run, ...(open.section && {section: open.section})})}` : location.pathname);
  }, [open]);

  if (runs == null) return <div className="center"><Spinner label="Loading runs" /></div>;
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
        </div>
      </header>
      <main>
        {shown.length ? <Grid runs={shown} openRun={open.run} onOpen={(run) => setOpen({run, section: null})} />
          : <EmptyState title={runs.length ? 'No run matches the filters' : 'No runs yet'} />}
      </main>
      <Drawer isOpen={open.run != null} onOpenChange={(isOpen) => !isOpen && setOpen({run: null, section: null})} label="Run" width="min(1000px, 94vw)" padding={0}>
        {open.run != null && <Run key={open.run} id={open.run} section={open.section} onClose={() => setOpen({run: null, section: null})} />}
      </Drawer>
    </div>
  );
}

function Grid({runs, openRun, onOpen}) {
  const cols = [...new Set(runs.map((r) => `${r.model}${SEP}${r.harness}`))].sort();
  const rows = [...new Set(runs.map((r) => `${r.task}${SEP}${r.case}`))].sort();
  const at = new Map(runs.map((r) => [`${r.task}${SEP}${r.case}${SEP}${r.model}${SEP}${r.harness}`, r]));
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
                <th className="row"><span className="task">{task}</span><span className="case">{kase}</span></th>
                {cols.map((c) => {
                  const r = at.get(`${key}${SEP}${c}`);
                  return (
                    <td key={c}>
                      {r && (
                        <button type="button" className={`cell ${r.outcome}${r.run === openRun ? ' open' : ''}`} title={`${sec(r.latency)} · ${usd(r.cost)}`} onClick={() => onOpen(r.run)}>
                          {r.outcome}
                        </button>
                      )}
                    </td>
                  );
                })}
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}

function Run({id, section, onClose}) {
  const [d, setD] = useState(null);
  const [failed, setFailed] = useState(null);
  useEffect(() => {
    api(`/api/run?run=${encodeURIComponent(id)}`).then(setD, (e) => setFailed(String(e)));
  }, [id]);
  useEffect(() => {
    if (d && section) document.getElementById(`s-${section}`)?.scrollIntoView();
  }, [d, section]);
  if (failed) return <div className="pad"><EmptyState title="The run could not be read" description={failed} /></div>;
  if (!d) return <div className="center"><Spinner label="Loading run" /></div>;
  const jump = (name) => document.getElementById(`s-${name}`).scrollIntoView({behavior: 'smooth'});
  return (
    <div className="detail">
      <div className="dhead">
        <div className="dtitle">
          <Heading level={2} weight="semibold">{d.task} / {d.case} · {d.model} · {d.harness}</Heading>
          <Button label="Close" size="sm" variant="ghost" onClick={onClose} />
        </div>
        <nav className="jump">{SECTIONS.map(([name, label]) => <button key={name} type="button" onClick={() => jump(name)}>{label}</button>)}</nav>
      </div>
      <div className="dbody">
        <Section name="task">
          <Block title="system prompt" value={d.system} />
          <Block title="user message" value={d.prompt} />
          <Block title="SKILL.md" value={d.skill} />
        </Section>
        <Section name="trace"><Trace messages={d.trace} /></Section>
        <Section name="output">
          {d.error != null ? <Block title="error" value={d.error} />
            : d.refused != null ? <Block title="refused" value={d.refused} />
              : <Block title="answer.json" value={d.output ?? 'none'} />}
        </Section>
        <Section name="check">
          <div className={`verdict ${d.outcome}`}><b>{d.outcome}</b><span>{d.verdict}</span></div>
          <Pairs items={[['verifier', <code key="v">{d.verifier} · {d.verifier_call}</code>]]} />
          {d.reference != null && <Block title="reference answer it compared against" value={d.reference} />}
        </Section>
        <Section name="efficiency">
          <Pairs items={[
            ['latency', sec(d.efficiency.latency)],
            ['model time', sec(d.efficiency.model)],
            ['tool time', sec(d.efficiency.tools)],
            ['overhead', sec(d.efficiency.overhead)],
            ['tokens', `${num(d.efficiency.input_tokens)} in · ${num(d.efficiency.output_tokens)} out`],
            ['cost', usd(d.efficiency.cost)],
          ]} />
        </Section>
      </div>
    </div>
  );
}

function Section({name, children}) {
  const label = SECTIONS.find(([n]) => n === name)[1];
  return (
    <section id={`s-${name}`} className="section">
      <Heading level={3} weight="semibold">{label}</Heading>
      {children}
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

// Tool-call arguments arrive as a JSON string; shown indented when they parse, as sent when they don't.
function parsed(args) {
  try {
    return JSON.parse(args);
  } catch {
    return args;
  }
}

function Trace({messages}) {
  if (!messages.length) return <Text color="secondary">The harness recorded no turns.</Text>;
  return (
    <div className="timeline">
      {messages.map((m, i) => (m.role === 'assistant' ? (
        <div key={i} className="ev assistant">
          {m.reasoning && <Block title="reasoning" value={m.reasoning} />}
          {m.content && <Block title="text" value={m.content} />}
          {m.tool_calls?.map((c) => <Block key={c.id} title={`call · ${c.function.name}`} value={parsed(c.function.arguments)} language="json" />)}
        </div>
      ) : (
        <div key={i} className={`ev tool${m.is_error ? ' failed' : ''}`}>
          <Block title={`result · ${m.name ?? ''}${m.is_error ? ' · failed' : ''}`} value={m.content} />
        </div>
      )))}
    </div>
  );
}

createRoot(document.getElementById('root')).render(
  <Theme theme={neutralTheme}>
    <App />
  </Theme>,
);
