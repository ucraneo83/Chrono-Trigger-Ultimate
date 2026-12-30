"""The end of the game as on the DS: t_ending.py. An ending's script marks its number; then the film (only with the film file), the first time the
three scenes with the Vortex, the result, the completion written into the file that was played, the title."""
import sys,ctypes as C;from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'tests')]
from emu import *
bad=[]
def check(ok,t):
    print('ok  ' if ok else 'BAD ',t,flush=True)
    if not ok:bad.append(t)
s=bytearray((ROOT/'work'/'seed08.srm').read_bytes());p=ROOT/'work'/'t_ending.srm';p.write_bytes(s)
e=Emu(ROOT/'build'/'rooms.sfc',p);w=e.w;e.field();m=(C.c_ubyte*8192).from_address(e.D.retro_get_memory_data(0));u=lambda a:w[a]|w[a+1]<<8;b=e.save();sr=bytes(m);DREAM=0x58
def summed(q):
    a=q*0xa00;c=t=0
    for k in range(0x9fe,-1,-2):t+=(m[a+k]|m[a+k+1]<<8)+c;c=t>>16;t&=0xffff
    return t==(m[0x1ff0+2*q]|m[0x1ff1+2*q]<<8)
def run(ending,keys=0):
    """marks the ending in a room, as its script does; goes to the result screen"""
    w[0x10182]=0x80|ending;e.run(40);check(w[0x10182]==0x80|ending,'waits for a button');e.run(4,'A');check(e.skip_roll(9000),f'ending {ending}: the staff roll runs, START ends it');seen=[]
    for i in range(500):
        e.run(10)
        r=e.room()
        if r not in seen:seen.append(r)
        if i%25==0 and len(e.__dict__.get('sheet',[]))<14:e.keep()
        if w[0xf8]==ending and w[0x28]==15 and w[0x6100]==1:break
    e.run(30);e.keep();return seen
pressed=[]
def through(yes):
    """the messages, then save or not; title"""
    for i in range(12):
        if w[0x22] is None:break
        e.run(4,'A');e.run(26);e.keep()
        if w[0x50]==1 and w[0x78]==1:break
    pressed.append(i+1)
    if yes:
        for _ in range(2):e.tap('LEFT',wait=20);e.run(4,'A');e.run(26);e.keep()
        e.run(4,'A');e.run(26);e.keep()
        if w[0x78]!=1:e.run(4,'A');e.run(26);e.keep()
    else:e.run(4,'A');e.run(26);e.keep()
    e.tap('LEFT',wait=20);e.run(4,'A');e.run(200)
r=run(4);check(r[-3:]==[0x1f0,0x1f2,0x1f6] and len(r)<5,f'the first time the Vortex appears in three eras: {[hex(x) for x in r]}');check(m[0x1fe2]==0xff and m[0x1fe3]==1 and m[0x1fe4]==8 and m[0x1fe5]==0,f'marks {bytes(m[0x1fe2:0x1fe7]).hex(" ")}')
through(True);check(m[0x7fe]&0x45==0x45 and summed(0),f'the file has the Vortex open: {m[0x7fe]:02X}, check sum {summed(0)}');check(bytes(m[0x5f3:0x603])==sr[0x5f3:0x603],'and keeps its place')
e.run(900);e.keep();check(any(max(bytes(q)) for q in e.rgb()[2]),'title')
e.field();r=run(13);check(0x1f2 not in r and m[0x1fe3]==2 and m[0x1fe4]|m[0x1fe5]<<8==0x1008,f'the second time straight to the result: {[hex(x) for x in r]}, count {m[0x1fe3]}, endings {m[0x1fe5]:02X}{m[0x1fe4]:02X}')
through(True);i=bytes(m[0:0xf2]).find(bytes([DREAM]));check(i>=0 and m[0x100+i]==1 and summed(0),f'ending 13: the Dreamseeker is in the bag (place {i}), check sum {summed(0)}')
e.run(900);e.field();a=bytes(m[0:0xa00]);run(1);through(False);check(bytes(m[0:0xa00])==a and m[0x1fe3]==3,'"No" leaves the file alone')
check(pressed==[4,2,1],f'messages before the question about saving, as on the DS: the first time Arena and Extras, Vortex, ending, new option; ending 13 its number and the Dreamseeker; else the ending alone: {pressed}')
e.contact('t_ending',8);print('PASS' if not bad else 'FAIL',bad);sys.exit(bool(bad))
