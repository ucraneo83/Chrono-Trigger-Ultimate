"""Extras, "Usable by" on the pages of the things: only heroes who have joined, as on the DS (21334A4), letter by letter for every page; no line when there is none of them; Magus counts when he
has joined, not when he was only met; the DS asks the file that was chosen (seen in the DS game, 2026-12-31), and so do we; the game itself notes who is in the party. t_usable.py [rom [passes]]"""
import sys;from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'tests'),str(R/'src'/'dsport')]
from emu import *
import encyclo;from pages import Page
rom=R/(sys.argv[1] if len(sys.argv)>1 else 'build/rooms.sfc');PASSES=int(sys.argv[2]) if len(sys.argv)>2 else 3;D=rom.read_bytes()
sv=bytearray((R/'work'/'seed08.srm').read_bytes()[:0x2000]);sv+=bytes(0x20000-len(sv));sv[0x1fe2]=0xff;sv[0x1fe3]=1;sv[0x1fe4]=1;sv[0x1fe5]=0;sv[0x1fe6]=0xa5
(R/'work'/'t_usable.srm').write_bytes(sv);bad=[];M=0x1fe00
def ok(c,t):
    print('ok  ' if c else 'FAIL',t,flush=True)
    if not c:bad.append(t)
class Kept:
    """a page of which only what is written on it is kept: cell -> (letter, colour)"""
    def __init__(s):s.c={}
    def put(s,x,y,t,colour=0):
        for i,q in enumerate(t):s.c[x+i,y]=(ord(q),colour)
        return x+len(t)
def wanted(p,use,joined):
    """the finished page's cells (letter, colour) with the line as it must be. use: as in the ROM's table; joined: set of 0-6"""
    c={(x,y):(p.low[32*y+x],p.high[32*y+x]) for y in range(28) for x in range(32)};who=[j for j in range(7) if use>>(7-j)&1]
    if use and not all(j in joined for j in who):
        y=use>>8&31
        for q in range(1+(use>>13&1)):
            for x in range(1,31):c[x,y+q]=(0,0)
        k=Kept();w=encyclo.Writer(k,y,31);w.line('Usable by:',', '.join(encyclo.HEROES[j] for j in who if j in joined));c.update(k.c)
    return c
T=encyclo.order();U=[encyclo.useline(c) for c in T]
e=Emu(rom,R/'work'/'t_usable.srm');w=e.w;S=(C.c_ubyte*0x20000).from_address(e.D.retro_get_memory_data(0))
# ---- the game marks who is in the party, and does not take a Magus who was only met for one who joined
e.field();S[M]=ord('C');S[M+1]=ord('T')
for k in range(2,0x7e):S[M+k]=0
for q in range(9):w[0x2980+q]=0x80
w[0x2980]=0;w[0x2981]=3;S[M+0x40+0xfa//8]|=1<<(0xfa%8);w[0x101ef]=0;e.run(400)
ok(w[0x101ef]==9 and S[M+0x70]&9==9,f'Crono and Robo in the party, Magus only met: joined {w[0x101ef]:02X}, pictures {S[M+0x70]:02X}')
w[0x2985]=6;e.run(400);ok(w[0x101ef]==0x49,f'Magus in the party (one who waits): joined {w[0x101ef]:02X}')
w[0x2980]=0x80;e.run(200);ok(w[0x101ef]==0x49,f'Crono gone: he stays among them: {w[0x101ef]:02X}')
# ---- all pages
e.D.retro_reset();e.D.retro_get_memory_data.restype=C.c_void_p;V=(C.c_ubyte*0x10000).from_address(e.D.retro_get_memory_data(3))
e.run(410);e.tap('START');e.run(170);S[M]=ord('C');S[M+1]=ord('T')
for k in (*range(4,0x76),*range(0x78,0x7c)):S[M+k]=0xff                                          # all entries open, those of the quests and the Arena too
def join(J,old=False):
    """in the chosen file; old: a save of build 8 and before, which has only the list of who is in the party"""
    f=(w[0x68]|w[0x69]<<8)-0x6000;assert f in(0,0xa00,0x1400),hex(f);L=sorted(J) if old else [];S[f+0x7f2]=0 if old else sum(1<<j for j in J)
    for q in range(9):S[f+0x580+q]=L[q] if q<len(L) else 0x80
e.tap('X',wait=140)
for _ in range(20):
    if w[0]==0 and w[2]==5:break
    e.tap('RIGHT',wait=70)
SETS=[set(),{0},{0,1,2},{0,1,2,3},{0,1,2,3,4},{0,1,2,3,4,5},{6},{1,4,6},{0,1,2,3,4,5,6}];order=0;J=SETS[0];join(J);e.tap('A',wait=100);seen=wrong=0;kept=set()
ok(w[0]==0xa and (w[6]|w[7]<<8)==len(T)==259,'the section of the things, 259 pages')
P={}
for i in range(PASSES*len(T)):
    k=w[2]|w[3]<<8
    if k not in P:P[k]=Page(D,0x1236+k)
    q=wanted(P[k],U[k],J);diff=[(x,y) for (x,y),v in q.items() if (V[0xf800+64*y+2*x],V[0xf801+64*y+2*x])!=v and not(v[0]==0 and V[0xf800+64*y+2*x] in(0,32))]
    diff=[(x,y) for x,y in diff if not any(t in P[k].row(y) for t in('In the bag','Owned','In bag'))]                     # how many one has: written while the game runs, too
    seen+=1
    if diff or S[M+0x100]:
        wrong+=1
        if wrong<12:print('   page',k,encyclo.one(encyclo.msg('item',encyclo.number(T[k]))),'joined',sorted(J),'differs at',diff[:6],'|',''.join(chr(V[0xf800+64*diff[0][1]+2*x]) if 32<=V[0xf800+64*diff[0][1]+2*x]<127 else ' ' for x in range(32)),flush=True);e.keep()
    a=(U[k]&0xff,tuple(sorted(J)))
    if U[k]>>13&1 and a not in kept and len(kept)<12:kept.add(a);e.keep()                                                  # pictures of the long lines
    order+=1;J=SETS[(k*5+order//len(T)*4+order%7)%len(SETS)];join(J,order%2==1);e.tap('RIGHT',wait=40)
ok(not wrong,f'{seen} pages shown with nine sets of heroes, {wrong} wrong')
e.contact('usable',4);print('PASS' if not bad else 'FAIL',bad);sys.exit(bool(bad))
