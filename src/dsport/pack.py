"""Packer for the SNES game's own format (events, maps). Lazy matching with hash chains; every block is unpacked again to check it."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from roms import unlz
def _pack(raw,shift):
    top=(1<<16-shift)-1+3;far=(1<<shift)-1;n=len(raw);chain={};z=bytearray();i=0
    def best(i):
        l=2;d=0
        if i+3>n:return l,d
        for p in reversed(chain.get(raw[i:i+3],())):
            if i-p>far:break
            m=3;lim=min(top,n-i)
            while m<lim and raw[p+m]==raw[i+m]:m+=1
            if m>l:
                l=m;d=i-p
                if m==lim:break
        return l,d
    def note(i):
        if i+3<=n:
            q=chain.setdefault(raw[i:i+3],[]);q.append(i)
            if len(q)>96:del q[:32]
    while i<n:
        start=len(z);z.append(0)
        for bit in range(8):
            if i>=n:z.append(0);continue                 # padding after the end is harmless: the reader stops at the block size
            l,d=best(i)
            if d and i+1<n:
                note(i);l2,_=best(i+1)
                if l2>l+1:d=0                            # one literal now gives a longer match next
                k=1
            else:k=0
            if d:
                z[start]|=1<<bit;z+=((l-3)<<shift|d).to_bytes(2,'little')
                for j in range(i+k,i+l):note(j)
                i+=l
            else:
                z.append(raw[i])
                if not k:note(i)
                i+=1
    return len(z).to_bytes(2,'little')+z+bytes([192 if shift==11 else 0])
def pack(raw):
    z=min((_pack(raw,s) for s in (11,12)),key=len);assert unlz(0,z+b'\0\0')[:len(raw)]==raw;return z
if __name__=='__main__':
    import time,zlib
    from maps import dmap,smap
    from roms import *
    t=time.time();a=b=c=0
    for n in (60,77,66):
        r=smap(n);z=pack(r);p=int.from_bytes(SNES[0x361e00+3*n:0x361e03+3*n],'little')&0x3fffff;a+=len(r);b+=len(z);c+=word(p)+3
    print('raw',a,'ours',b,'original packer',c,round(time.time()-t,1),'s')
