"""The DS's names of items, techs and enemies in full, for names.asm: letters (narrow.py), pointers and strings in one block.
A string: length (bit 7: drawn with the slim letters), then the game's letter codes; a tech's magic sign comes first."""
import sys,re
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
import foes,narrow
CELLS=11;LIMIT=8*CELLS+1                        # the last column is only shadow
ITEMLIMIT=82                                    # quantities and five-digit prices follow the item names at once
def slim(t,item):return narrow.width(t)>(ITEMLIMIT if item else LIMIT)
SLIM={'o':'.... .... .### ##.# ##.# ##.# ###.','e':'.... .... .### ##.# #### ##.. .###','a':'.... .... .### ##.# ##.# ##.# .###','n':'.... .... ###. ##.# ##.# ##.# ##.#',
      'h':'##.. ##.. ###. ##.# ##.# ##.# ##.#','d':'..## ..## .### #.## #.## #.## .###','u':'.... .... ##.# ##.# ##.# ##.# .###'}
narrow.G.update({'slim '+k:v for k,v in SLIM.items()})
def slim_width(t):return sum(2 if c==' ' else narrow.glyph('slim '+c if c in SLIM else c)[0] for c in t)
def clean(t):return re.sub(r'\{..\}','',t).strip()
def items():
    """SNES item number -> DS name; the quest items (no numbers of their own) apart"""
    N=foes.msgs('item');base={0:0,1:111,2:161,3:200,4:259,5:302};size={0:111,1:50,2:39,3:59,4:43,5:45};out={}
    for t in range(6):
        for k in range(size[t]):
            v=t<<12|k;n=foes.item(v)
            if n is None or base[t]+k>=len(N):continue
            q=clean(N[base[t]+k])
            if q and q not in('Dummy','DUMMY') and n not in out:out[n]=q
    return out,[clean(N[302+0x19+k]) for k in range(12)]
def enemies():
    """original numbers, and the numbers inside the DS rooms"""
    M=foes.msgs('monster');a={k:clean(M[k]) for k in range(252) if clean(M[k])};b=dict(a);b.update({n&0xff:clean(M[e]) for e,n in foes.numbers().items()});return a,b          # one without a name on the DS (259, the Dream Devourer's second part) gets none here, not the original's for that number
def build(rom,at):
    """(block for address at, asar defines)"""
    I,Q=items();T=[clean(t) for t in foes.msgs('tech')];A,B=enemies();bank=at&0xff0000;out=bytearray();D={'nb':bank};assert at&15==0
    letters=sorted(set(''.join([*I.values(),*Q,*T,*A.values(),*B.values()]))-{' '});G=letters+['slim '+c for c in SLIM];ix={c:i for i,c in enumerate(G)}
    D['font']=at
    for c in G:
        w,g=narrow.glyph(c);assert w<=8,c;out+=bytes(sum((g[y][x]&1)<<(7-x) for x in range(w)) for y in range(8))+bytes(sum((g[y][x]>>1)<<(7-x) for x in range(w)) for y in range(8))
    for lab,pick in (('gw',lambda c:narrow.glyph(c)[0]),('gi',lambda c:ix[c])):
        D[lab]=at+len(out)
        for s in (0,1):
            t=bytearray(96)
            for c in letters:t[foes.encode(c)[0]-0xa0]=pick('slim '+c if s and c in SLIM else c)
            out+=t
    tabs=[('itemptr',256,I),('questptr',12,dict(enumerate(Q))),('techptr',128,dict(enumerate(T))),('foeptr',256,A),('dsfoeptr',256,B)];spot={}
    for lab,n,_ in tabs:spot[lab]=len(out);D[lab]=at+len(out);out+=bytes(2*n)
    none=at+len(out);out+=b'\0';seen={};wide=[]
    for lab,n,t in tabs:
        for k in range(n):
            s=t.get(k,'');p=none
            if s:
                icon=bytes(rom[0xc15c4+11*k:0xc15c5+11*k]) if lab=='techptr' and rom[0xc15c4+11*k]!=0xff and rom[0xc15c4+11*k]<0x40 else b''
                item=lab in('itemptr','questptr');key=(icon,s,item)
                if key not in seen:
                    f=slim(s,item)
                    if f:wide.append((s,narrow.width(s),slim_width(s)));assert slim_width(s)<=LIMIT,wide[-1]
                    z=icon+foes.encode(s);seen[key]=at+len(out);out+=bytes([len(z)|(128 if f else 0)])+z
                p=seen[key]
            out[spot[lab]+2*k:spot[lab]+2*k+2]=(p&0xffff).to_bytes(2,'little')
    assert (at&0xffff)+len(out)<=0x10000;D['glyphs']=len(G);return bytes(out),D,wide,{'items':len(I),'techs':len(T),'enemies':len(set(A.values())|set(B.values()))}
if __name__=='__main__':
    R=open(Path(__file__).resolve().parents[2]/'build'/'tree'/'Native36.sfc','rb').read();z,D,w,n=build(R,0x720000);print(len(z),'bytes',n,'slim',w);I,_=items();print('items without a DS name',[f'{i:02X}' for i in range(1,0xf9) if i not in I])
