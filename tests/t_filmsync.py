"""Does the opening film's sound stay with its picture? t_filmsync.py (needs the film files in build/msu; SKIP without them)
1. By the files: every film's sound is as long as its pictures (four screen pictures each), so it cannot run away. With the DS game at hand, tools/films.py makes the sound from the film itself; how far it moves against the picture: docs/PLAY.md, 00144.
2. Played: brightness of the pictures and loudness of the sound, screen picture by screen picture, are laid over those of the files at the start, in the middle and at the end: both must be equally late, all the way."""
import sys,ctypes as C;from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'tests')]
from emu import *
M=R/'build'/'msu';T='Chrono Trigger - Ultimate';HZ=60.0988139;PICTURE=29*16*64+512;bad=0
if not (M/f'{T}.msu').exists():print('SKIP no film files');sys.exit(0)
def check(ok,t):
    global bad
    bad+=not ok;print('PASS' if ok else 'FAIL',t,flush=True)
COUNT=[2345,335,545,965,695,530,350,786,2390,470]
late=[round((((M/f'{T}-{i+1}.pcm').stat().st_size-8)/4/44100-4*n/HZ)*1000,1) for i,n in enumerate(COUNT)];check(max(map(abs,late))<2,f'sound as long as the pictures in all ten films: {late} thousandths of a second apart')
N=COUNT[0];SPOTS=[(r,c) for r in range(1,15,2) for c in range(1,28,2)]
def light(b):
    """one picture of the .msu: brightness in the middle of some tiles"""
    o=0
    for r,c in SPOTS:
        t=b[64*(29*r+c)+6:];v=0
        for k in range(4):v|=(t[16*k]>>3&1)<<2*k|(t[16*k+1]>>3&1)<<2*k+1
        q=b[PICTURE-512+2*v]|b[PICTURE-511+2*v]<<8;o+=(q&31)+(q>>5&31)+(q>>10&31)
    return o
def seen():
    b,w,h,p=e.pic;o=0
    for r,c in SPOTS:
        x,y=12+8*c+4,48+8*r+3
        if e.fmt==1:i=y*p+4*x;o+=(b[i]>>3)+(b[i+1]>>3)+(b[i+2]>>3)
        else:i=y*p+2*x;q=b[i]|b[i+1]<<8;o+=(q&31)+((q>>6 if e.fmt==2 else q>>5)&31)+(q>>11 if e.fmt==2 else q>>10&31)
    return o
loud=lambda b:sum(map(abs,memoryview(b).cast('h')[::4])) if b else 0
e=Emu(M/f'{T}.sfc',R/'work'/'seed08.srm');buf=[];cb=C.CFUNCTYPE(C.c_size_t,C.c_void_p,C.c_size_t)(lambda p,n:(buf.append(C.string_at(p,4*n)),n)[1]);e.D.retro_set_audio_sample_batch(cb);e.D.retro_reset()
END=4*N+400;WINDOW=[(300,900),(4*N//2,4*N//2+600),(4*N-900,4*N-300)];near=lambda f:any(a-5<=f<=b+5 for a,b in WINDOW);see={};hear=[]
for f in range(END):
    del buf[:];e.run(1);hear.append(loud(b''.join(buf)))
    if near(f):see[f]=seen()
with (M/f'{T}.msu').open('rb') as z:film=[light(z.read(PICTURE)) for _ in range(N)]
with (M/f'{T}-1.pcm').open('rb') as z:z.seek(8);s=memoryview(z.read()).cast('h');pcm=[sum(map(abs,s[2*round(k*44100/HZ):2*round((k+1)*44100/HZ):12])) for k in range(4*N)]
def best(now,then,a,b):
    """by how many screen pictures is what was noted in a to b later than the file?"""
    x=[now[f] for f in range(a,b)];mx=sum(x)/len(x);sx=sum((v-mx)**2 for v in x)**.5 or 1;o=[]
    for L in range(0,260):
        y=[then(f-L) for f in range(a,b)];my=sum(y)/len(y);sy=sum((v-my)**2 for v in y)**.5 or 1;o.append((sum((p-mx)*(q-my) for p,q in zip(x,y))/sx/sy,L))
    return max(o)
pics=[best(see,lambda k:film[min(N-1,k//4)] if k>=0 else 0,a,b) for a,b in WINDOW];ears=[best(hear,lambda k:pcm[k] if 0<=k<4*N else 0,a,b) for a,b in WINDOW]
for n,p,q in zip(('start','middle','end'),pics,ears):print(f'   {n}: picture {p[1]} screen pictures after power on (likeness {p[0]:.3f}), sound {q[1]} (likeness {q[0]:.3f})')
check(min(p[0] for p in pics+ears)>.9,'pictures and sound are recognised');gap=[q[1]-p[1] for p,q in zip(pics,ears)];check(max(map(abs,gap))<=6,f'sound against picture at start, middle and end: {gap} screen pictures (6 are a tenth of a second)');check(len({p[1] for p in pics})==1,'not one picture of the film came late')
print('PASS' if not bad else 'FAIL');sys.exit(bool(bad))
