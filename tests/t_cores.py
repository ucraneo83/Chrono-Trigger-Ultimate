"""The new rooms on two emulators: Mesen (the exact one) and Snes9x (what players use).
t_cores.py take [room ...]      enters every room as an exit does and keeps eight pictures of each, four frames apart -> work/cores/<core>/<room>.bin
                                (once as it is for Snes9x, once with CORE=mesen, tests/emu_mesen.py)
t_cores.py compare [room ...]   the best pair of pictures of each room; FAIL where more than 2 % of the dots differ by more than two of 31 steps
Rooms whose scene runs on its own clock are judged by eye: work/shots/cores_<n>.png shows the worst (above Mesen, below Snes9x)."""
import sys,os,zlib;from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'tests')]
MOVES={659:'a fight on a moving belt, looked at 2026-12-29: the same, the belt a few dots further on'}
OUT=R/'work'/'cores';CORE=os.environ.get('CORE','snes9x');D=dict((int(a.split(':')[0]),tuple(map(int,a.split(':')[1:]))) for a in open(R/'work'/'entall.txt').read().split())
def take(rooms):
    from emu import Emu
    e=Emu(R/'build'/'rooms.sfc',R/'work'/'seed08.srm');e.field();b=e.save();(OUT/CORE).mkdir(parents=True,exist_ok=True);bad=[]
    for r in rooms:
        e.load(b);e.warp(r,*D[r],330);P=[]
        for _ in range(8):P.append(rgb16(e));e.run(4)
        (OUT/CORE/f'{r}.bin').write_bytes(zlib.compress(b''.join(P)))
        if e.room()!=0x1c0 or e.w[0x1016f]!=r-512:bad.append((r,hex(e.room()),e.w[0x1016f]+512))
        print(r,flush=True)
    print('taken on',CORE,len(rooms),'| not in their room at the end',bad)
def rgb16(e):
    """224 lines of 256 dots, 3 bytes each: 0 to 31"""
    w,h,rows=e.rgb();o=b''.join(bytes((v*31+127)//255 for v in q[:768]) for q in rows[:224]);return o+bytes(768*224-len(o))
def compare(rooms):
    import numpy as np;from PIL import Image
    res=[]
    for r in rooms:
        try:a,b=(np.frombuffer(zlib.decompress((OUT/c/f'{r}.bin').read_bytes()),np.uint8).reshape(-1,224,256,3).astype(int) for c in('mesen','snes9x'))
        except FileNotFoundError:res.append((1,r,None,None));continue
        best=min(((np.abs(p-q).max(2)>2).mean(),i,k) for i,p in enumerate(a) for k,q in enumerate(b));res.append((best[0],r,a[best[1]],b[best[2]]))
    res.sort(key=lambda t:-t[0]);bad=[(r,'%.1f %%'%(100*d)) for d,r,_,_ in res if d>.02 and not(r in MOVES and d<.25)]
    show=[t for t in res if t[2] is not None][:24]
    for n in range(0,len(show),6):
        S=np.zeros((448,6*256,3),np.uint8)
        for i,(d,r,p,q) in enumerate(show[n:n+6]):S[:224,256*i:256*i+256]=p*255//31;S[224:,256*i:256*i+256]=q*255//31
        Image.fromarray(S).save(R/'work'/'shots'/f'cores_{n//6}.png')
    print('shown, worst first:',[t[1] for t in show]);print('rooms',len(res),'| alike',len(res)-len(bad));print('FAIL' if bad else 'PASS',bad);return bool(bad)
if __name__=='__main__':
    rooms=[int(a) for a in sys.argv[2:]] or sorted(D)
    sys.exit(take(rooms) if sys.argv[1]=='take' else compare(rooms))
