"""Every page of the Extras in the finished ROM: a layout that can be read, a picture as long as its page says, no page over another"""
import sys;from pathlib import Path;R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'src'/'dsport'),str(R/'src')]
import pages,zpack,zlib
r=(R/'build'/'rooms.sfc').read_bytes();D=bytes(r[pages.DICT:pages.DICT+pages.DICTLEN]);use=[];bad=[];n=0
for k in range(0x1100,0x18ff):
    p=0x410000+6*(k-0x1100)
    if r[p:p+6]==b'\xff'*6:continue
    n+=1
    try:
        q=pages.Page(r,k);a=pages.f(q.at);use.append((a,q.end,k,'l'));size=(q.head[0]|q.head[1]<<8)&0x7fff
        if size:
            g,e=zpack.unpack(r,pages.f(q.image));use.append((pages.f(q.image),e,k,'i'))
            if len(g)!=size:bad.append((hex(k),'picture',len(g),size))
    except Exception as x:bad.append((hex(k),repr(x)[:60]))
S=sorted(set((a,e) for a,e,_,_ in use));over=[(hex(a),hex(b)) for (a,b),(c,d) in zip(S,S[1:]) if c<b]
print('PASS' if not(bad or over) else 'FAIL','ROM %08X'%zlib.crc32(r),'pages',n,'bad',len(bad),bad[:6],'over each other',over[:5]);sys.exit(bool(bad or over))
