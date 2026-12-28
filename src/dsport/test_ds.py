import sys,collections
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from roms import *;from events import *
ids=sorted(int(k[-8:-4]) for k in FILES if k.startswith('PS_BIN/Atel/Atel_'))
shared={event_id(r) for r in ROOMS};only=[i for i in ids if i>=512]
def ctx(c,p,n=7):
    q=0;l=[]
    return l
good=collections.Counter();why=collections.Counter();ex={}
for i in ids:
    ev=ds_event(i);g='shared' if i in shared else 'ds-only' if i>=512 else 'other'
    if len(ev)<1+32*ev[0] or ev[0]==0:good[g+' empty']+=1;continue
    try:b=check(ev,ds_len,DS_JUMPS);k='ok' if not b else f'{b[0][0]} {b[0][2] if b[0][0]=="jump" else ""}'
    except Bad as x:k='bad '+str(x)[:4];b=[str(x)]
    good[g+(' ok' if k=='ok' else ' FAIL')]+=1
    if k!='ok':
        why[k]+=1;c=ev[1:];p=32*ev[0];w=[];t=int(b[0].split(' at ')[1],16) if isinstance(b[0],str) else int(b[0][3],16) if b[0][0]=='jump' else b[0][3]
        while p<len(c) and p<=t+4:
            try:l=ds_len(c,p)
            except Bad:break
            w.append(f'{p:X}:{c[p:p+min(l,14)].hex(" ")}');p+=l
        ex.setdefault(k,[]).append((i,b[0],w[-6:]))
print(dict(good))
for k,v in why.most_common(int(sys.argv[1]) if len(sys.argv)>1 else 12):print(v,k,ex[k][0])
