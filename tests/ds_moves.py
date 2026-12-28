"""Records all different actions of the Arena's monsters on the DS itself: ds_moves.py <from> <to> -> work/nds/moves_<n>.json
Our smidge gets the other monster's timeline file in memory and the item for the tech; every picture: attacker, effects, hurt pose."""
import sys,json,struct;from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'tests'),str(R/'src'/'dsport')]
from nds import *
import arenafx as fx,dsobj
def different():
    seen={};out=[]
    for n in range(1,60):
        d=dsobj.data(f'wireless/MonsDat/wMD_{n:04d}.dat')
        for a in range(6):
            z=fx.action(d,a)
            if z not in seen:seen[z]=1;out.append((n,a))
    return out
if __name__=='__main__':
    lo,hi=int(sys.argv[1]),int(sys.argv[2]);D=different();print(len(D),'different actions')
    e=Nds();e.run(30);s=(ROOT/'work'/'nds'/'arena_l.state').read_bytes();e.load(s);e.run(5);m=e.m;A=0x14c6e0;O=0x2a40c2-0x8762
    u=lambda a:struct.unpack_from('<H',m,a)[0];i32=lambda a:struct.unpack_from('<i',m,a)[0]
    def put(a,v):struct.pack_into('<H',m,a,v&0xffff)
    for _ in range(900):
        if u(O+0x8758)==2:break
        e.run(1)
    b=e.save()
    for k,(n,a) in enumerate(D):
        if not lo<=k<hi:continue
        out=R/'work'/'nds'/f'moves_{n}_{a}.json'
        if out.exists():continue
        e.load(b);d=dsobj.data(f'wireless/MonsDat/wMD_{n:04d}.dat');m[O+0x60c0:O+0x60c0+len(d)]=d
        put(A+4,15);put(A+0x18,999 if a>1 else 15);put(A+0x12,100 if a==1 else 0);put(A+0x34+0xe,0);put(A+0x34+6,1600)
        m[O+0x84d4]=0;m[O+0x84d5]=0                          # both on the middle line
        put(O+0x875a,a-1 if a>1 else 8);put(O+0x8804,8)
        for q in (0x4f04,0x4f04+0x104):struct.pack_into('<i',m,O+q,90<<12)
        put(O+0x875e,u(O+0x8762));put(O+0x8760,0);rec=[];on=False
        for f in range(700):
            e.run(1);st,act,side,t=u(O+0x8758),u(O+0x8b90),m[O+0x8778],struct.unpack_from('<I',m,O+0x8b8c)[0]
            if st==3 and side==0 and act==a:
                on=True;fxs=[]
                for q in range(20):
                    if m[O+q*0x9c+0x3c5a]&1:fxs.append((i32(O+(q+1)*0x9c+0x3bb0)>>12,i32(O+(q+1)*0x9c+0x3bb4)>>12))
                rec.append((t,i32(O+0x4f00)>>12,i32(O+0x4f04)>>12,sorted(fxs)))
            elif on:break
        out.write_text(json.dumps(rec));print(k,(n,a),len(rec),'pictures; last time',rec[-1][0] if rec else None,flush=True)
