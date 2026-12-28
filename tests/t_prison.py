"""The prison of the Tyrano Lair (room 12E) and room 6D: what opens with A must open, set its flag and give the controls back. t_prison.py [rom]"""
import sys;from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'tests'),str(R/'src'/'dsport')]
from emu import *
rom=sys.argv[1] if len(sys.argv)>1 else 'build/rooms.sfc';e=Emu(R/rom,R/'work'/'seed08.srm');e.field();w=e.w;W=lambda a:w[a]|w[a+1]<<8;b=e.save();bad=0
for o,bit in ((17,0x10),(18,0x20)):                                      # the two levers; their function 1 is what A starts
    e.load(b);w[0x10063]&=~0x30;w[0x11f]=0;e.warp(0x12e,0x1a,0x12,200)
    if w[0x12000]!=20:print('FAIL room 12E has',w[0x12000],'objects');bad+=1;continue
    f=W(0x12001+32*o+2);w[0x1180+2*o]=f&255;w[0x1181+2*o]=f>>8;w[0x11f]=0;back=None
    for i in range(60):
        e.run(10)
        if i==14:e.keep()
        if w[0x11f]&1 and w[0x10063]&bit and back is None:back=i
    ok=back is not None;bad+=not ok;print('PASS' if ok else 'FAIL',f'12E, lever {o}: flag',bool(w[0x10063]&bit),'controls',bool(w[0x11f]&1),flush=True)
e.contact('prison',2);sys.exit(bad)
