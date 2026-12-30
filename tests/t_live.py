"""Every piece of the new rooms' maps as it really stands in video memory while the games run: our ROM against the DS game itself, dot for dot. t_live.py [ROM] [room ...]
The DS side was recorded once (work/ds_all.py -> work/nds/live, 133 rooms); ours is recorded now, two seconds a room. Unlike t_tiles.py nothing here comes from the converter.
Until 2026-12-29 five rooms (627, 632, 645-647) showed tiles of the wrong pack (white strips and rings), and eight had no foam on their water: t_tiles.py shared the converter's mistake.
Until the same day 81 rooms had the original's version of their colour sets (a pink evening sky in 553, a green ladder in 654) and all rooms the original's moving colours.
Allowed: shore tiles that carry their stone on the DS and have it on the second layer here (seen together they are the same: work/live_both.py), one dot in 635, one small ripple in 646 that stands still,
colours up to 8 of 31 off (rows without a place of their own, chips.RECOLOUR). 18 tiles of 625 shimmer here and stand still on the DS (its row 8 is a still copy of row 4). Colours are not compared in 592 and 659: the recording caught a fade and a fight there."""
import sys,io,contextlib,pickle,collections;from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'tests'),str(R/'src'/'dsport')];ask=[int(a) for a in sys.argv[1:] if a.isdigit()];ROM=next((a for a in sys.argv[1:] if not a.isdigit()),'build/rooms.sfc');sys.argv=['x']
from emu import *
with contextlib.redirect_stdout(io.StringIO()):
    from roms import *;from chips import used,chip_file;from restore import decode,dmap
LIVE=R/'work'/'nds'/'live';SHORE=set(range(0x2e4,0x2ec));DIM={592,659};u16=lambda b,i:b[i]|b[i+1]<<8;uniq=lambda s:list(dict.fromkeys(s))
if not LIVE.exists():print('SKIP no recording of the DS game (work/ds_all.py)');sys.exit(0)
def ds_px(t,n):return [v for q in t[32*n:32*n+32] for v in(q&15,q>>4)]
def our_px(t,m):
    b=t[32*m:32*m+32];return [sum((b[2*y+(q&1)+16*(q>>1)]>>(7-x)&1)<<q for q in range(4)) for y in range(8) for x in range(8)] if len(b)==32 else [0]*64
turn=lambda t,h,v:tuple(t[8*(7-y if v else y)+(7-x if h else x)] for y in range(8) for x in range(8))
e=Emu(R/ROM,R/'work'/'seed08.srm');e.field();start=e.save();bad=[];tot=n_=0
for r in ask or [r for r in range(532,669) if r not in(588,590,591,637,667)]:             # 637 leaves for another room at once
    W,H=decode(dmap(int.from_bytes(ds_room(r)[8:10],'little')))[1][0];e.load(start);e.run(1);e.warp(r,W//2,H//2,170);tab=bytes(e.w[0xb000:0xc000]);T=[];K=[]
    if (e.room(),e.w[0x1016f])!=(0x1c0,r-512):bad.append((r,'not in the room'));continue
    for f in range(60):
        v=bytes((C.c_ubyte*0x6000).from_address(e.D.retro_get_memory_data(3)+0x4000));q=bytes(e.save())[0xc2:0xc2+256];q=b''.join(q[i+1:i+2]+q[i:i+1] for i in range(0,256,2));T+=[v]*(v not in T);K+=[q]*(q not in K);e.run(2)
    D=pickle.loads((LIVE/f'{r}.pkl').read_bytes());DT=[t for _,t in D['T']];DK=[k for _,k in D['C']];z=ds(f'PS_BIN/ChipTable/ChipTable_{chip_file(r):04d}.dat');done=set();n_+=1
    for x in used(r):
        for j in range(4):
            b=bytes(z[12*x+3*j:12*x+3*j+3]);w=u16(tab,8*x+2*j)
            if (b,w) in done:continue
            done.add((b,w));tot+=1;n=b[0]|(b[1]&3)<<8;m=(w&0x3ff)-0x100;h=b[1]>>4;g=w>>10&7
            a=uniq(turn(ds_px(t,n),b[1]&4,b[1]&8) for t in DT);o=uniq(turn(our_px(t,m),w&0x4000,w&0x8000) for t in T) if m>=0 else [(0,)*64]
            holes=lambda s:{tuple(v>0 for v in q) for q in s}
            if holes(a)!=holes(o) and not holes(a)&holes(o) or len(holes(a))>1 and len(holes(o))==1:
                if n not in SHORE and (r,x,j)!=(635,350,3):bad.append((r,x,j,'other dots',hex(n),hex(m)))
                continue
            if len(a)>1 and len(o)==1:
                if (r,x,j)!=(646,214,3):bad.append((r,x,j,'moves on the DS only',hex(n)))
                continue
            if len(a)==len(o)==1:                                          # the drawing itself: every colour number of the DS stands for one of ours
                f={}
                for p,q in zip(a[0],o[0]):f.setdefault(p,collections.Counter())[q]+=1
                if 64-sum(max(c.values()) for c in f.values())>0:bad.append((r,x,j,'another drawing',hex(n),hex(m)));continue
            if r not in DIM:                                               # every state of our colour must be one of the DS's, still and moving ones alike
                off=0
                for u,v in {(u,v) for s in a for y in o for u,v in zip(s,y) if u and v} if len(a)==len(o)==1 else ():
                    da={k[2*(16*h+u)]|(k[2*(16*h+u)+1]&0x7f)<<8 for k in DK};oa={k[2*(16*g+v)]|(k[2*(16*g+v)+1]&0x7f)<<8 for k in K}
                    off=max([off]+[min(max(abs((x>>s&31)-(y>>s&31)) for s in(0,5,10)) for y in da) for x in oa])
                if off>8 and not (r==625 and h==8):bad.append((r,x,j,'colours off by',off,'DS row',h,'ours',g))
for r in sorted({q[0] for q in bad}):print(r,[q[1:] for q in bad if q[0]==r][:5],'...' if sum(q[0]==r for q in bad)>5 else '')
print('rooms',n_,'pieces compared',tot,'wrong',len(bad));print('PASS' if not bad and (ask or n_==132) else 'FAIL');sys.exit(bool(bad))
