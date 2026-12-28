"""Visit converted rooms: load, look, walk a little. t_visit.py rom room:x:y ..."""
import sys;from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from emu import *
e=Emu(sys.argv[1],ROOT/'work'/'seed08.srm');e.field();base=e.save()
for a in sys.argv[2:]:
    r,x,y=(int(v) for v in a.split(':'));e.load(base);e.warp(r,x,y,170);w=e.w
    ok=(e.room()==(0x1c0 if r>=512 else r)) and (r<512 or w[0x1016f]==r-512)
    p0=e.save();e.shot(f'v{r}');alive=[]
    for k in ('UP','RIGHT','DOWN','LEFT'):e.run(24,k);alive.append((w[0x100],))
    f=b''.join(e.rgb()[2]);e.run(8);print(r,'loaded' if ok else f'IN {e.room():X}','screen on' if any(f) else 'BLACK','song',hex(w[0x29ae]),'brightness',w[0x119] if False else '',flush=True);e.shot(f'v{r}b')
