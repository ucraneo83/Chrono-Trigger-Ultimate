"""DS rooms with SNES tile numbers.
Square renumbered some tiles for the DS and changed its tile tables to match, so a DS number can be blank or wrong
in the SNES table. Where a DS room copies a room both games have, the SNES original gives the right number for that
spot. Elsewhere a number is translated when the shared rooms show, for the same tile set, what it stands for."""
import sys,collections
from functools import lru_cache
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from maps import *
def tileset(room):return SNES[0x360001+14*room]
@lru_cache(None)
def shared():
    """[(room, tile set, dims, SNES layers, DS layers, SNES cells, DS cells)] once per map and tile set"""
    out=[];seen=set()
    for r in ROOMS:
        if r>=0x1f0:continue
        n=word(0x360004+14*r)
        if (n,tileset(r)) in seen:continue
        seen.add((n,tileset(r)));_,d,a,c=decode(smap(n));_,e,b,k=decode(dmap(int.from_bytes(ds_room(r)[8:10],'little')))
        if d==e and len(c)==len(k)==len(a[0]):out.append((r,tileset(r),d,a,b,c,k))
    return out
@lru_cache(None)
def dictionary():
    """(tile set, layer, DS number) -> Counter of the SNES numbers found in the same spots"""
    t=collections.defaultdict(collections.Counter)
    for r,s,d,a,b,c,k in shared():
        for i,(x,y) in enumerate(zip(a,b)):
            for p,q in zip(x,y):t[s,i,q][p]+=1
    return t
@lru_cache(None)
def headers():
    """DS effect bytes (4, 5) -> the SNES pair, from the shared maps; and the third-layer numbers the SNES maps use per set"""
    t=collections.defaultdict(collections.Counter);l3=collections.defaultdict(set);known=set()
    for q in ROOMS:
        if q>=0x1f0:continue
        a=decode(smap(word(0x360004+14*q)));b=dmap(int.from_bytes(ds_room(q)[8:10],'little'));t[b[4:6]][a[0][4:6]]+=1;known.add(a[0][4:6])
        if len(a[2])>2:l3[SNES[0x360002+14*q]]|=set(a[2][2])
    return {k:v.most_common(1)[0][0] for k,v in t.items() if k not in known or v[k]*2<sum(v.values())},l3
def restore(room):
    """(map bytes for the SNES, report)"""
    d=ds_room(room);s=d[10];head,dims,L,C=decode(dmap(int.from_bytes(d[8:10],'little')));best=(0,)
    for q in shared():
        if q[1]==s and q[2]==dims:
            k=sum(x==y for l,m in zip(L,q[4]) for x,y in zip(l,m))/sum(map(len,L))
            if k>best[0]:best=(k,q)
    base=best[1] if best[0]>=.5 else None;T=dictionary();out=[];rep=collections.Counter(cells=sum(map(len,L)))
    for i,l in enumerate(L):
        o=bytearray(l)
        for p,v in enumerate(l):
            if base and base[4][i][p]==v:
                o[p]=base[3][i][p];rep['from the original']+=1;continue
            c=T.get((s,i,v))
            if not c:rep['number never seen in shared rooms']+=1;continue
            n,k=c.most_common(1)[0]
            if c[v]:rep['same number']+=1                    # keeps its meaning somewhere: a differing spot is a hidden or edited cell
            else:
                o[p]=n;rep['translated']+=1
                if k*3<2*sum(c.values()):rep['translated, not certain']+=1
        out.append(bytes(o))
    cells=[base[5][p] if base and p<len(base[6]) and base[6][p]==v else v for p,v in enumerate(C)]
    H,l3=headers();h=bytearray(head)
    if base and head==dmap(int.from_bytes(ds_room(base[0])[8:10],'little'))[:6]:h=bytearray(smap(word(0x360004+14*base[0]))[:6])
    else:
        if bytes(h[4:6]) in H:h[4:6]=H[bytes(h[4:6])]
        h[1]&=0xDF                                             # DS only: its own haze layer
    if len(out)>2:                                            # numbers the SNES set does not have: the DS's new haze tiles
        ok=l3[d[4]];n=sum(v not in ok for v in out[2]) if d[4]!=0xff else 0
        if n:out[2]=bytes(v if v in ok else 0 for v in out[2]);rep['third layer left empty']=n
    # B4 44: third layer on the main screen, blended over the scene. On the SNES the picture is black wherever that layer is empty; the
    # original uses it only with a full layer. The DS uses it for any haze (as it does B4 04, 4B 13 on the SNES): 4B 53 is the same look.
    if len(out)>2 and bytes(h[4:6])==b'\xb4\x44' and 0 in out[2]:h[4:6]=b'\x4b\x53';rep['haze over the scene']=1
    if bytes(h[4:6])==b'\x6b\x02':h[4]=0x4b                    # layer 2 with the haze: the DS cannot blend a layer with itself, the SNES would double its brightness (532, 536)
    return encode(bytes(h),out,cells),dict(rep,copy_of=f'{base[0]:X}' if base else None,alike=round(best[0],3))
if __name__=='__main__':
    ready=[int(x) for x in sys.argv[1:]] or range(512,669)
    tot=collections.Counter();copies=0;seen=set()
    for r in ready:
        m=int.from_bytes(ds_room(r)[8:10],'little')
        if m in seen:continue
        seen.add(m);z,p=restore(r);copies+=p['copy_of'] is not None
        for k,v in p.items():
            if isinstance(v,int):tot[k]+=v
        if len(sys.argv)>1:print(r,p)
    print('maps',len(seen),'copies of a shared room',copies,dict(tot))
