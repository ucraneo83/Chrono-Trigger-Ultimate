"""The last fight of the new story, as played: the scene with Magus and Schala, the Dream Devourer, Magus's two scenes, ending 13, the maps, the completion screen. t_final.py [rom]"""
import sys;from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'tests'),str(R/'src'/'dsport')]
from emu import *
e=Emu(R/(sys.argv[1] if len(sys.argv)>1 else 'build/rooms.sfc'),R/'work'/'seed08.srm');e.field();w=e.w;W=lambda a:w[a]|w[a+1]<<8;way=[];names=None;fight=None
w[0x2830:0x2850]=bytes([8]*7+[255]*0x19)
for q in range(7):                                                      # a strong party: with a beginner's defence the first blow ends it
    w[0x2603+0x50*q:0x260b+0x50*q]=(999).to_bytes(2,'little')*2+(99).to_bytes(2,'little')*2;w[0x260b+0x50*q:0x2613+0x50*q]=bytes([99]*8);w[0x262f+0x50*q:0x2637+0x50*q]=bytes([99]*8)
D={int(a.split(':')[0]):tuple(map(int,a.split(':')[1:])) for a in open(R/'work'/'entall.txt').read().split()}
e.warp(592,*D[592],170);n=w[0x12000];S=(C.c_ubyte*0x20000).from_address(e.D.retro_get_memory_data(0))
rolled=False
for i in range(900):
    here=w[0x1016f]+512 if e.room()==0x1c0 else e.room()
    if here not in way:way.append(here);e.keep()
    if w[0x12000]!=n and here==592 and 0<W(0x5e30)<=999 and w[0xaf0d]!=0xff:
        if fight is None:fight=i
        if i==fight+4:names=[S[0x14360+2*k]|S[0x14361+2*k]<<8 for k in range(3)];e.keep()
        for k in range(8):
            if w[0xaf0d+k]!=0xff and 1<W(0x5fb0+0x80*k)<65000:w[0x5fb0+0x80*k]=1;w[0x5fb1+0x80*k]=0
        for q in range(3):w[0x5e2d+0x80*q+0x38:0x5e2d+0x80*q+0x40]=bytes([99]*8);w[0x5e2d+0x80*q+0x71:0x5e2d+0x80*q+0x73]=bytes([255]*2);w[0x5e30+0x80*q:0x5e36+0x80*q]=(999).to_bytes(2,'little')*2+(99).to_bytes(2,'little')
        if (i-fight)%30<20:
            for t in range(20):
                e.run(1,*(['A'] if t<4 else []))
                for q in range(3):w[0x5e30+0x80*q:0x5e32+0x80*q]=(999).to_bytes(2,'little')
        else:
            for k,t in (('DOWN',6),('A',20),('DOWN',6),('DOWN',6),('A',16),('A',60),('B',6),('B',6)):e.tap(k,wait=t)
    elif 594 in way and not rolled and e.roll():rolled=e.skip_roll()                  # the staff roll after ending 13
    else:e.tap('A',wait=16)
    if way[-1]==0x1f6:break
ok=way==[592,593,594,0x1f0,0x1f2,0x1f6] and w[0x10182]&0x7f==13 and rolled;e.keep();e.contact('final',4)
print('PASS' if ok else 'FAIL',f'fight at step {fight}, way {[hex(x) if x<512 else x for x in way]}, ending {w[0x10182]&0x7f}, staff roll {rolled}');sys.exit(not ok)
