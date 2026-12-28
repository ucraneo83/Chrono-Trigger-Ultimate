"""Show DS lines in the game: t_text.py table:number ...  (a picture, to be looked at)"""
import sys,struct;from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'tests'),str(R/'src'/'dsport')]
from roms import *;from pack import pack;import dialog
from emu import *
src=(ROOT/'build'/'rooms.sfc').read_bytes()
def table(t,part):
    """find the table by its first packed string (the build prints no addresses)"""
    S=[dialog.pack(dialog.compose(b))+b'\0' if b else b'' for b in dialog.raw(dialog.FILE[t])[part*256:part*256+256]];body=b''.join(S);p=src.index(body);a=p-1-2*len(S);return (a-0x400000).to_bytes(3,'little')
def story_table(t):
    """tables 0-25 (the story): their address stands in the scripts of the finished ROM"""
    import story,events
    for r in range(1,0x1f0):
        z=ds_event(event_id(r)) if False else None
        try:n,ptr,c,at=events.parse(ds_event(int.from_bytes(ds_room(r)[12:14],'little')),events.ds_len)
        except Exception:continue
        if not any(c[p]==0xb8 and c[p+1]==t for p in at):continue
        q=0x3cf9f0+3*event_id(r);a=int.from_bytes(src[q:q+3],'little');x=unlz(a&0x3fffff if a>=0xc00000 else a,src)
        i=x.index(0xb8,1+32*x[0]);return x[i+1:i+4]
STORY=['cmes%d'%i for i in range(6)]+['kmes0','kmes1','kmes2','mesi0','mesk0','mesk1','mesk2','mesk3','mesk4','mess0','mest0','mest1','mest2','mest3','mest4','mest5','msg01','msg02','msg03','msg04']
e=None
for a in sys.argv[1:]:
    t,n=map(int,a.split(':'));dialog.FILE.update(enumerate(STORY));dialog.compose(dialog.raw(dialog.FILE[t])[n]);q=dialog.compose.choice;cmd=bytes([0xC0,n&255,q[0]<<2|q[1]]) if q else bytes([0xC1,n&255])
    objs=[b'\xb8'+(table(t,n>>8) if t>25 else story_table(t))+b'\0\xe3\0\xad\x04'+cmd+b'\xe3\1\xb2']+[bytes([0x80,i,0,0xb0]) for i in range(7)];c=bytearray();ptr=[];base=32*len(objs)
    for o in objs:x=base+len(c);c+=o;end=base+len(c);c+=b'\0';ptr+=[x]+[end]*15
    ev=bytes([len(objs)])+struct.pack(f'<{len(ptr)}H',*ptr)+bytes(c);r=bytearray(src);z=pack(ev);at=0x3f2c8a;r[at:at+len(z)]=z;p=0x3cf9f0+3*event_id(0x7e);r[p:p+3]=(at|0xc00000).to_bytes(3,'little');f=ROOT/'work'/'text.sfc';f.write_bytes(r)
    if e is None:e=Emu(f,ROOT/'work'/'seed08.srm')
    else:e.reload(f,ROOT/'work'/'seed08.srm')
    e.field();e.warp(0x7e,8,11,330);e.keep()
    if any(x in dialog.compose(dialog.raw(dialog.FILE[t])[n]) for x in b'\x0b\x0c'):
        e.tap('A',wait=150);e.keep()
    if 0 and b'\x0c' in dialog.compose(dialog.raw(dialog.FILE[t])[n]):e.tap('A',wait=150);e.keep()
e.contact('text',4)
