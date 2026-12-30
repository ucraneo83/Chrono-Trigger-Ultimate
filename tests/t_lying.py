"""The top of the tower (room 575) before and after the guardian's fall: the room comes up, one can walk, and afterwards the armour lies there (picture 14 of figure 3C, a fixed pose). t_lying.py [rom]
Builds 1 to 6 stayed black there on a second visit: the original's routine for the largest figures cannot draw fixed poses and asked for ever."""
import sys;from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'tests')]
from emu import *
e=Emu(R/(sys.argv[1] if len(sys.argv)>1 else 'build/rooms.sfc'),R/'work'/'seed08.srm');e.field();w=e.w;b=e.save();bad=0
for fallen in(0,8):
    e.load(b);e.run(1);w[0x1011f]=w[0x1011f]&~8|fallen;e.warp(575,15,22,60);e.run(150);y=w[0x1881+2] if w[0x1100+2]==0 else w[0x1881+w[0x197]];h=w[0x197];y=w[0x1880+h]|w[0x1881+h]<<8;e.run(24,'UP');y2=w[0x1880+h]|w[0x1881+h]<<8;e.run(30);e.keep()
    ok=w[0x119]==15 and y2<y and (not fallen or w[0x1301+22]==w[0xf01+22]==0x14 and w[0xf00+22]&0x80);bad+=not ok
    print('PASS' if ok else 'FAIL','fallen' if fallen else 'standing','brightness',w[0x119],'walked',y-y2,'picture of the armour %02X'%w[0xf01+22] if fallen else '')
e.contact('lying',2);sys.exit(bad)
