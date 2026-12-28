"""Shared rooms: original script against the converted DS script, same buttons.  t_shared.py record|compare rom room:x:y ..."""
import sys,pickle;from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from emu import *
mode,rom=sys.argv[1:3];f=ROOT/'work'/'shared.pkl';old=pickle.loads(f.read_bytes()) if mode=='compare' else {};new={}
e=Emu(rom,ROOT/'work'/'seed08.srm');e.field();w=e.w;b=e.save()
for a in sys.argv[3:]:
    r,x,y=(int(v,0) for v in a.split(':'));e.load(b);e.warp(r,x,y,170);log=[]
    for k in ('','UP','LEFT','A','DOWN','RIGHT','A','UP','','DOWN','A'):
        e.run(26,*([k] if k else []));log.append((e.room(),b''.join(e.rgb()[2])))
    new[a]=log
    if mode=='record':e.keep()
    if mode=='compare':
        p=old[a];d=[sum(m!=n for m,n in zip(q[1][0::3],o[1][0::3])) for q,o in zip(log,p)];same=[q[0]==o[0] for q,o in zip(log,p)]
        print(f'room {r:X}: room number the same {all(same)}, pictures identical {d.count(0)} of {len(d)}, pixels different {d}',flush=True);e.keep()
if mode=='record':f.write_bytes(pickle.dumps(new))
e.contact('shared_'+mode,4)
