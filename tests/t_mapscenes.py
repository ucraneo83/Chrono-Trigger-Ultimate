"""Scenes that send the party to a world map with a special task (the map on the monitor of 2300 A.D., Epoch, Blackbird, Lavos ...): the same moment in our ROM and in the original. t_mapscenes.py [rom] [first number] [last]
Every command of a room script that leads to a map is played: its flags set as the script does just before, then the way to the map. Both games must leave the map again after about the same time and to the same room, or both stay there.
Until 2026-12-28 the map scripts had "stop" (52) as a filler: the monitor scene stood still for ever, black."""
import sys,re;from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'tests'),str(R/'src'/'dsport')]
from emu import *
from roms import *;from events import parse,snes_len
a=sys.argv[1:];OURS=R/(a[0] if a else 'build/rooms.sfc');first,last=(int(a[1]),int(a[2])) if len(a)>2 else (0,999)
S={}
for r in range(0x1f0):
    try:n,ptr,c,at=parse(snes_event(r))
    except Exception:continue
    P=sorted(at);cuts=set(ptr);flags=[];story=None
    for p in P:
        if p in cuts:flags=[];story=None
        o=c[p]
        if o==0x65 or o==0x66:                                                     # flag on or off: 7F0000 or 7F0100 + address, bit
            b,q=c[p+1],c[p+2];flags.append((0x10000+(0x100 if b&0x80 else 0)+q,1<<(b&7),o==0x65))
        elif o==0x5A:story=c[p+1]
        elif 0xDC<=o<=0xE1:
            w=c[p+1]|c[p+2]<<8;to=w&0x1ff
            if 0x1f0<=to<=0x1f7:S.setdefault((to,w>>9,c[p+3],c[p+4],tuple(flags[-8:]),story),(r,p))
            flags=[];story=None
L=sorted(S.items(),key=lambda x:x[1]);print('scenes that lead to a map',len(L))
def play(e,b,k):
    to,look,x,y,flags,story=k;e.load(b);w=e.w
    if story is not None:w[0x10000]=story
    for f,bit,on in flags:w[f]=w[f]|bit if on else w[f]&~bit
    w[0x112]=to&255;w[0x113]=to>>8|look<<1;w[0x114]=x;w[0x115]=y;w[0x116]=1;w[0x117]|=0x80;lit=0
    for i in range(400):
        e.run(10)
        if i>3 and e.room()!=to and e.room()!=here:return 'to %X'%e.room(),10*i
    n=len(set(e.pic[0][::997]));return 'stays',n
here=0xd8;b=(R/'work'/'play'/'guardian.state').read_bytes();e=Emu(OURS);res=[]
for (k,v) in L[first:last+1]:res.append(play(e,b,k))
e.reload(R/'originals'/'Chrono Trigger (USA).sfc');bad=0
for i,((k,v),q) in enumerate(zip(L[first:last+1],res)):
    o=play(e,b,k);same=q[0]==o[0] and (abs(q[1]-o[1])<=120 if q[0]!='stays' else (q[1]>8)==(o[1]>8));bad+=not same
    if not same or '-v' in sys.argv:print('ok  ' if same else 'BAD ',first+i,'room %X at %d'%v,'map %X'%k[0],'place',k[2:4],'story',k[5],'flags',[('%X'%(f-0x10000),'%02X'%bt,on) for f,bt,on in k[4]],'ours',q,'original',o,flush=True)
print('PASS' if not bad else 'FAIL','map scenes',len(res),'different',bad);sys.exit(bool(bad))
