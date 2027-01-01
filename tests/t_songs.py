"""The DS's four new songs in the finished ROM (src/music09.py, dssound.py), read back the way the engine reads them: no emulator, half a minute.
Every note of the eight lines that were kept begins when the DS's does and with the DS's pitch (through the tuning of its sample), all voices are equally long, the samples unpack to what was packed, tables and sizes stay
within what the engine and the sound chip have. How they sound was compared with recordings of the DS game (2026-12-31, docs/PLAY.md) and by the user."""
import sys,io,contextlib,struct,math;from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'src'),str(R/'src'/'dsport')]
import music09,dssound;from roms import SNES
r=(R/'build'/'rooms.sfc').read_bytes();W=lambda d,a:d[a]|d[a+1]<<8;L3=lambda a:int.from_bytes(r[a:a+3],'little');bad=0
def check(ok,t,*x):
    global bad
    bad+=not ok;print('PASS' if ok else 'FAIL',t,*([] if ok else x))
ARGS={0xc4:1,0xc6:1,0xd6:1,0xdc:1,0xf0:1,0xf2:1,0xf7:2,0xf8:2,0xfd:1}
def play(z,p):
    """(length, [(tick, note, instrument)]) of a voice"""
    t=0;o=[];inst=octave=None;back=None
    while True:
        c=z[p];p+=1
        if c<0xc4:
            n,l=divmod(c,14)
            if n<12:o.append((t,12*octave+n,inst))
            t+=music09.LENGTHS[l]
        elif c==0xe2:back=[p+1,z[p]];p+=1
        elif c==0xe3:
            if back[1]:back[1]-=1;p=back[0]
        elif c==0xeb:return t,o
        elif c==0xd7:octave+=1
        elif c==0xd8:octave-=1
        elif c==0xd5:pass
        else:
            if c==0xd6:octave=z[p]
            if c==0xdc:inst=z[p]
            p+=ARGS[c]
S,T,LV=0x418000,0x418200,music09.LEVELS;at=L3(0x70667)
P=at;Q=r.find(b'\x7f',0x70390,0x703c0);loops=L3(Q+1);tun=L3(r.find(b'\xbf',0x7043c,0x70440)+1);env=L3(r.find(b'\xbf',0x7048a,0x70490)+1);n_=(loops-P)//3
check(P==music09.SAMPLES and loops==P+3*n_ and tun==loops+2*n_ and env==tun+2*n_ and env+2*n_<=0x418000,f'the engine reads the longer tables of samples ({n_})',hex(P),hex(loops),hex(tun),hex(env))
check(r[P:P+186]==SNES[0x70aea:0x70aea+186] and r[loops:loops+124]==SNES[0x70ba4:0x70ba4+124] and r[tun:tun+124]==SNES[0x70c20:0x70c20+124] and r[env:env+124]==SNES[0x70c9c:0x70c9c+124],'the original\'s 62 samples are as they were')
for n,j in enumerate((93,94,95,92)):
    k=83+n;a=L3(S+3*k);z=r[a:a+W(r,a)+2];base=W(z,2)-0x26;V=[W(z,6+2*i)-base+2 for i in range(8)];end=W(z,4)-base+2;got=[play(z,v) for v in V if v<end]
    with contextlib.redirect_stdout(io.StringIO()):lines,steps,tempos,length=music09.parts(j)
    length=round(length/24)*24;check(len(got)==8 and {l for l,_ in got}=={length},f'song {k}: eight voices of {length} ticks',[l for l,_ in got])
    ids=[W(r,T+32*k+2*i) for i in range(16)];ids=[x for x in ids if x];miss=0;total=0;shift={}
    for (t,_),L,(_,o) in zip(lines,lines.values(),got):
        st=steps[t];want={}
        for tick,key,d,v,s,_ in L:
            q=round(tick/st)*st
            if q<length and (q not in want or want[q][1]<v):want[q]=(key,v,s)
        have={q:(p,i) for q,p,i in o};total+=len(want)
        for q,(key,v,s) in want.items():
            if q not in have:miss+=1;continue
            p,i=have[q];x=ids[i-0x20];w=struct.unpack('>h',r[tun+2*(x-1):tun+2*(x-1)+2])[0];shift.setdefault((i,s[:2]),set()).add(p-key)
    check(miss==0,f'song {k}: all {total} notes begin with the DS\'s',miss);check(all(len(v)==1 for v in shift.values()) and len({i for i,_ in shift})==len(shift),f'song {k}: each of its {len(shift)} samples keeps one distance to the DS\'s keys',{a:b for a,b in shift.items() if len(b)>1})
    size=sum(W(r,L3(P+3*(x-1))) for x in ids);check(size<=music09.ROOM and len(z)<=0x2700,f'song {k}: {len(ids)} samples of {size} bytes, notes {len(z)}: room in the chip\'s memory')
    steps_,loud=r[LV+2*k],r[LV+2*k+1];check(0x4901+size<=0xf100-0x800*(steps_&15) and loud>=100,f'song {k}: the echo ends above the samples, loudness {loud}',steps_)
    off=[]
    for x in ids:
        a=L3(P+3*(x-1));m=W(r,a);b=r[a+2:a+2+m];lo=W(r,loops+2*(x-1))
        if m%9 or any(b[i]&1 for i in range(0,m-9,9)) or not b[m-9]&1 or lo%9 or lo>=m:off.append((hex(x),m,lo))
    check(not off,f'song {k}: whole blocks, one end, loops inside',off)
check(r[LV+2*87:LV+2*88]==SNES[0x7241d+2*47:0x7241d+2*48],'song 87, the DS\'s 83 without the heartbeats, has echo and loudness of its model 47')
print('PASS' if not bad else 'FAIL',bad);sys.exit(bool(bad))
