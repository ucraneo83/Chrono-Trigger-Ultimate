"""Every light column of the End of Time as played: step in, A, Yes -> the room the DS's script names; then No -> stay: t_columns.py [rom]"""
import sys,re;from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'tests'),str(R/'src'/'dsport')]
src=(R/'tests'/'t_hall.py').read_text(encoding='utf8');i=src.index('e.field()');ROM=sys.argv[1] if len(sys.argv)>1 else 'build/rooms.sfc';sys.argv=sys.argv[:1];exec(compile(src[:i].replace("ROOT/'build'/'rooms.sfc'",'ROOT/ROM'),'t_hall','exec'))
from events import parse,ds_len
from roms import ds_event
_,_,c,sizes=parse(ds_event(283),ds_len);L=sorted(sizes);C=[]
room=lambda:e.room() if e.room()!=0x1c0 else 512+w[0x1016f]
for k,p in enumerate(L):                                     # column: position test, position test ... way out
    if c[p]==0x12 and c[p+1]==9 and c[p+3]==0 and c[L[k+1]]==0x12 and c[L[k+1]+1]==10:
        d=next((q for q in L[k:k+40] if c[q] in(0xdd,0xde,0xdf,0xe0,0xe1,0xdc)),None)
        if d:C.append((c[p+2],c[L[k+1]+2],(c[d+1]|c[d+2]<<8)&0x3ff,next((c[q+1]|c[q+2]<<8 for q in L[k:k+20] if c[q]==0xc3),None)))
C=sorted(set(C));print(len(C),'columns',[(x,y,hex(r)) for x,y,r,_ in C])
e.field();w[0x10000]=0xd0
w[0x100a6]|=7                                              # the three outer pairs are open
w[0x1010f]=0x1f
for a in (0x10100,):w[a]&=0xfe
b=e.save();done=long=0
for x,y,want,text in C:
    for yes in (1,0):
        e.load(b);e.warp(0x1d0,x,y+(1 if yes else 1),240)
        for _ in range(30):
            if w[0x11f]==1:break
            e.tap('A',wait=20)
        go(16*x+8,16*y+9,tol=3);e.run(24)
        if yes:e.keep()
        # the script looks at the button every few frames (5 or 6 on average, 12 at the most, in build 6 as in build 7): A is held until it has seen it
        way=0
        while w[0x11f]&1 and way<40:e.run(1,'A');way+=1
        long=max(long,way);check(way<=14,f'column ({x},{y}): A is seen after {way} frames')
        for t in range(60):
            e.run(1)
            if not w[0x126]:break                                          # "Hey!" closes
        for t in range(120):
            e.run(1)
            if w[0x126]:break                                              # the question
        check(w[0x126],f'column ({x},{y}): the question stands');e.run(100)
        if yes:e.keep()
        else:e.tap('DOWN',wait=20)
        e.run(6,'A')
        for t in range(50):
            if room()!=0x1d0:break
            e.run(10)
        r=room()
        if yes:e.run(150);e.keep()
        ok=(r==want) if yes else (r==0x1d0 and w[0x11f]==1);done+=ok and yes;check(ok,f'column ({x},{y}) {"Yes" if yes else "No"}: room {r:x}, wanted {want if yes else 0x1d0:x}')
e.contact('t_columns',12);print('PASS' if not bad else 'FAIL',done,'of',len(C),'columns lead where the DS says, longest wait for the button',long,'frames, faults',len(bad));sys.exit(bool(bad))
