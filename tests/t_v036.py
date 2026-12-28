"""v0.36's own extra rooms (shared number 1EC, stage in $7F003F) before and after our stage: t_v036.py record|compare rom"""
import sys,pickle;from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from emu import *
f=ROOT/'work'/'v036.pkl';e=Emu(sys.argv[2],ROOT/'work'/'seed08.srm');e.field();w=e.w;b=e.save();new={}
for stage in (2,3,5,7,8,12,16,20,24,26,33,36,40,41,42,43,44,45,46,47):
    e.load(b);w[0x1003f]=stage;w[0x112]=0xec;w[0x113]=1;w[0x114]=8;w[0x115]=12;w[0x116]=1;w[0x117]|=0x80;e.run(150);log=[]
    for k in ('UP','A','LEFT'):e.run(20,k);log.append((e.room(),w[0x1003f],b''.join(e.rgb()[2])))
    new[stage]=log
    if stage in(41,42,43,44,45,47):e.keep()
if sys.argv[1]=='record':f.write_bytes(pickle.dumps(new))
else:
    old=pickle.loads(f.read_bytes());same=[s for s in new if new[s]==old[s]];lit=[s for s in new if len(set(new[s][0][2][::997]))>12]
    print('PASS' if len(same)==len(new) else 'FAIL',f'{len(same)} of {len(new)} v0.36 rooms identical, {len(lit)} of them with a lit picture; different: {[s for s in new if s not in same]}');e.contact('v036',6)
