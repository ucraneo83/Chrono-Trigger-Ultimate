"""The Arena's battle animations against recordings of the DS itself (ds_moves.py): t_pitmoves.py [from to] [side]
In every picture of every different action: place of the attacker, number and places of the effects shown. One dot of rounding is allowed."""
import os,sys,json;from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'tests'),str(R/'src'/'dsport')]
from emu import *
from ds_moves import different
D=different();lo,hi=(int(sys.argv[1]),int(sys.argv[2])) if len(sys.argv)>2 else (0,len(D))
e=Emu(ROOT/'build'/'rooms.sfc',ROOT/'work'/'seed08.srm');w=e.w;e.field();u=lambda a:w[a]|w[a+1]<<8;s16=lambda a:u(a)-65536 if u(a)>32767 else u(a);s8=lambda v:v-256 if v>127 else v
w[0x1010b]=0;w[0x1010c]=1;w[0x1010e]=1;e.warp(667,0x10,0x0d,200);b=e.save();bad=[];n=0;far=0
FT,OB=0x6580,0x6100
for k,(f,a) in enumerate(D):
    if not lo<=k<hi:continue
    q=ROOT/'work'/'nds'/f'moves_{f}_{a}.json'
    if not q.exists():continue
    ds={}
    for t,x,y,fx in json.loads(q.read_text()):ds.setdefault(t,(x,y,fx))
    e.load(b);w[0x101b2]=f;w[0x1010d]=0;w[0x125]=6;w[0x117]|=0x40
    for i in range(1500):                                       # through the entrance
        e.run(1,*(('A',) if i%8<4 else ()))
        if u(FT+0x18)>4 and w[0x79]==0 and i>60:break
    w[FT+3]=15;w[FT+8+7]=255 if a>1 else 15;w[FT+8+4]=100 if a==1 else 0;w[FT+0x30+8+2]=0;w[FT+0x34]=100;w[FT+0x35]=20
    for o in (0,0x30):w[OB+o+0xc]=90;w[OB+o+0xd]=0;w[FT+o+0x1d]=0;w[FT+o+0x20]=0
    w[FT+0x16]=a-1 if a>1 else 8;w[FT+0x46]=8;w[FT+0x48]=w[FT+0x49]=0;L=u(FT+0x1a);w[FT+0x18]=L&255;w[FT+0x19]=L>>8;got={};on=False
    for i in range(700):
        e.run(1)
        if w[0x79] and w[0x52]==a and w[0x51]==0:
            on=True;t=u(0x5a);fxs=[]
            for o in range(9,24):
                p=OB+0x30*o
                if w[p]==1:fxs.append((s16(p+9)+s16(p+0x2a),s16(p+0xc)+s16(p+0x27)))
            got[t]=(s16(OB+9),s16(OB+0xc)+s16(OB+0x27),sorted(fxs))
            if os.environ.get('SLOTS') and abs(t-int(os.environ['SLOTS']))<3:print(t,[(o,w[OB+0x30*o+1],w[OB+0x30*o+0x17],u(OB+0x30*o+0x1e),s16(OB+0x30*o+9)) for o in range(9,24) if w[OB+0x30*o]])
        elif on:break
    # our picture t shows what the DS shows at one fixed distance in time; find it once per action
    last=max(ds)
    def wrong(t,d):
        """what differs in picture t: '' = nothing"""
        x,y,fx=ds[t];g=got.get(t+d)
        if g is None:return '' if t<5 or t>last-5 else 'no picture'
        r=('x ' if abs(g[0]-x)>1 else '')+('y ' if abs(g[1]-y)>1 else '')
        if len(g[2])!=len(fx):r+='number of effects '
        else:
            pair={}
            def place(i,seen):                                  # each of the DS's effects needs one of ours beside it
                for j,p in enumerate(g[2]):
                    if j not in seen and max(abs(p[0]-fx[i][0]),abs(p[1]-fx[i][1]))<=1:
                        seen.add(j)
                        if j not in pair or place(pair[j],seen):pair[j]=i;return True
                return False
            if not all(place(i,set()) for i in range(len(fx))):r+='effect place '
        return r
    cost=lambda d:sum(bool(wrong(t,d)) for t in ds)
    d=min(range(-3,4),key=lambda d:(cost(d),abs(d)));c=cost(d);n+=len(ds);far+=c
    if os.environ.get('SHOW'):print((f,a),'shift',d,' '.join(f'{t}:{ds[t][0]},{ds[t][1]}/'+(f'{got[t+d][0]},{got[t+d][1]}' if t+d in got else '-') for t in sorted(ds)),flush=True)
    if c>2:
        kinds={}
        for t in sorted(ds):
            if wrong(t,d):kinds.setdefault(wrong(t,d),[]).append(t)
        bad.append((f,a,c,len(ds)));print('differs',(f,a),c,'of',len(ds),'pictures, shift',d,{k_:(len(v),v[0],ds[v[0]],got.get(v[0]+d)) for k_,v in kinds.items()},flush=True)
print('PASS' if not bad else 'FAIL','actions',hi-lo,'pictures',n,'of them something more than one dot apart (two in a move are allowed)',far,'actions that differ',len(bad));sys.exit(bool(bad))
