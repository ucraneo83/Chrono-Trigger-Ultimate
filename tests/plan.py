"""The rooms between the story points of docs/ROUTE.md: shortest chains over exits (e number,x,y), scripts (s object,function) and places on the world maps (w x,y). No emulator, seconds."""
import sys,collections;from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'tests'),str(R/'src'/'dsport'),str(R/'work')]
from build_rooms import *;import events,worlds
G=collections.defaultdict(dict)
def add(a,b,how):
    if b not in G[a] or how[0]=='e' and G[a][b][0]!='e':G[a][b]=how
for r in [*range(0,495),*range(532,669)]:
    for i,e in enumerate(ds_exits(r)):
        if any(e):add(r,e[4],('e',i,e[0],e[1]))
    try:n,ptr,c,at=events.parse(bytes(ds_event(event_id(r) if r<512 else int.from_bytes(ds_room(r)[12:14],'little'))),events.ds_len)
    except Exception:continue
    first=sorted((q,i//16,i%16) for i,q in enumerate(ptr))
    for p in at:
        if 0xDC<=c[p]<=0xE1:q=max(f for f in first if f[0]<=p);add(r,int.from_bytes(c[p+1:p+3],'little'),('s',q[1],q[2]))
for n in range(7):
    for x in worlds.tables(worlds.dsfile('EventTable',n),8)[0]:
        b=x[3]|x[4]<<8
        if b<0x1f0 or 512<=b<669:add(0x1f0+n,b,('w',x[0],x[1]))
pts=[]
for l in open(R/'docs/ROUTE.md',encoding='utf-8'):
    q=[t.strip() for t in l.split('|')]
    if len(q)>3 and len(q[1])==2 and '/' in q[2]:pts.append((int(q[1],16),[int(t.split('/')[0],16) for t in q[2].split()],q[2]))
def path(A,B):
    seen={a:None for a in A};todo=collections.deque(A)
    while todo:
        a=todo.popleft()
        if a in B:
            w=[a]
            while seen[a] is not None:a=seen[a];w.append(a)
            return w[::-1]
        for b in G[a]:
            if b not in seen:seen[b]=a;todo.append(b)
at=[2];out=[]
for v,rooms,t in pts:
    w=path(at,set(rooms));how=[] if not w else [f"{a:X}-{''.join(map(str,G[a][b][:1]))}{','.join(map(str,G[a][b][1:]))}->{b:X}" for a,b in zip(w,w[1:])]
    print(f'{v:02X} {t:22.22}',' '.join(how) if how else ('same room' if w else 'NO CHAIN from '+' '.join(f'{a:X}' for a in at)));at=[w[-1]] if w else rooms[:1]
