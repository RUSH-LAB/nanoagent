"""Rebuild the team report from two sets of benchmark 0.6.2 outputs."""
from pathlib import Path
from collections import defaultdict
import statistics as st
import json, re, sys, zipfile
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
D=Path(__file__).resolve().parent
paths=[Path(x) for x in sys.argv[1:]] or [D.parents[1]/"outputs"]
cfg={k:v.split(', ') for k,v in re.findall(r'^(\w+): \[(.*)\]',(D/'report.yaml').read_text(),re.M)}
tasks,models,H,hashes,versions=[cfg[k] for k in ('tasks','models','harnesses','hashes','versions')]
titles=['Debt maturities','Lease liabilities','Revenue consolidation','Tax reconciliation','Diluted EPS','Filing retrieval','Ratio evidence','Cash-flow audit','Restatement growth','Covenant screening']
M=['DeepSeek','Gemini']
labels=['Claude','Codex','Hermes','Pi','DSH','Plain','Bloom','Skill-first','Schema V1','Schema V2','Single-pass','Fused','Budget']
groups=defaultdict(list)
def reason(s):
    if '<Borrower>' in s:return 'Borrower template left unfilled'
    if len(s)>180 and ', received' in s:return s.split(', received')[0]+', received prose inside the block'
    if 'Kestrel Fabrication: pass' in s:return 'Kestrel labeled pass instead of fail'
    for k,v in [('never reported','Recorder: unreported tool call'),('no clock','Recorder: missing proxy timestamp'),('502','Upstream HTTP 502'),('timed out','Response timeout'),('MALFORMED','Malformed function call'),('empty response','Empty provider response'),('stream disconnected','Stream disconnected'),('finish_reason','Provider error'),('reason null','DSH exited without a reason'),('no <answer>','Missing answer block')]:
        if k in s:return v
    s=s.replace("received ''","no parsed value")
    return re.sub(r'([%$#&_{}])',r'\\\1',s.replace('\\',' ').replace('~',' ').replace('^',' ').replace('<answer>','answer').replace('</answer>','end tag').replace('—','---').replace('−','-'))
def folders(source):
    """Also accept original zipped handoffs without extracting or executing them."""
    if source.is_file():
        root=zipfile.Path(source)/'outputs'
    else:
        root=source/'outputs' if (source/'outputs').is_dir() else source
    return [p for p in root.iterdir() if p.name.startswith('task-')]
for p in sorted({x.name:x for root in paths for x in folders(root)}.values(),key=lambda x:x.name):
    f=p.name.split('--')
    if len(f)!=8 or f[0][5:] not in tasks:continue
    i=tasks.index(f[0][5:])
    if f[1]!='task-code-hash-'+hashes[i] or f[2]!='benchmark-version-0.6.2':continue
    h=f[4][8:]; model=f[6][6:].replace('_','/',1)
    if h not in H or model not in models:continue
    j=models.index(model); k=H.index(h)
    if f[5]!='harness-version-'+('0.2.2-rc.1+' if k>=5 else '')+versions[k]:continue
    key=(i,j,k,int(f[3][5:]))
    if (p/'result.json').exists():
        d=json.loads((p/'result.json').read_text());e=d['efficiency'];s=d['result'];c=s['check'] or {}
        ok=int(not s['error'] and c.get('correct',False))
        texts=''
        tr=[]
        if k>=4:
            tr=json.loads((p/'transcript.json').read_text())['entries']
            texts=' '.join(str(a['content']) for a in tr if a['type']=='tool_result')
        calls=[a['content'].get('name','') for a in tr if a['type']=='assistant_tool_call']
        groups[key].append(dict(ok=ok,inspect=int('mcp__schema__inspect' in calls),detail=int('mcp__schema__layout' in calls),skillfirst=int(calls[:1]==['skill']),why='' if ok else reason(s['error'] or c['reason']),error=int(bool(s['error'])),sec=e['seconds']['total'],tools=e['tool_calls'],block=int(bool(re.search(r'\[rows \d+-\d+ unchanged',texts))),skill=int('<skill_content' in texts),missing=int(not ok and not s['error'] and not re.search(r'<answer>\s*\S[\s\S]*?</answer>',s.get('final_message') or '')),usd=e['cost_usd'],tok=e['tokens']['input']+e['tokens']['output'],**e['tokens']))
    elif (p/'setup_error.txt').exists():
        groups[key].append(dict(ok=0,why=reason((p/'setup_error.txt').read_text().splitlines()[-1]),error=1))
def avg(g,key):return st.mean(r[key] for r in g if key in r)
def total(g,key='ok'):return sum(r.get(key,0) for r in g)
def sample(indices,j,k,n=3,saved=False):
    rows=[]
    for i in indices:
        for c in range(1,11):
            seq=[r for r in groups[i,j,k,c] if not saved or 'sec' in r]
            if len(seq)<n:raise ValueError((tasks[i],j,H[k],c,len(seq),n))
            rows.extend(seq[:n])
    return rows
mac=[]
def num(key,v):mac.append(chr(92)+'newcommand{'+chr(92)+key+'}{'+str(v)+'}')
def row(*v):return ' & '.join(map(str,v))+r'\\'
def save(name,lines):(D/name).write_text('\n'.join(lines)+'\n')
A,B=range(5),range(5,10)
first=[]; t=[]
for i,title in enumerate(titles):
    t += [r'\clearpage\pdfbookmark[1]{'+title+'}{case'+str(i+1)+r'}\heading{0.'+str(i+1)+' \\quad '+title+'}',r'{\small\texttt{'+tasks[i]+r'}\hfill '+('ce52' if i<5 else 'hw105')+r'\par}',r'\begin{center}\small\begin{tabular*}{\linewidth}{@{\extracolsep{\fill}}llrrrrrrr@{}}\toprule Model & Harness & Right & Err. & Meas. & Cached & Input & Output & Sec.\\\midrule']
    fail=defaultdict(list)
    totals=[]
    for j in [0,1]:
        for k in range(5):
            g=sample([i],j,k,1);first.extend(g)
            t.append(row(M[j],labels[k],f'{total(g)}/10',total(g,'error'),sum('sec' in r for r in g),*[f'{avg(g,x):,.0f}' for x in ['cached_input','input','output']],f"{avg(g,'sec'):.2f}"))
            for a,r in enumerate(g,1):
                if not r['ok']:fail[j,r['why']].append((k,a))
        totals.append(sum(total(sample([i],j,k,1)) for k in range(5)))
        if not j:t.append(r'\midrule')
    t += [r'\bottomrule\end{tabular*}\end{center}',r'{\small Err. counts execution and recording errors. Meas. counts runs with metrics. Input includes cached tokens.}\par',r'\subhead{Unsuccessful first attempts by case}\begingroup\small\raggedright\setlength{\parskip}{3pt}']
    for j in [0,1]:
        if not any(a==j for a,w in fail):continue
        t.append(r'\textbf{'+M[j]+r'}\par')
        for (a,w),pairs in fail.items():
            if a!=j:continue
            sets=defaultdict(list)
            for c in range(1,11):
                hs=tuple(labels[k] for k,b in pairs if b==c)
                if hs:sets[hs].append(f'{c:03}')
            desc=' / '.join(('all five' if len(hs)==5 else ', '.join(hs))+' '+', '.join(cs) for hs,cs in sets.items())
            t.append(w+r' \enspace\textcolor{teal}{---} '+desc+r'\par')
    t.append(r'\endgroup')
    t.append(r'\medskip\par{\small\color{navy}\textbf{Across harnesses}\quad DeepSeek '+str(totals[0])+r'/50 \quad Gemini '+str(totals[1])+r'/50\hfill\hyperlink{'+('reader' if i<5 else 'discovery')+r'}{Task results}\quad\hyperlink{overview}{Overview}\par}')
t=[line.replace(r'\heading{0.',r'\heading{A.') for line in t]
t[0]=t[0].replace(r'\clearpage',r'\clearpage\hypertarget{tasktables}{}\pdfbookmark[0]{Appendix A. Detailed Task 0 results}{taskzeroappendix}\kicker{APPENDIX A \hfill TASK 0 RESULTS}')
save('task0.tex',t)
num('Measured',sum('sec'in r for r in first));num('Spend',f"{total(first,'usd'):.2f}")
for a,idx in zip('AB',[A,B]):
    num('Pilot'+a,', '.join(f"{avg(sample([i],0,1,1),'tools'):.1f}" for i in idx))
    for j in [0,1]:
        g=[sample(idx,j,k,1) for k in range(5)]
        num('Base'+a+M[j],row('Reader' if a=='A' else 'Discovery',M[j],*[total(x) for x in g],sum(map(total,g))))
        print(a,M[j],list(map(total,g)))
rng=np.random.default_rng(580)
draws=(rng.integers(0,10,(20000,5,10))+10*np.arange(5)[None,:,None]).reshape(-1,50)
def pct(a,b):return f'{100*(a/b-1):+.1f}'+r'\%'
fig,axs=plt.subplots(2,2,figsize=(8,4.5),sharex=True)
for a,idx in zip('AB',[A,B]):
    for j in [1,0]:
        code=a+M[j]
        ks=([4,5,6,7] if j else [4,7]) if a=='A' else ([4,9,8] if j else [4,10])
        lines=[]
        for k in ks:
            g=sample(idx,j,k)
            trials=[total(g[x::3]) for x in range(3)]
            lines.append(row(M[j],labels[k],total(g),f'{total(g)/1.5:.1f}',total(g,'error'),' / '.join(map(str,trials)),f"{avg(g,'tok'):,.0f}",f"{avg(g,'sec'):.2f}"))
            print(code,labels[k],total(g),trials,total(g,'error'),avg(g,'tok'),avg(g,'sec'),total(g,'missing'),total(g,'skill'))
            if k==4:b=g
        if code=='BGemini':lines=[lines[0],lines[2],lines[1]]
        num('Scores'+code,'\n'.join(lines))
        delta=np.array([x['ok']-y['ok'] for x,y in zip(g,b)]).reshape(50,3).mean(1)
        ci=np.quantile(delta[draws].mean(1)*100,[.025,.975])
        num('CI'+code,f'[{ci[0]:+.1f}, {ci[1]:+.1f}]')
        num('Token'+code,pct(avg(g,'tok'),avg(b,'tok')))
        num('Time'+code,pct(avg(g,'sec'),avg(b,'sec')))
        ax=axs['AB'.index(a),1-j]
        ax.set_title(('Reader' if a=='A' else 'Discovery')+'  /  '+M[j],loc='left',fontsize=10,fontweight='bold',color='#18384d')
        for y,i in enumerate(reversed(idx)):
            base,mod=[total(sample([i],j,k))/0.30 for k in [4,ks[-1]]]
            ax.plot([base,mod],[y,y],color='#99b4bd',lw=2)
            ax.scatter(base,y,s=54,facecolor='white',edgecolor='#23486a',zorder=3,lw=1.5)
            ax.scatter(mod,y,s=18,color='#00816f',zorder=4)
        ax.set_yticks(range(5),[titles[i] for i in reversed(idx)],fontsize=8)
        ax.set_xticks([0,25,50,75,100],['0','25','50','75','100%'])
        ax.tick_params(length=0,labelsize=8);ax.grid(axis='x',color='#dbe5ea',lw=.6);ax.set_axisbelow(True)
        ax.set(xlim=(-4,104),ylim=(-.45,4.45));ax.spines[:].set_visible(False)
        for i in idx:
            b,g=[sample([i],j,k) for k in [4,ks[-1]]]
            num('Pair'+chr(65+i)+M[j],f"{total(b)} to {total(g)} & {pct(avg(g,'tok'),avg(b,'tok'))} & {avg(g,'sec')-avg(b,'sec'):+.2f}")
fig.tight_layout();fig.savefig(D/'main_plot.pdf',bbox_inches='tight')
for k in [4,12,10,11,8,9]:
    parts=[labels[k]]
    for j in [1,0]:
        g=sample(B,j,k,1)
        parts.extend([total(g),total(g,'error'),f"{avg(g,'tok'):,.0f}",f"{avg(g,'sec'):.2f}"])
    num('Screen'+chr(65+k),row(*parts))
for i in range(10):
    num('Task'+chr(65+i),row(titles[i],*[r'\Pair'+chr(65+i)+M[j]+'{}' for j in [1,0]]))
for key,idx,j,k in [('Original',A,0,4),('New',A,0,7),('Gem',A,1,4),('Sk',A,1,7),('Bl',A,1,6),('Pl',A,1,5),('Ref',B,1,4),('Schema',B,1,8)]:
    g=sample(idx,j,k,3,True)
    for label,v in [('Count',total(g)),('NoTag',total(g,'missing')),('Skill',total(g,'skill')),('Blocked',total(g,'block')),('Per',f"{total(g,'tok')/total(g):,.0f}"),('Valid',len(g)-total(g,'error')),('Trial',' / '.join(str(total(g[x::3])) for x in range(3)))]:
        num(key+label,v)
for a,idx in zip("AB",[A,B]):
    for j,k in [(1,7 if a=="A" else 8),(0,7 if a=="A" else 10)]:
        y,x=[sample(idx,j,h) for h in [4,k]]
        num('Gain'+a+M[j],f"{(total(x)-total(y))/1.5:+.1f}")
        num('Wins'+a+M[j],str(total(x)-total(y)))
        num('Start'+a+M[j],f"{total(y)/1.5:.1f}"+r"\%")
        num('End'+a+M[j],f"{total(x)/1.5:.1f}"+r"\%")
        print(a,j,[(avg(x[t::3],'tok')<avg(y[t::3],'tok'),avg(x[t::3],'sec')<avg(y[t::3],'sec')) for t in range(3)])
num('DeepMiss',sum(1-x['ok'] for x in sample(A,0,7)))
num('TraceErrors',sum('sec' not in r for r in first))
num('DSHTrace',sum('sec' not in r for r in sample(A,0,4)))
num('DSHMeasured',sum('sec' in r for r in sample(A,0,4)))
num('OriginalPct',f"{total(sample(A,0,4,3,True))/1.5:.1f}"+r"\%")
num('SavedTokens',pct(avg(sample(A,0,7),'tok'),avg(sample(A,0,4,3,True),'tok')))
num('SavedTime',pct(avg(sample(A,0,7),'sec'),avg(sample(A,0,4,3,True),'sec')))
num('BloomTokens',pct(avg(sample(A,1,6),'tok'),avg(sample(A,1,5),'tok')))

# Task 0 and the case-level figure use the same pinned set of attempts.
for key,idx in [('Reader',A),('Discovery',B),('All',range(10))]:
    block=[[r for k in range(5) for r in sample(idx,j,k,1)] for j in (0,1)]
    num(key+'Summary',f'{total(block[0])}/{len(block[0])} & {total(block[1])}/{len(block[1])} & '+str(sum('sec' in x for x in sum(block,[])))+f'/{2*len(block[0]):,}')
    for j in (0,1):
        num(key+M[j]+'Pass',total(sample(idx,j,4,1)))
for key,idx,j,k in [('ReaderBase',A,1,4),('ReaderNew',A,1,7),('DeepBase',A,0,4),('DeepNew',A,0,7),('Vone',B,1,8),('Vtwo',B,1,9)]:
    g=sample(idx,j,k)
    num(key+'Cost',f"{total(g,'usd'):.4f}")
    num(key+'SkillFirst',total(g,'skillfirst'))
    num(key+'Per',f"{total(g,'tok')/total(g):,.0f}")
    num(key+'Empty',sum(r['why']=='Empty provider response' for r in g))
    for what in ['input','output','tok','sec','tools']:
        num(key+what.title(),format(avg(g,what),',.0f' if what not in ('tools','sec') else '.2f'))
# Compare the two schema variants at the same case and repeat position.
for i in [*B,None]:
    base,v,w=[sample([i] if i is not None else B,1,k) for k in (4,8,9)]
    name=titles[i] if i is not None else r'\textbf{Overall}'
    num('Layout'+(chr(65+i) if i is not None else 'All'),row(name,total(base),total(v),total(w),total(v,'error'),total(w,'error'),f"{avg(v,'tok'):,.0f}",f"{avg(w,'tok'):,.0f}"))
pairs=[(x,y) for x,y in zip(v,w) if not x['error'] and not y['error']]
num('PairCount',len(pairs))
for name,g in zip(('One','Two'),zip(*pairs)):
    num('Pair'+name+'Tokens',f"{avg(g,'tok'):,.0f}")
    num('Pair'+name+'Right',total(g))
def saving(x,y):return f"{100*(1-y/x):.1f}"+r'\%'
num('SaveBoth',saving(*[avg(g,'tok') for g in zip(*pairs)]))
num('SaveSchema',saving(avg(v,'tok'),avg(w,'tok')))
num('SavePerReply',saving(total(base,'tok')/total(base),total(v,'tok')/total(v)))
num('GapTokens',f"{avg(v,'tok')-avg(w,'tok'):,.0f}")
num('GapPass',total(v)-total(w))
num('GapErrors',total(w,'error')-total(v,'error'))
num('GainTwo',total(w)-total(base))
num('LayoutDelta',f"{(total(w)-total(v))/1.5:.1f}")
num('LayoutTime',f"{avg(v,'sec')-avg(w,'sec'):.2f}")
num('LayoutOverhead',pct(avg(w,'tok'),avg(base,'tok')))
num('LayoutOneGain',sum(total(sample([i],1,8))-total(sample([i],1,4)) for i in [5,6]))
num('BaseTrial',row('DSH',*[total(base[x::3]) for x in range(3)]))
for key,g in [('One',v),('Two',w)]:
    num(key+'Trial',row('Schema V'+('1' if key=='One' else '2'),*[total(g[x::3]) for x in range(3)]))
for key,used in [('Preview',1),('Skip',0)]:
    part=[x for x in v[::3] if x['inspect']==used]
    num(key+'Num',len(part));num(key+'Pass',total(part))
for j in [0,1]:
    num('Layout'+M[j],total(sample(B,j,9,1),'detail'))
num('DeepBaseSaved',f"{total(sample(A,0,4,3,True),'usd'):.4f}")
num('DeepBaseFirstSaved',total(sample(A,0,4,3,True),'skillfirst'))
num('DeepOrder',row('DSH, first attempts',*[total(sample(A,0,4)[r::3]) for r in range(3)]))
num('FusionCost',pct(avg(sample(B,1,11,1),'tok'),avg(sample(B,1,4,1),'tok')))
num('FirstSaving',saving(avg(sample(B,0,4,1),'tok'),avg(sample(B,0,10,1),'tok')))
num('LossCount',total(sample(B,0,4))-total(sample(B,0,10)))
num('SchemaVtwoValid',len(w)-total(w,'error'))
num('VtwoCorrect',total(w))
for i in range(5):
    num('NoMetrics'+chr(65+i),sum('sec' not in x for x in sample([i],0,4)))
for a,idx in zip('AB',[A,B]):
    for j,k in [(1,7 if a=='A' else 8),(0,7 if a=='A' else 10)]:
        b,v=[sample(idx,j,h) for h in (4,k)]
        name=a+M[j]
        num('Relative'+name, f"{abs(avg(v,'tok')/avg(b,'tok')-1)*100:.1f}"+r'\%')
        num('Points'+name,f"{abs(total(v)-total(b))/1.5:g}" if a=='A' and j==1 else f"{abs(total(v)-total(b))/1.5:.1f}")
num('PilotGain',total(sample(B,1,11,1))-total(sample(B,1,4,1)))
num('LayoutRatio',total(sample([6],1,9))-total(sample([6],1,4)))
num('LayoutFacts',total(sample([5],1,9)))
num('CovGain',total(sample([9],1,8))-total(sample([9],1,4)))
num('CovSecond',total(sample([9],1,9))-total(sample([9],1,4)))
save('numbers.tex',mac)

