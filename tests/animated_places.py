"""Measures which tile places of layers 1 and 2 the engine animates, per original tile set, and writes src/dsport/animated.json for the build.
Runs original rooms (two per set where there are two) and compares video memory with the set's packs for four seconds."""
import sys,json,collections;from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'tests'),str(R/'src'/'dsport')]
from emu import *
from chips import *
import ctypes
F=ROOT/'src'/'dsport'/'animated.json';out=json.loads(F.read_text()) if F.exists() else {}
need=sorted({ds_room(r)[10] for r in range(532,669) if ds_room(r)[10]!=255});rooms=collections.defaultdict(list)
for r in range(1,0x1c0):
    s=SNES[0x360001+14*r]
    if s in need and chip_file(r)==s:rooms[s].append(r)
for r in range(1,0x1c0):
    s=SNES[0x360001+14*r]
    if s in need and r not in rooms[s]:rooms[s].append(r)
e=Emu(ROOT/'originals'/'Chrono Trigger (USA).sfc',ROOT/'work'/'seed08.srm');e.field();b=e.save()
vr=lambda:bytes((ctypes.c_ubyte*0x10000).from_address(e.D.retro_get_memory_data(3)))
for s in need:
    if f'{s:02X}' in out:continue
    P=[None if (p:=SNES[0x361c00+8*s+k])==255 else b''.join(map(planar,ds_pack(p)))[:4096 if k<5 else 3968] for k in range(6)];ch=set();ran=[]
    for r in rooms[s]:
        if len(ran)==2:break
        e.load(b);v=SNES[0x36000a+14*r:0x36000e+14*r];e.warp(r,(v[0]+v[2])//2,(v[1]+v[3])//2,150);V=vr()
        fit=[sum(P[k][i:i+32]==V[0x4000+4096*k+i:][:32] for i in range(0,len(P[k]),32))/(len(P[k])//32) for k in range(6) if P[k]]
        if e.room()!=r or min(fit)<.4 and not (s in(0x12,0x33) and sum(fit)/len(fit)>.6):                 # set 12: a pack that is animated for the most part
            if s in(0x12,0x33):print(f'{s:02X} room {r:X} now {e.room():X} fit',[round(q,2) for q in fit])
            continue
        ran.append(f'{r:X}')
        for _ in range(30):
            V=vr();ch|={128*k+i//32 for k in range(6) if P[k] for i in range(0,len(P[k]),32) if P[k][i:i+32]!=V[0x4000+4096*k+i:][:32]};e.run(8)
    print(f'set {s:02X}: rooms {ran}, animated places {len(ch)}',sorted(map(hex,ch))[:10],flush=True)
    if ran:out[f'{s:02X}']=sorted(ch);F.write_text(json.dumps(out,indent=0))
print('without a room',[f'{s:02X}' for s in need if f'{s:02X}' not in out])
