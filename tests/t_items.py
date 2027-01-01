"""The DS's items in the menu: every new piece of equipment, food, and quest items by their bits. Makes a picture to be looked at."""
import sys;from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'tests'),str(R/'src'/'dsport')]
from emu import *
gear=[0x56,0x57,0x58,0x59,0x1b,0x1c,0x2a,0x2b,0x3a,0x49,0x4a,0x1d,0x1e,0x5a,0xe8,0xe9,0xea,0xeb,0x2c,0x2d,0xec,0xed,0x94,0xf2,0xf3,0xee,0xef,0xf0,0xf1,0x7b,0xbc,*range(0xf4,0xf9)]
e=Emu(ROOT/'build'/'rooms.sfc',ROOT/'work'/'seed08.srm');e.field();w=e.w;bad=0;b=e.save()
def check(ok,t):
    global bad
    bad+=not ok;print('PASS' if ok else 'FAIL',t)
def menu():e.tap('X',wait=70);e.tap('RIGHT',wait=45);e.tap('A',wait=45)
bag=lambda:[w[0x2400+i] for i in range(256) if w[0x2400+i] and w[0x2500+i]]
for i in range(256):w[0x2400+i]=w[0x2500+i]=0
for i,n in enumerate(gear):w[0x2400+i]=n;w[0x2500+i]=1
menu();check(bag()==gear,f'{len(gear)} new items stay in the bag');e.keep()
for _ in range(4):
    for _ in range(9):e.tap('DOWN',wait=6)
    e.run(12);e.keep()
e.load(b)
for i in range(256):w[0x2400+i]=w[0x2500+i]=0
w[0x2400]=0xbd;w[0x2500]=3
for held in (0b000000000101,0b111000100000,0b000000000000):
    w[0x101b0]=held&255;w[0x101b1]=held>>8;s=e.save();menu();n=bin(held).count('1')
    check(bag()==[0xbd]+[0xf9+i for i in range(n)],f'quest bits {held:012b}: bag '+' '.join(f'{x:02X}' for x in bag()));e.keep()
    for _ in range(n):e.tap('DOWN',wait=110);e.keep()
    k=bag();e.load(s)
    for i in range(256):w[0x2400+i]=k[i] if i<len(k) else 0;w[0x2500+i]=i<len(k)
e.load(b);a=[];                                                                              # SELECT held while the bag opens: nothing else (v0.36 had a quest list there)
for keys in ((),('SELECT',)):
    e.load(b);e.tap('X',wait=70);e.tap('RIGHT',wait=45);e.run(4,'A',*keys);e.run(60,*keys);e.run(60);a.append(b''.join(e.rgb()[2]))
check(a[0]==a[1],'SELECT held while the bag opens changes nothing');e.keep()
e.contact('items',5);sys.exit(bad)
