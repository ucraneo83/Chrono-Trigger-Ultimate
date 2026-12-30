"""The marks behind the Extras, in the save memory at $3F7E00: what a new save has, what the hut and a fight add, what the first menu passes over, that marks outlive a reset. t_marks.py [rom]"""
import sys;from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'tests')]
from emu import *
rom=R/(sys.argv[1] if len(sys.argv)>1 else 'build/rooms.sfc');sv=bytearray((R/'work'/'seed08.srm').read_bytes()[:0x2000]);sv+=bytes(0x20000-len(sv));sv[0x1fe2]=0xff;sv[0x1fe3]=1;sv[0x1fe4]=1;sv[0x1fe5]=0;sv[0x1fe6]=0xa5
(R/'work'/'t_marks.srm').write_bytes(sv);bad=[];M=0x1fe00
def ok(c,t):
    print('ok  ' if c else 'FAIL',t,flush=True)
    if not c:bad.append(t)
def new():
    e=Emu(rom,R/'work'/'t_marks.srm');S=(C.c_ubyte*0x20000).from_address(e.D.retro_get_memory_data(0));return e,e.w,S,lambda a,n:{k for k in range(8*n) if S[M+a+k//8]>>(k&7)&1}
def menu(e,w):
    seen=[]
    for i in range(10):seen.append(w[2]);e.tap('RIGHT',wait=70)
    return sorted(set(seen))
e,w,S,bits=new();e.run(410);e.tap('START');e.run(170);ok(bytes(S[M:M+2])==b'CT' and bits(4,9)=={0},f'title: only its song is marked, {sorted(bits(4,9))}')
e.tap('X',wait=120);m=menu(e,w);ok(not {3,4,5}&set(m) and {0,1,2,6}<=set(m),f'first menu without techs, bestiary and things: entries {m}')
for k in range(4,0x76):S[M+k]=0xff
m=menu(e,w);ok(m==list(range(9)),f'everything marked: all nine entries, {m}')
e,w,S,bits=new();e.field();e.run(140);gear={w[0x2627+0x50*w[0x2980+i]+k] for i in range(9) if w[0x2980+i]<7 for k in range(4)}-{0};ok(bits(112,1)=={w[0x2980+i] for i in range(9) if w[0x2980+i]<7},f'heroes of the party: {sorted(bits(112,1))}');ok(gear<=bits(32,32),f'what they wear: {sorted(gear)}');ok(not bits(64,48),'no enemy yet')
for q in range(3):w[0x2837+q]=0xa0
w[0x2400]=200;w[0x2500]=1;e.run(140);ok(bits(16,7)=={h*8+k for h in range(3) for k in (0,2)},f'learned techs: {sorted(bits(16,15))}');ok(200 in bits(32,32),'a thing put into the bag')
ok(not bits(0x7a,1),'nothing had for the Arena yet');w[0x2983]=5;w[0x2627+0x50*5+2]=0x47;w[0x2401]=0xaf;w[0x2501]=1;w[0x101e4]=1;e.run(140)
ok({0x44,0x45,0x46,0x47}<=bits(32,32) and 0x48 not in bits(32,32),"Ayla's fist: those below it count too, the next one does not");ok(0x70 in bits(16,15) and 0x6f not in bits(16,15),'a gemstone opens its triple tech');ok(bits(0x7a,1)=={3},f'a thing for the Arena: {sorted(bits(0x7a,1))}')
D={int(a.split(':')[0]):tuple(map(int,a.split(':')[1:])) for a in (R/'work'/'entall.txt').read_text().split()};e.warp(592,*D[592],170)
for i in range(420):
    e.tap('A',wait=16)
    if bits(64,48):break
ok(296 in bits(64,48),f'the Dream Devourer as soon as the fight begins: {sorted(bits(64,48))}')
print('PASS' if not bad else 'FAIL',bad);sys.exit(bool(bad))
