"""Entry points of the ready DS rooms, from the DS's scripts and exits. Writes work/entries.txt for t_all.py."""
import sys;from pathlib import Path;sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'/'dsport'))
from build_rooms import *
ready=[512,513,519,525,531,582,588,590,600,625,626,627,628,629,630,631,632,633,634,635,636,637,638,639,640,641,642,643,644,650,651,656,657,658,659,660,668]
ent=collections.defaultdict(collections.Counter)
for i in [*range(0,495),*range(512,669)]:
    k=int.from_bytes(ds_room(i)[12:14],'little')
    if f'PS_BIN/Atel/Atel_{k:04d}.dat' in FILES:
        ev=ds_event(k)
        if ev and ev[0] and len(ev)>32*ev[0]:
            _,_,c,at=parse(ev,ds_len)
            for p in at:
                if 0xDC<=c[p]<=0xE1:
                    d=int.from_bytes(c[p+1:p+3],'little')
                    if d>=512:ent[d][c[p+4],c[p+5]]+=1
    if i<495 or i>=512:
        for q in ds_exits(i):
            if q[4]>=512:ent[q[4]][q[5],q[6]]+=1
print(' '.join(f'{r}:{ent[r].most_common(1)[0][0][0]}:{ent[r].most_common(1)[0][0][1]}' for r in ready if ent[r]));print('no entry known',[r for r in ready if not ent[r]]);print({r:ent[r].most_common(6) for r in (628,629,600)})
