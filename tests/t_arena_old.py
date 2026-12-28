"""v0.36's own Arena (from the file screen), same buttons on two ROMs: t_arena_old.py old.sfc new.sfc"""
import sys,hashlib;from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from emu import *
res=[];e=None
for rom in sys.argv[1:3]:
    if e:e.reload(ROOT/rom,ROOT/'work'/'seed08.srm')
    else:e=Emu(ROOT/rom,ROOT/'work'/'seed08.srm')
    e.run(410);e.tap('START');e.run(170);b=e.save();q=[]
    for start in ('Y',):
        e.load(b);e.tap(start,wait=90);q.append(e.rgb()[2])
        for k in 'A RIGHT A DOWN A A A RIGHT A A A A DOWN A A A'.split():e.tap(k,wait=50);q.append(e.rgb()[2])
    res.append(q)
    for p in q[:16]:e.__dict__.setdefault('sheet',[]).append((256,224,p))
same=sum(a==b for a,b in zip(*res));print('PASS' if same==len(res[0]) else 'FAIL',same,'of',len(res[0]),'pictures identical; different',[i for i,(a,b) in enumerate(zip(*res)) if a!=b]);e.contact('arena_old',8);sys.exit(same!=len(res[0]))
