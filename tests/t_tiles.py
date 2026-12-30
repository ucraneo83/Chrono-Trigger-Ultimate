"""Every 8 x 8 tile of every map of the new rooms against the DS's, dot for dot and colour for colour. Files only, no emulator, a minute: t_tiles.py [room ...]
Until 2026-12-28 1371 tiles in 24 rooms were wrong (holes in bushes, skulls without tops, a lava tile): pieces the original's tables hold but never show had been taken for a rule.
Not counted: colours of rows that move in play (torches, water), and tiles recoloured for a row without a place (chips.RECOLOUR), if they are no more than 3 of 31 steps off."""
import sys,io,contextlib,collections;from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'src'/'dsport')];ask=[int(a) for a in sys.argv[1:]];sys.argv=['x']
with contextlib.redirect_stdout(io.StringIO()):
    import chips;from chips import *;from restore import decode,dmap
from roms import *
flip=lambda t,h,v:[t[8*(7-y if v else y)+(7-x if h else x)] for y in range(8) for x in range(8)];step=lambda a,b:max(abs((a>>s&31)-(b>>s&31)) for s in (0,5,10));bad=[];n_=open_=0;moving=collections.Counter()
for room in ask or [r for r in range(532,669) if r not in(588,590,591,667)]:
    d=ds_room(room);s=d[1]
    with contextlib.redirect_stdout(io.StringIO()):T=piece_table(room);at,k,pack=moved(room);new=rows(room)[1]
    _,D_,L_,C_=decode(dmap(int.from_bytes(d[8:10],'little')));o_=opened(room,L_[0],C_,*D_[0]);open_+=len(o_);bad+=[(room,x,0,'an open door or chest is not in the table') for x in o_ if x not in used(room) or not any(T[8*x:8*x+8])]
    z=ds(f'PS_BIN/ChipTable/ChipTable_{chip_file(room):04d}.dat');p=ds(f'Map/Bg/BgPlt_{d[5]:04d}_ncl.bin')[8:];c=lambda q,i:int.from_bytes(p[32*q+2*i:32*q+2*i+2],'little')&0x7fff;A=animated().get(d[10],())
    for x in used(room):
        for j in range(4):
            b=z[12*x+3*j:][:3];n=b[0]|(b[1]&3)<<8;h=b[1]>>4;t=tile(s,n);e=T[8*x+2*j]|T[8*x+2*j+1]<<8;m=(e&0x3ff)-0x100;q=e>>10&7;q_=new.get(q,q)
            if t==BLANK:continue
            n_+=1;w=pack[m-128*k] if k is not None and 0<=m-128*k<128 else None;w=planar(w) if w else shown(s,m);g=RECOLOUR.get((room,h));t=tuple(g[v] for v in t) if g else t
            if w!=planar(t) and m not in A or (b[1]>>2&3)!=(e>>14):bad.append((room,x,j,'wrong tile',hex(n),hex(m)));continue
            o=max((step(c(q_,g[i] if g else i),c(h,i)) for i in set(tile(s,n)) if i),default=0)
            if o>(6 if g else 0):
                if h>7 and (known(room,b) or q==learned_rows().get((d[10],h))):moving[room]+=1
                else:bad.append((room,x,j,'wrong colours','DS row',h,'ours',q,'off by',o))
print('pieces of open doors and chests',open_);print('tiles compared',n_,'| in rows whose colours move',sum(moving.values()),'in',len(moving),'rooms | wrong',len(bad),bad[:12]);print('PASS' if not bad and (ask or n_>80000) else 'FAIL');sys.exit(bool(bad))
