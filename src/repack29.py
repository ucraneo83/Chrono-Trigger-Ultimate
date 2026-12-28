"""Packs all pictures of the Extras for zpack.asm. The sources (*.romdata, league21.bin) hold them in the older format of lz09.py."""
from lz09 import decode,u
import zpack,zlib,random,os
split=lambda r:r[:256]+r[256::2]+r[257::2]                       # page layout: colours, then the low and the high bytes of the tile map
def choose(pages):
    """the page layout that helps the others most (sample, always the same one)"""
    q=random.Random(1);sample=q.sample(pages,min(150,len(pages)));best=(1e9,b'')
    def cost(d,r):c=zlib.compressobj(9,zlib.DEFLATED,-15,9,zdict=d);return len(c.compress(r)+c.flush())
    for d in q.sample(pages,min(60,len(pages))):best=min(best,(sum(cost(d,r) for r in sample),d))
    return best[1]
def repack(flat,blobs):
    """({old block: new block}, dictionary). Changes the pages of flat that stored a picture unpacked: the older packer lost those."""
    page=lambda k:k<0x1710 or k>=0x1800
    raw={}
    for k,v in flat.items():
        if page(k) and v[0][1]&0x80:                              # sent to the screen as it is: 1805-180C, the menu of the Extras
            n=int.from_bytes(v[0][:2],'little')&0x7fff;assert len(v[1])==n
            blobs.discard(v[0]);head=u(n)+v[0][2:];blobs.add(head);raw[v[1]]=v[1];flat[k]=[head,v[1]]
    heads={v[0] for k,v in flat.items() if page(k)}
    pages={b:split(decode(b[6:])) for b in blobs if b in heads};assert {len(r) for r in pages.values()}=={2304}
    rest={b:raw.get(b) or decode(b) for b in blobs if b not in heads}
    dictionary=choose(sorted(set(pages.values())));out={}
    node,cache=os.environ.get('CT_NODE','node'),os.environ.get('CT_CACHE')
    for group,d in ((pages,dictionary),(rest,b'')):
        K=sorted(b for b in group if group[b])
        for b,z in zip(K,zpack.pack([group[b] for b in K],node,cache,d)):
            assert zpack.unpack(z,0,d)==(group[b],len(z));out[b]=(b[:6] if group is pages else b'')+z
    for b in rest:
        if not rest[b]:out[b]=b'\0'                              # text pages have no picture; the pointer is not used
    assert set(out)==blobs
    print('pictures packed from',sum(map(len,blobs)),'to',sum(map(len,set(out.values())))+len(dictionary));return out,dictionary
