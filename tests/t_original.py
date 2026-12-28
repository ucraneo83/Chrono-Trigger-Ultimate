"""Original enemies in an original room must fight as before: t_original.py rom enemy ...
Our hooks sit in instructions every fight uses, so a mistake there shows up here first (it did: tech 83 froze)."""
import sys,struct;from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'tests'),str(R/'src'/'dsport')]
from roms import *;from pack import pack
def event(n,flag=0x10):
    objs=[b'\xb8\x50\x4a\xf8\x00\xe3\x00\xad\x08\xd9\x08\x0b\x06\x0c\x0a\x0c\xad\x08\xd8'+bytes([flag,0])+b'\x56\x01\x6e\x01\xe3\x01\xb2']
    objs+=[bytes([0x80,i,0,0xb0]) for i in range(7)]+[bytes([0x83,n,3+j,0x8b,(5,11)[j],7,0x0d,0,0x17,0,0xb2]) for j in range(2)]
    c=bytearray();ptr=[];base=32*len(objs)
    for o in objs:q=base+len(c);c+=o;end=base+len(c);c+=b'\0';ptr+=[q]+[end]*15
    return bytes([len(objs)])+struct.pack(f'<{len(ptr)}H',*ptr)+bytes(c)
def patched(src,n):
    r=bytearray(open(src,'rb').read());z=pack(event(n));at=0x3f2c8a;assert not any(r[at:at+len(z)]),len(z);r[at:at+len(z)]=z
    p=0x3cf9f0+3*event_id(0x7e);r[p:p+3]=(at|0xc00000).to_bytes(3,'little');return r
from emu import *
bad=0
for n in map(int,sys.argv[2:]):
    rom=ROOT/'work'/'control.sfc';rom.write_bytes(patched(sys.argv[1],n))
    e=Emu(rom,ROOT/'work'/'seed08.srm') if n==int(sys.argv[2]) else e
    if n!=int(sys.argv[2]):e.reload(rom,ROOT/'work'/'seed08.srm')
    e.field();w=e.w;W=lambda x:w[x]|w[x+1]<<8
    for p in range(3):w[0x2603+0x50*p:0x2607+0x50*p]=(999).to_bytes(2,'little')*2
    e.warp(0x7e,8,11,300);last=None;quiet=worst=0;acts=set()
    for i in range(130):
        e.run(9);t=(W(0xb1d2),w[0xb18c],tuple(W(0x5e30+0x80*k) for k in range(4)));quiet=0 if t!=last else quiet+1;worst=max(worst,quiet);last=t;acts.add(w[0xb18c])
        for p in range(3):
            if W(0x5e30+0x80*p)<300:w[0x5e30+0x80*p:0x5e32+0x80*p]=(999).to_bytes(2,'little')
    ok=w[0xaf0d]==n and worst<60;bad+=not ok;print('PASS' if ok else 'FAIL','enemy',n,'actions',sorted(map(hex,acts)),'longest silence',worst,flush=True)
sys.exit(bad)
