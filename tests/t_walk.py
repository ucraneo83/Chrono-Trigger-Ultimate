"""Can every exit and every chest of the new rooms be reached on foot? No emulator, about two minutes. t_walk.py [rom=file] [room ...]
Maps, exits and scripts are read from the ROM; the walking rules are the engine's (walk.py). From every place where one comes in, all places the hero can get to are searched.
An exit that is shut at first counts when a map copy of the room's own script (E4, E5: a door, a bridge) opens it; those are named."""
import sys,collections,time;from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'tests'),str(R/'src'/'dsport')]
from roms import *;import maps,events,chests;from build_rooms import ds_exits;from walk import Floor
rom=(R/next((a[4:] for a in sys.argv if a.startswith('rom=')),'build/rooms.sfc')).read_bytes();want=[int(a) for a in sys.argv[1:] if a.isdigit()]
at24=lambda a:(lambda q:q-0xc00000 if q>=0xc00000 else q)(int.from_bytes(rom[a:a+3],'little'));w16=lambda a:rom[a]|rom[a+1]<<8
j=at24(0x56e5);assert rom[0x56e4]==0x22 and rom[j:j+4]==b'\x08\xe0\x00\x0c' and rom[j+12]==0xbf;EV=at24(j+13)+0xc00      # DsEventPointer: as the engine finds the scripts; before them the maps, behind them the exits (dsrooms.asm)
N=157;MAP=EV-3*N;IDX=EV+3*N;EXITS=IDX+2*(N+1)
START={619:[(7,9)]}                                                                # the party falls in through the ceiling
KNOWN={580:'a room without a floor to walk on: its scene leads out by itself'}
arrive=collections.defaultdict(set)
for q in [*range(0,495),*range(532,669)]:                                          # from exits and from scripts
    for e in ds_exits(q):arrive[e[4]].add((e[5],e[6]))
    try:n,ptr,c,at=events.parse(bytes(ds_event(int.from_bytes(ds_room(q)[12:14],'little'))),events.ds_len)
    except Exception:continue
    for p in at:
        if 0xDC<=c[p]<=0xE1:arrive[int.from_bytes(c[p+1:p+3],'little')].add((c[p+4],c[p+5]))
def search(r,cells,W,X):
    F=Floor(cells,W,X);got=set();seen=set();v=rom[MAP-14*N+14*(r-512)+10:MAP-14*N+14*(r-512)+14];F.top=0 if v[0]&128 else v[1];F.gate=rom[0x5b71]==0x22      # the camera's limits: left, top, right, bottom
    for x,y in [*START.get(r,[]),*sorted(arrive[r])]:
        if (x%F.W,y%F.H) in seen:continue
        s,o,_=F.search(F.start(x,y));got|=set(o);seen|={((v[0][0]>>8)%F.W,(v[0][1]>>8)%F.H) for v in s.values()}
    return got,seen
bad=[];n=ne=nc=0;t=time.time()
for r in want or range(532,669):
    if not arrive.get(r):continue
    k=r-512;X=[]
    for a in range(EXITS+w16(IDX+2*k)-0xe000,EXITS+w16(IDX+2*k+2)-0xe000,7):
        e=rom[a:a+7]
        if e[3] or e[4]&0x21:X.append((e[0],e[1],e[2]&127,e[2]>>7))                # the others are empty entries
    try:_,D,L,c=maps.decode(unlz(at24(MAP+3*k),rom))
    except Exception as x:bad.append((r,'map not readable'));continue
    W=D[0][0];C=[(x[0],x[1]) for _,x in chests.ds_chests(r)];got,seen=search(r,c,W,X);door=[]
    near=lambda q:any((q[0]+i,q[1]+j) in seen for i,j in ((0,1),(0,-1),(1,0),(-1,0),(0,0)))
    if len(got)<len(X) or not all(map(near,C)):
        try:_,_,z,at=events.parse(unlz(at24(EV+3*k),rom))
        except Exception:at={}
        c=list(c);H=len(c)//W
        for p in sorted(at):
            if z[p] in(0xe4,0xe5):
                x1,y1,x2,y2,x,y=z[p+1:p+7]
                for v in range(y2-y1+1):
                    for u in range(x2-x1+1):c[(y+v)%H*W+(x+u)%W]=c[(y1+v)%H*W+(x1+u)%W]
                g,s=search(r,c,W,X);door+=[X[i][:2] for i in sorted(g-got)];got|=g;seen|=s
    n+=1;ne+=len(X);nc+=len(C);shut=[X[i] for i in range(len(X)) if i not in got];lost=[q for q in C if not near(q)]
    if door:print('  room',r,'opened by its own script:',door,flush=True)
    if (shut or lost) and r in KNOWN:print('known',r,KNOWN[r],shut)
    elif shut or lost:bad.append((r,'exits',shut,'chests',lost));print('FAIL',*bad[-1],flush=True)
print('FAIL' if bad else 'PASS','rooms',n,'exits',ne,'chests',nc,'bad',len(bad),f'{time.time()-t:.0f} s');sys.exit(bool(bad))
