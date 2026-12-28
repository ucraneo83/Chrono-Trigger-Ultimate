"""Room layouts. Both games: 6 header bytes, 2 or 3 layers of tile numbers, then 3 property bytes per cell, run-length packed."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from roms import *
def smap(n):return unlz(int.from_bytes(SNES[0x361e00+3*n:0x361e03+3*n],'little')&0x3fffff)
def dmap(n):return ds(f'PS_BIN/MapTable/MapTable_{n:04d}.dat')
def decode(z):
    size=lambda h:(16*((h&3)+1),16*(((h>>2)&3)+1))
    dims=[size(z[0]),size(z[0]>>4)]
    if z[1]&128:dims.append(size(z[1]))
    p=6;layers=[]
    for w,h in dims:layers.append(z[p:p+w*h]);p+=w*h
    cells=[]
    while p<len(z) and len(cells)<len(layers[0]):
        v=z[p:p+3];p+=3;n=1
        if v[0]&128:v=bytes([v[0]&127])+v[1:];n=z[p] or 256;p+=1
        cells.extend([v]*n)
    return z[:6],dims,layers,cells
def encode(head,layers,cells):
    out=bytearray(head+b''.join(layers));i=0
    while i<len(cells):
        n=1
        while n<256 and i+n<len(cells) and cells[i+n]==cells[i]:n+=1
        out+=cells[i] if n==1 else bytes([cells[i][0]|128])+cells[i][1:]+bytes([n&255]);i+=n
    return bytes(out)
if __name__=='__main__':
    import collections
    seen=set();tot=collections.Counter();worst=[];prop=collections.Counter();hd=collections.Counter();tiles=collections.Counter()
    for r in ROOMS:
        n=word(0x360004+14*r)
        if n in seen:continue
        seen.add(n);a,b=decode(smap(n)),decode(dmap(n));tot['maps']+=1
        if a[1]!=b[1]:tot['size differs']+=1;continue
        if a[0]!=b[0]:hd[tuple((i,x,y) for i,(x,y) in enumerate(zip(a[0],b[0])) if x!=y)]+=1
        c=sum(x!=y for l,m in zip(a[2],b[2]) for x,y in zip(l,m));t=sum(map(len,a[2]));tot['tiles']+=t;tot['tiles differ']+=c;tot['maps with equal tiles']+=c==0
        k=sum(x!=y for x,y in zip(a[3],b[3]));tot['cells']+=len(a[3]);tot['cells differ']+=k;tot['maps with equal properties']+=k==0;tot['short']+=len(a[3])!=len(a[2][0]) or len(b[3])!=len(b[2][0])
        for x,y in zip(a[3],b[3]):
            for i in range(3):
                if x[i]!=y[i]:prop[i,x[i]^y[i]]+=1
        if c:worst.append((c,n,t,r))
        if encode(*b[:1],b[2],b[3])!=dmap(n):tot['round trip fails']+=1
    print(dict(tot));print('header changes',hd.most_common(5));print('property byte: changed bits',[(f'byte {i} xor {v:02X}',n) for (i,v),n in prop.most_common(12)]);print('most changed maps (tiles, map, of, room)',sorted(worst,reverse=True)[:10],'maps with any tile change',len(worst))
