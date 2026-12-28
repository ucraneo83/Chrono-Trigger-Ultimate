"""Treasure chests. DS (overlay 4): first chest per room at $1F424, records of four bytes (x, y, contents) at $1FE9C, contents = item (type in the
top nibble) or, with bit 15, gold (bits 0-14). SNES: pointers per room at F5F000, records from F5F402, contents = item or $8000 + gold."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from roms import *;from chips import _ov4
import foes
def ds_chests(room):
    z=_ov4();w=lambda i:z[0x1f424+2*i]|z[0x1f425+2*i]<<8;return [(k,z[0x1fe9c+4*k:0x1fea0+4*k]) for k in range(w(room),w(room+1))]
def snes_chests(room):
    a,b=word(0x35f000+2*room),word(0x35f002+2*room);return [((p-0xf402)//4,SNES[0x350000+p:0x350004+p]) for p in range(a,b,4)]
GAP=range(296,312)       # these chest numbers' "opened" bits would fall on 7F0026-27, which v0.36's Arena uses
QUEST={0x5023:0xF9,0x5020:0xFA}      # Rusted Blade, Steel Ingot: marks for quest.asm (ChestItem), not item numbers
def build(rooms):
    """(records, numbered on from the original's 249 but kept in our bank (quest.asm), pointers per DS room (start, end), how many)"""
    out=bytearray();ptr={};k=249;n=0
    for r in range(532,669):
        c=[y for _,y in ds_chests(r)] if r in rooms else []
        if c and k<GAP.stop and k+len(c)>GAP.start:
            while k<GAP.stop:out+=bytes(4);k+=1                 # a room's chests must stand together: jump over the gap
        a=k
        for x,y,lo,hi in c:
            v=lo|hi<<8
            if not v&0x8000:v=QUEST.get(v) or foes.item(v);assert v is not None
            out+=bytes([x,y])+v.to_bytes(2,'little');k+=1;n+=1
        ptr[r]=(0xf402+4*a,0xf402+4*k)
    assert 1+(k-1)//8<0x2f;return bytes(out),ptr,n
if __name__=='__main__':
    N=foes.msgs('item');base={0:0,1:111,2:161,3:200,4:259,5:302};nm=lambda v:f'{(v&0x7fff)} G' if v&0x8000 else N[base[v>>12]+(v&0xfff)].replace('{3e}','')
    same=diff=0
    for r in range(0x1c0):
        a,b=snes_chests(r),ds_chests(r)
        for (i,x),(j,y) in zip(a,b):
            v,q=x[2]|x[3]<<8,y[2]|y[3]<<8;s=(v if v&0x8000 else foes.item(q)==v&0xff) if not q&0x8000 else (v==q)
            if q&0x8000 and v==q or not q&0x8000 and not v&0x8000 and foes.item(q)==(v&0xff):same+=1
            else:diff+=1;print(f'{r:X} chest {i}: SNES {x.hex()} DS {y.hex()} {nm(q)}',end=' ; ')
        if len(a)!=len(b):print(f'room {r:X} count {len(a)} -> {len(b)}',end=' ; ')
    print('\nshared chests the same',same,'different',diff);n=0;top=0
    for r in range(532,669):
        c=ds_chests(r);n+=len(c);top=max([top]+[k for k,_ in c])
        if c:print(r,[(k,y[0],y[1],nm(y[2]|y[3]<<8),None if y[3]&0x80 else foes.item(y[2]|y[3]<<8)) for k,y in c],end=' ; ')
    print('\nnew chests',n,'highest number',top)
