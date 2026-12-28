import sys,collections
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from roms import *;from events import *
seen=set();good=0;why=collections.Counter();ex={}
for r in ROOMS:
    e=event_id(r)
    if e in seen:continue
    seen.add(e)
    try:b=check(snes_event(r));k='ok' if not b else f'{b[0][0]} {b[0][2] if b[0][0]=="jump" else ""}'
    except Bad as x:k='bad '+str(x)[:4];b=[str(x)]
    if k=='ok':good+=1
    else:why[k]+=1;ex.setdefault(k,[]).append((hex(r),b[:2]))
print('SNES scripts',len(seen),'fully read',good)
for k,v in why.most_common(14):print(v,k,ex[k][:2])
