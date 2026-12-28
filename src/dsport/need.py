import sys;sys.path.insert(0,'D:/ClaudeCode/ChronoTriggerUltimate/src/dsport')
from convert import *
A=list(align());T=Tables([(a,b) for r,S,D,ops in A for t,i,j,k,l in ops if t=='equal' for a,b in zip(S[i:j],D[k:l])])
need=collections.defaultdict(collections.Counter);where=collections.defaultdict(set);tot=ok=0;clean=0;ev=sorted({int.from_bytes(ds_room(i)[12:14],'little') for i in range(512,669)})
for e in ev:
    d=ds_event(e)
    try:_,_,c,at=parse(d,ds_len)
    except Bad as x:print('not read:',e,x);continue
    miss=0
    for p,l in at.items():
        tot+=1
        try:T(c[p:p+l]);ok+=1
        except Need as n:k,_,v=str(n).rpartition(' ');need[k][v]+=1;where[k].add(e);miss+=1
        if c[p] in(0x48,0x49,0x4A,0x4B,0x4C,0x4D):where[f'area {c[p+1]:02X}'].add(e)
    clean+=not miss
print(f'DS-only scripts {len(ev)}; commands {tot}; convertible now {ok} ({100*ok/tot:.1f}%); scripts with nothing missing {clean}')
for k,v in sorted(need.items(),key=lambda x:-sum(x[1].values())):print(f'{k:16} {sum(v.values()):5} uses, {len(v):4} different, in {len(where[k])} scripts:',list(v.most_common(12)))
print('memory areas used',{k:len(v) for k,v in sorted(where.items()) if k.startswith('area ')})
