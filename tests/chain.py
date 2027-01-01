"""Story steps, side quests and endings side by side, each as soon as the step it begins from is done: chain.py [--jobs N] [--plan LOG] side endings story | step names
Every step is a process of its own (tests/story.py STEP STEP); a stuck one is tried twice more, begun a little later. What is done stands in <states>/chain.txt, so a stopped run goes on.
Made for Mesen, where one after the other takes a day: CORE=mesen MESENH_RAM=zeros python3 tests/chain.py --jobs 4 side endings (needs the states of the story chain: work/play_mesen)."""
import sys,os,re,time,subprocess;from pathlib import Path
R=Path(__file__).resolve().parents[1];KEEP=R/'work'/('play_mesen' if os.environ.get('CORE')=='mesen' else 'play')
ENDS=['1','1e','2','2e',*map(str,range(3,13))]
def graph():
    """{step: the step it begins from}, in the order of tests/chapters.py"""
    G={};last=None
    for q,n in re.findall(r'^@(?:step|quest\(([^)]*)\))\ndef (\w+)',(R/'tests'/'chapters.py').read_text(encoding='utf-8'),re.M):G[n]=q.strip('\'"') or last;last=n
    return G
def main(a):
    jobs=1;plan=None
    while a and a[0][:2]=='--':
        if a[0]=='--jobs':jobs=int(a[1])
        elif a[0]=='--plan':plan=a[1]
        a=a[2:]
    G=graph();N=list(G);k=N.index('revive')+1;want=[]
    for x in a:want+=N[k:] if x=='side' else N[:k] if x=='story' else ['end:'+e for e in ENDS] if x=='endings' else [x]
    after=lambda n:None if n[:4]=='end:' else G[n]
    if plan:                                                                        # how long, by the frames of an earlier run's log
        F={};p=0
        for m in re.finditer(r' ok +(\w+) .*? frame (\d+)',Path(plan).read_text(encoding='utf-8')):f=int(m[2]);F[m[1]]=f-p if f>p else f;p=f
        chain=lambda n:F.get(n,0)+(chain(after(n)) if after(n) in want else 0);c={n:chain(n) for n in want if n in F};w=max(c,key=c.get);print(f'{len(want)} steps, {sum(F.get(n,0) for n in want):,} frames; the longest chain ends in {w}: {c[w]:,} frames');return 0
    log=KEEP/'chain.txt';done=set(log.read_text().split()) if log.exists() else set();todo=[n for n in want if n not in done];run={};tries={};stuck=[];odd=[];t0=time.time()
    while todo or run:
        for n in list(todo):
            if len(run)>=jobs:break
            w=after(n)
            if w and w not in done and (w in todo or w in run):continue
            if w in stuck:todo.remove(n);stuck.append(n);print(time.strftime('%H:%M'),'NOT PLAYED',n,'begins from',w,flush=True);continue
            todo.remove(n);f=open(KEEP/f'chain_{n.replace(":","_")}{"_try%d"%(tries[n]+1) if tries.get(n) else ""}.log','w',encoding='utf-8');cmd=['tests/endings.py',n[4:]] if n[:4]=='end:' else ['tests/story.py',n,n]
            run[n]=(subprocess.Popen([sys.executable,'-u',*cmd],cwd=R,stdout=f,stderr=subprocess.STDOUT,env=dict(os.environ,LATER=str(37*tries.get(n,0)),MOST='90000')),f,time.time())
        time.sleep(2)
        for n,(p,f,t) in list(run.items()):
            if p.poll() is None:continue
            f.close();del run[n];o=Path(f.name).read_text(encoding='utf-8',errors='replace');bad=[l.strip() for l in o.splitlines() if re.match(r' *(PICTURE|BAG|GEAR|FAIL|LOST)',l)]
            ok=p.returncode in(0,3,4) and not (n[:4]=='end:' and p.returncode);line=next((l for l in reversed(o.splitlines()) if l.startswith(('ok ','STUCK','PASS','FAIL'))),o[-200:])
            print(time.strftime('%H:%M'),n,'exit',p.returncode,line[:200],f'| {time.time()-t:.0f} s',flush=True);[print('     ',l[:260],flush=True) for l in bad]
            if ok:
                done.add(n);odd+=[n]*bool(bad)
                with log.open('a') as g:g.write(n+'\n')
            else:
                tries[n]=tries.get(n,0)+1
                if tries[n]<3:todo.insert(0,n)
                else:stuck.append(n);print('STUCK three times',n,flush=True)
    print(f'{"PASS" if not stuck and not odd else "FAIL"} {len(want)-len(stuck)} of {len(want)} done, stuck {stuck}, with something to look at {odd}, {time.time()-t0:.0f} s');return bool(stuck or odd)
if __name__=='__main__':sys.exit(main(sys.argv[1:]) if len(sys.argv)>1 else (print(__doc__),2)[1])
