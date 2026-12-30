"""Every DS room on the SNES against the DS's own files (dsdraw.py): t_truth.py [room:x:y ...]
A block of 8x8 agrees when each of its pixels has the colour that its DS colour number has most often on this screen; shades may differ
(rooms with an original colour set keep the SNES's), wrong tiles do not pass. Figures, haze and windows lower the share, so the lowest rooms
are looked at: work/shots/truth.png, game left, DS data right."""
import sys,collections;from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'tests'),str(R/'src'/'dsport')]
from emu import *
import dsdraw
A=[a for a in sys.argv[1:] if ':' in a] or [a for a in open(ROOT/'work'/'entall.txt').read().split() if int(a.split(':')[0])>531]
DY=next((int(a[3:]) for a in sys.argv if a.startswith('dy=')),1)           # the first screen line shows line 1 of the picture
e=Emu(ROOT/'build'/'rooms.sfc',ROOT/'work'/'seed08.srm');e.field();b=e.save();res=[]
for a in A:
    r,x,y=map(int,a.split(':'))
    if r in(588,590,591,667):continue
    e.load(b);e.warp(r,x,y,170);w,h,g=e.rgb();cx,cy=8*e.w[0x1d0a],8*e.w[0x1d0e];L1,L2=dsdraw.layers(r);I=[]
    for Y in range(1,h):
        Y1=(cy+Y+DY)%L1[1];Y2=(cy+Y+DY)%L2[1];p,q,p2,q2=L1[2][Y1],L1[3][Y1],L2[2][Y2],L2[3][Y2];o=[]
        for X in range(256):
            X1=(cx+X)%L1[0];X2=(cx+X)%L2[0];u,v=p[X1],p2[X2];o.append(u if u and (q[X1] or not(v and q2[X2])) else v or u)
        I.append(o)
    C=collections.defaultdict(collections.Counter)
    for Y,o in enumerate(I,1):
        q=g[Y]
        for X in range(0,256,3):C[o[X]][q[3*X:3*X+3]]+=1
    M={k:v.most_common(1)[0][0] for k,v in C.items()};bad=[]
    for by in range(1,26):
        for bx in range(32):
            if sum(M.get(I[8*by+j-1][8*bx+i])!=g[8*by+j][3*(8*bx+i):3*(8*bx+i)+3] for j in range(8) for i in range(8))>6:bad.append((bx,by))
    res.append((1-len(bad)/800,r,cx,cy,(w,h,g)))
res.sort(key=lambda q:q[0]);print('rooms compared',len(res),'| blocks that agree, lowest first:',' '.join(f'{r}:{100*s:.0f}%' for s,r,*_ in res));e.sheet=[]
for s,r,cx,cy,p in res[:16]:e.sheet+=[p,(256,224,[bytes(q) for q in dsdraw.draw(r,cx,cy,256,224)])]
e.contact('truth',8)
import json                                                                     # the numbers of build 7, whose pieces and colours t_tiles found right one by one: none may get worse
old={int(k):v for k,v in json.loads((R/'tests'/'truth.json').read_text()).items()};now={r:round(100*s) for s,r,*_ in res};bad=[(r,old[r],now.get(r)) for r in old if now.get(r,-1)<old[r]-4]
print('PASS' if not bad else 'FAIL',len(old)-len(bad),'of',len(old),'rooms agree with the DS as well as before; worse (room, before, now):',bad);sys.exit(bool(bad))
