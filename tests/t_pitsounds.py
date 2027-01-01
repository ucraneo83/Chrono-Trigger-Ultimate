"""The Arena's sounds: t_pitsounds.py [every n-th action]. In the Pit the sound chip has the battle's set of effects (the DS's numbers from 100 on mean that one), behind the prize screen the field's again;
every action and every item that has sounds on the DS is heard, and soon after it all is still: nothing rings on (six of the SNES's sounds do until they are stopped).
Plays a copy of the ROM in which all songs are silent from the moment the test asks for it."""
import sys,os,ctypes as C;from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'tests'),str(R/'src'/'dsport')]
from emu import *;from ds_moves import different;from dslayers import sections;from roms import SNES;import arenafx
FIELD,BATTLE=SNES[0x7430b:0x75b0b],SNES[0x75b0d:0x7730d];bad=[]
def quiet(rom):
    """songs become number 0 when 7FFFFD is set"""
    r=bytearray(rom);old=bytes(r[0x70004:0x70008]);assert old[0]==0x5c and set(r[0x417f00:0x417f40])=={255}
    c=bytes.fromhex('08e22048 af001e00 c910 d00c affdff7f f006 a900 8f011e00 6828')+old;r[0x417f00:0x417f00+len(c)]=c;r[0x70004:0x70008]=bytes.fromhex('5c007f41');return bytes(r)
f=ROOT/'work'/'t_pitsounds.sfc';f.write_bytes(quiet((ROOT/os.environ.get('ROM','build/rooms.sfc')).read_bytes()));e=Emu(f,ROOT/'work'/'seed08.srm');w=e.w;u=lambda a:w[a]|w[a+1]<<8;FT,OB=0x6580,0x6100
def chip():
    m=sections(bytes(e.save()))['SND'][0x2f00:0x4700];return 'battle' if m==BATTLE else 'field' if m==FIELD else 'neither'
def check(c,*what):
    if not c:bad.append(what);print('BAD',*what,flush=True)
w[0x1fffd]=0;e.run(2);w[0x1fffd]=0;e.field();w[0x1fffd]=1;buf=[];cb=C.CFUNCTYPE(C.c_size_t,C.c_void_p,C.c_size_t)(lambda p,n:(buf.append(C.string_at(p,4*n)),n)[1]);e.D.retro_set_audio_sample_batch(cb)
def loud():b=b''.join(buf);del buf[:];return max(map(abs,memoryview(b).cast('h')),default=0)
w[0x1010b]=0;w[0x1010c]=1;w[0x1010e]=1;e.warp(667,0x10,0x0d,200);check(chip()=='field','in the room before',chip());b=e.save();heard=0
def enter(f):
    e.load(b);w[0x101b2]=f;w[0x1010d]=0;w[0x125]=6;w[0x117]|=0x40
    for i in range(1500):
        e.run(1,*(('A',) if i%8<4 else ()))
        if w[0x1e01]==0x5a:signal.add(f)
        if u(FT+0x18)>4 and w[0x79]==0 and i>60:return
signal=set()
def still():
    for o in(0x18,0x19,0x48,0x49):w[FT+o]=0
step=int(sys.argv[1]) if len(sys.argv)>1 else 1
for k,(f,a) in enumerate(different()):
    if k%step:continue
    d=arenafx.dsobj.data(f'wireless/MonsDat/wMD_{f:04d}.dat') if not isinstance(f,bytes) else f;z=arenafx.action(d,a);sounds=z.count(bytes([6]))
    enter(f);check(chip()=='battle','in the Pit',(f,a),chip());w[FT+3]=15;w[FT+8+7]=255 if a>1 else 15;w[FT+8+4]=100 if a==1 else 0;w[FT+0x30+8+2]=0;w[FT+0x34]=100;w[FT+0x35]=20
    for o in(0,0x30):w[OB+o+0xc]=90;w[OB+o+0xd]=0;w[FT+o+0x1d]=0;w[FT+o+0x20]=0
    w[FT+0x16]=a-1 if a>1 else 8;w[FT+0x46]=8;w[FT+0x48]=w[FT+0x49]=0;L=u(FT+0x1a);w[FT+0x18]=L&255;w[FT+0x19]=L>>8;on=False;del buf[:]
    for i in range(900):
        e.run(1)
        if w[0x79] and w[0x52]==a and w[0x51]==0:
            if not on:del buf[:]
            on=True
        elif on:break
    check(on,'the action does not begin',(f,a));m=loud();heard+=m>500;t=[]
    for i in range(300):
        still();e.run(1)
        if i==240:del buf[:]
    check(m>500,'not heard',(f,a),m);r=loud();check(r<150,'rings on',(f,a),r)
for item in(0,5,6,7):                                          # what it uses for itself: the healing (A2, which never ends by itself on the SNES), Hawk Talon, Shield Cloak, Feral Wrath
    enter(1);w[FT+4]=50;w[FT+5]=0;w[FT+0x16]=item;w[FT+15]=255;w[FT+0x46]=8;w[0x73]=w[0x74]=200;L=u(FT+0x1a);w[FT+0x18]=L&255;w[FT+0x19]=L>>8;on=False;del buf[:];q=[]
    for i in range(480):
        e.run(1);on=on or w[0x79] and w[0x52]==6
        if on:still()
        if on and len(q)<7 and (i%60==59):q.append(loud())
    check(on and len(q)==7,'the item is not used',item,w[0x52],q)
    print("item",item,"loudness by the second",q);q and check(max(q[:2])>500,'item not heard',item,q);q and check(q[-1]<150,'the item rings on',item,q)
enter(1);put=lambda a,v:w.__setitem__(slice(a,a+2),v.to_bytes(2,'little'));put(FT+0x34,1);w[FT+0x3a]=0;put(FT+0x18,u(FT+0x1a))
for i in range(1500):
    e.run(4);w[FT+0x48]=w[FT+0x49]=0
    if u(FT+0x34)==0:break
    if w[0x79]==0:put(FT+0x18,u(FT+0x1a))
for i in range(300):
    if u(0x6100)==0 or w[0x25]==0 and i>40:break
    e.run(12);e.run(3,'A')
e.run(200);check(chip()=='field','behind the prize screen',chip());check(1 in signal,'no start signal');print('PASS' if not bad else 'FAIL','actions heard',heard,'faults',len(bad));sys.exit(bool(bad))
