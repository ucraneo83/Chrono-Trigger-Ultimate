"""The title is the original's, picture by picture, and START leads to the files. t_titlepics.py [another ROM]: compares with that one instead of the original game.
Every single picture is compared: in builds 1 to 6 the C jumped for three pictures (746-748) and the pendulum for two, because 16 bytes of ours lay on the sine table (docs/PLAY.md 00113); a test of every tenth
picture had not seen it (reported by the user, 2026-12-29)."""
import sys,zlib;from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'tests'),str(R/'src'/'dsport')];other=Path(sys.argv[1]) if len(sys.argv)>1 else R/'originals'/'Chrono Trigger (USA).sfc';sys.argv=['x']
from emu import *
ROM=R/'build'/'rooms.sfc';bad=[]
def frames(rom):
    e=Emu(rom,R/'work'/'seed08.srm');o=[]
    for f in range(2200):e.run(1);o.append(zlib.compress(b''.join(map(bytes,e.rgb()[2])),1))
    return o
A=frames(ROM);B=frames(other)
for f,(a,b) in enumerate(zip(A,B),1):
    if a==b:continue
    a,b=zlib.decompress(a),zlib.decompress(b)
    if a!=b and max(abs(u-v) for u,v in zip(a,b))>8:bad.append(('picture',f,'differs'))
light=[f for f in range(2200) if sum(zlib.decompress(A[f])[::97])>4000];print('pictures compared',len(A),'| not black',len(light))
if len(light)<800:bad.append(('hardly anything to see',len(light)))
e=Emu(ROM,R/'work'/'seed08.srm');e.__dict__['sheet']=[]
for f in(746,1300,1440,1500,1900):e.run(f-e.frame);e.keep()
e.tap('START',wait=150);e.keep();n=sum(max(r)>60 for r in e.rgb()[2])
if n<100:bad.append(('START at the title','dark screen',n))
e.contact('t_titlepics',6);print('FAIL' if bad else 'PASS','the title is the original game\'s',bad[:8]);sys.exit(bool(bad))
