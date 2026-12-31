"""Reads the notes of the DS's songs (sound_data.sdat in the player's own copy) for music09.py: music(number) gives the tempos {tick: value} and for each track (length, [(tick, pitch, duration, instrument, loudness)])."""
import struct,sys
from pathlib import Path
w=lambda z,p,n:int.from_bytes(z[p:p+n],'little')
def sequence(z,j):
    """the bare events of song j"""
    info,fat=w(z,0x18,4),w(z,0x20,4);l=info+w(z,info+8,4);r=info+w(z,l+4+4*j,4);f=fat+12+16*w(z,r,2);q=z[w(z,f,4):][:w(z,f+4,4)]
    assert z[:4]==b'SDAT' and z[info:info+4]==b'INFO' and z[fat:fat+4]==b'FAT ' and q[:4]==b'SSEQ';return q[w(q,0x18,4):]
def event(q,p):
    """(kind, values, next place)"""
    k=q[p];p+=1
    def long():
        nonlocal p
        v=0
        while True:
            c=q[p];p+=1;v=v<<7|c&127
            if c<128:return v
    if k<128:v=q[p];p+=1;return k,(v,long()),p
    if k in(0x80,0x81):return k,(long(),),p
    if k==0x93:return k,(w(q,p+1,3),),p+4
    if k in(0x94,0x95):return k,(w(q,p,3),),p+3
    n=3 if 0xb0<=k<=0xbd else 1 if 0xc0<=k<=0xd7 else 2 if k in(0xe0,0xe1,0xe3,0xfe) else 0 if k in(0xfc,0xfd,0xff) else None
    assert n is not None,f'event {k:02X}';return k,(w(q,p,n),) if n else (),p+n
def music(j,z=None):
    if z is None:
        sys.path.insert(0,str(Path(__file__).resolve().parent/'dsport'));from roms import ds;z=ds('sound/sound_data.sdat')
    q=sequence(z,j);starts=[0];p=0
    while True:                                                        # the first track opens the others before it plays
        k,v,p=event(q,p)
        if k==0x93:starts.append(v[0])
        elif k!=0xfe:break
    tempos={};out=[]
    for p in starts:
        at=0;inst=0;back=[];notes=[];loud=127
        for _ in range(50000):
            k,v,p=event(q,p)
            if k<128:notes.append((at,k,v[1],inst,v[0]*loud//127))
            elif k==0x80:at+=v[0]
            elif k==0x81:inst=v[0]&127
            elif k==0xc1:loud=v[0]
            elif k==0xe1:tempos[at]=v[0]
            elif k==0x95:back.append(p);p=v[0]
            elif k==0xfd:p=back.pop()
            elif k in(0x94,0xff):break
        out.append((at,notes))
    return tempos,out
