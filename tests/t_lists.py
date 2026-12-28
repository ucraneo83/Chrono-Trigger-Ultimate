"""Lists and spells at the same time: one casts while the player opens another one's techs and items. The fight must go on, and the names in the window must stay right.
(Our names once kept their notes in work memory the spells use: the fight stopped for good.)  t_lists.py [rom]"""
import sys,ctypes as C;from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'tests'),str(R/'src'/'dsport')]
rom=str(R/(sys.argv[1] if len(sys.argv)>1 else 'build/rooms.sfc'));src=(R/'tests'/'t_original.py').read_text(encoding='utf8')
sys.argv=['t_original.py',rom];exec(src[src.index('from roms import'):src.index('bad=0')])
f=R/'work'/'control.sfc';bad=0;e=None
for party,enemy in (((0,1,2),12),((3,4,5),40),((6,1,0),240),((2,4,6),12),((5,3,1),1)):
    f.write_bytes(patched(rom,enemy))
    if e:e.reload(f,R/'work'/'seed08.srm')
    else:e=Emu(f,R/'work'/'seed08.srm')
    e.field();w=e.w;W=lambda x:w[x]|w[x+1]<<8;w[0x2830:0x2850]=bytes([255])*0x20
    for p in range(3):w[0x2980+p]=party[p]
    for p in range(7):
        w[0x2603+0x50*p:0x260b+0x50*p]=(999).to_bytes(2,'little')*2+(99).to_bytes(2,'little')*2
        w[0x2612+0x50*p]=w[0x260f+0x50*p]=99
    e.warp(0x7e,8,11,300);last=None;still=worst=casts=0;mp=[99]*3
    for i in range(70):
        for k in range(8):
            if w[0xaf0d+k]!=0xff and 0<W(0x5fb0+0x80*k)<65000:w[0x5fb0+0x80*k]=0x30;w[0x5fb1+0x80*k]=0x75              # they stay alive: only the lists and spells matter here
        for p in range(3):
            if w[0x5e34+0x80*p]<99:casts+=1
            w[0x5e30+0x80*p:0x5e36+0x80*p]=(999).to_bytes(2,'little')*2+(99).to_bytes(2,'little')
        for k,t in [('DOWN',5),('A',14)]+[('DOWN',5)]*(i%8)+[('A',12),('A',40),('B',4),('DOWN',4),('DOWN',4),('A',12),('DOWN',5),('B',4),('B',4)]:
            e.tap(k,wait=t);now=hash(bytes(w[0x5e2d:0x6200])+bytes(w[0xb180:0xb200]));still=0 if now!=last else still+1;worst=max(worst,still);last=now
    ok=worst<90 and casts>0 and w[0xaf0d]==enemy;bad+=not ok
    print('PASS' if ok else 'FAIL',f'party {party}, enemy {enemy}: {casts} spells, longest time without any change {worst} buttons',flush=True);e.keep()
e.contact('lists',5);sys.exit(bad)
