"""One room of the original with a script that starts a fight with two enemies of our choice: patched(rom, enemy) gives the ROM, room 7E is the place."""
import struct
from roms import *;from pack import pack
WITH={127:15}     # Red Mudbeasts run away at once without their Mud Imp
def event(n,flag=0x10):
    objs=[b'\xb8\x50\x4a\xf8\x00\xe3\x00\xad\x08\xd9\x08\x0b\x06\x0c\x0a\x0c\xad\x08\xd8'+bytes([flag,0])+b'\x56\x01\x6e\x01\xe3\x01\xb2']
    objs+=[bytes([0x80,i,0,0xb0]) for i in range(7)]+[bytes([0x83,(n,WITH.get(n,n))[j],3+j,0x8b,(5,11)[j],7,0x0d,0,0x17,0,0xb2]) for j in range(2)]
    c=bytearray();ptr=[];base=32*len(objs)
    for o in objs:q=base+len(c);c+=o;end=base+len(c);c+=b'\0';ptr+=[q]+[end]*15
    return bytes([len(objs)])+struct.pack(f'<{len(ptr)}H',*ptr)+bytes(c)
def patched(src,n):
    r=bytearray(open(src,'rb').read());z=pack(event(n));at=0x3f2c8a;assert not any(r[at:at+len(z)]),len(z);r[at:at+len(z)]=z
    p=0x3cf9f0+3*event_id(0x7e);r[p:p+3]=(at|0xc00000).to_bytes(3,'little');return r
