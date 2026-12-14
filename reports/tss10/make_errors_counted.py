"""Builds outputs_errors_counted/ at the repo root: for each (task, case, harness, model) the first N attempts in the
order made, N being the runs counted in outputs/, with the runs that ended in a provider error (kept outside the
repository, in the quarantine_* folders named by P) put back in place of their retries, so that each counts as a
failure, as announcement/handoff.md asks. Errored runs of the superseded short-handbook data are left out.
    python3 reports/tss10/make_errors_counted.py
then make_comparison.py outputs=outputs_errors_counted prefix=E<prefix> and make_numbers.py runs_folder=outputs_errors_counted suffix=_errors."""
import json, os, glob, collections
H = os.path.expanduser('~/student-benchmark-harness'); P = os.path.expanduser('~/Code/Rice/COMP580/efficient_nanoagent_plan')
ALT = H + '/outputs_errors_counted'
SHORT = {'shipping-company-flight-booking','pharma-distributor-flight-booking-v1','telecommunications-flight-booking-v1'}
def load(d):
    r = json.load(open(d + '/result.json')); return r['run'], r['result']
slots = collections.defaultdict(list); hashes = {}
for d in glob.glob(H + '/outputs/*/'):
    run, res = load(d); k = (run['task'], run['case'], run['harness'], run['model'])
    slots[k].append((run['started_at'], d, False)); hashes[run['task']] = run['task_code_hash']
added = collections.Counter(); skipped = collections.Counter()
for q in sorted(glob.glob(P + '/quarantine_*')):
    for d in glob.glob(q + '/*/'):
        if not os.path.exists(d + '/result.json'): skipped[(os.path.basename(q), 'no result.json')] += 1; continue
        run, res = load(d); k = (run['task'], run['case'], run['harness'], run['model'])
        why = None
        if not res.get('error'): why = 'no error'
        elif run['task_code_hash'] != hashes.get(run['task']) or run['benchmark_version'] != '0.6.2': why = 'old task/bench'
        elif run['task'] in SHORT and run['model'] in ('deepseek/deepseek-v4.1-flash-1017','openai/gpt-oss-120b') and run['started_at'] < '20261212': why = 'superseded short'
        elif k not in slots: why = 'no slot'
        if why: skipped[(os.path.basename(q), why)] += 1; continue
        slots[k].append((run['started_at'], d, True)); added[(os.path.basename(q), run['model'].split('/')[1][:12], run['harness'])] += 1
os.makedirs(ALT, exist_ok=True)
for f in os.listdir(ALT): os.unlink(os.path.join(ALT, f))
kept_err = collections.Counter(); n = 0
for k, runs in slots.items():
    N = sum(1 for r in runs if not r[2])
    for s, d, err in sorted(runs)[:N]:
        os.symlink(d.rstrip('/'), os.path.join(ALT, os.path.basename(d.rstrip('/')))); n += 1
        if err: kept_err[(k[3].split('/')[1][:12], k[2])] += 1
print('linked', n); print('skipped', dict(skipped)); print('errors now counted', sum(kept_err.values()))
for k, v in sorted(kept_err.items()): print(' ', k, v)
