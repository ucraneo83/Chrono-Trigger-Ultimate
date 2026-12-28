"""The way over several rooms: which exits, in which order. Maps and exits from the game data, walking rules from walk.py; no emulator.
way(room, x, y, goals) -> [exit numbers]; an exit that is shut on the map as it is loaded (a door, a bridge) costs more, but is allowed: the driver opens it (play.py, doors)."""
import sys,io,contextlib,heapq;from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'tests'),str(R/'src'/'dsport')]
from roms import *;import maps
from walk import Floor
with contextlib.redirect_stdout(io.StringIO()):from build_rooms import ds_exits
_f={};_r={}
def floor(r):
    if r not in _f:
        _,D,L,c=maps.decode(maps.dmap(int.from_bytes(ds_room(r)[8:10],'little')));_f[r]=Floor(c,D[0][0],[(e[0],e[1],e[2]&127,e[2]>>7) for e in ds_exits(r)])
    return _f[r]
def out(r,x,y):
    """exits that can be reached from a place"""
    if (r,x,y) not in _r:
        F=floor(r);_,o,_=F.search(F.start(x,y));_r[r,x,y]=set(o)
    return _r[r,x,y]
def way(r,x,y,goals,live=None,shut=30):
    goals={goals} if isinstance(goals,int) else set(goals);todo=[(0,0,r,x,y,())];best={};n=0
    while todo:
        c,_,r,x,y,w=heapq.heappop(todo)
        if r in goals and w:return list(w)
        if best.get((r,x,y),1e9)<=c or 0x1f0<=r<0x200:continue
        best[r,x,y]=c;can=live if live is not None and not w else out(r,x,y)
        for i,e in enumerate(ds_exits(r)):
            if not any(e):continue
            n+=1;heapq.heappush(todo,(c+(1 if i in can else shut),n,e[4],e[5],e[6],w+(i,)))
    return None
if __name__=='__main__':
    a=sys.argv[1:];print(way(int(a[0],16),int(a[1]),int(a[2]),{int(q,16) for q in a[3:]}))
