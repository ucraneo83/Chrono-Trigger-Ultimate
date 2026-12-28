"""Opens every chest of the DS rooms: the right thing comes out, once only. t_chests.py [room ...]"""
import sys;from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'tests'),str(R/'src'/'dsport')]
from emu import *
import chests,foes
e=Emu(ROOT/'build'/'rooms.sfc',ROOT/'work'/'seed08.srm');e.field();w=e.w;b=e.save();bad=[];n=0
gold=lambda:int.from_bytes(bytes(w[0x2c53:0x2c56]),'little');bag=lambda i:sum(w[0x2500+k] for k in range(256) if w[0x2400+k]==i)
for r in [int(a) for a in sys.argv[1:]] or range(532,669):
    if r in(588,590):continue
    for k,(x,y,lo,hi) in chests.ds_chests(r):
        n+=1;v=lo|hi<<8;done=''
        for dx,dy,face in ((0,1,'UP'),(0,-1,'DOWN'),(-1,0,'RIGHT'),(1,0,'LEFT'),(0,2,'UP')):          # stand beside it and face it
            e.load(b);w[0x10111]|=8                                                  # 576: the guard's scene has been seen (7F0111 bit 3), as in play
            e.warp(r,x+dx,y+dy,170)
            if e.room()!=0x1c0:continue
            if (w[0x1803],w[0x1883])!=(x+dx,y+dy) or k==318:                       # the room's script moved the party (576) or a fight begins (598)
                fought=0
                for _ in range(160):
                    if w[0x1803]|w[0x1883]==0:fought=1
                    elif fought:break                                                 # back on the map
                    if 0<(w[0x5e30]|w[0x5e31]<<8)<=999 and w[0xaf0d]!=0xff:            # win it
                        for q in range(8):
                            if w[0xaf0d+q]!=0xff and w[0x5fb0+0x80*q]|w[0x5fb1+0x80*q]:w[0x5fb0+0x80*q]=1;w[0x5fb1+0x80*q]=0
                        for q in range(3):w[0x5e30+0x80*q:0x5e34+0x80*q]=(999).to_bytes(2,'little')*2
                    e.tap('A',wait=26)
                for q in (1,2,3):w[0x1801+2*q]=x+dx;w[0x1881+2*q]=y+dy;w[0x1800+2*q]=w[0x1880+2*q]=0x80
                e.run(20)
            g=gold();q=w[0x101b0]|w[0x101b1]<<8;i=None if v&0x8000 else foes.item(v);h=bag(i) if i else 0;s=bytes(w[0x10001:0x10030])
            def got():
                if v&0x8000:return gold()-g==2*(v&0x7fff)
                if i:return bag(i)==h+1
                return (w[0x101b0]|w[0x101b1]<<8)&~q==1<<(v-0x5019)
            e.run(3,face);e.tap('A',wait=40)
            if got():
                first=(gold(),bag(i) if i else 0);e.keep();e.tap('A',wait=40);e.run(3,face);e.tap('A',wait=40);e.tap('A',wait=20);done='PASS' if (gold(),bag(i) if i else 0)==first and bytes(w[0x10001:0x10030])!=s else 'AGAIN';break
        if done!='PASS':bad.append((r,k,hex(v),done or 'nothing'))
print('chests',n,'opened right',n-len(bad),'problems',bad);e.sheet=e.__dict__.get('sheet',[])[:24];e.contact('chests',8);sys.exit(bool(bad))
