"""New equipment and food: price, who can wear it and power, as the running menu has them, against the DS's tables."""
import sys;from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'tests'),str(R/'src'/'dsport')]
from emu import *
import foes,names
A=foes.A;I=names.items()[0]
# type: (table with price and wearers, stride, offset of record 0, price at, wearers at), (table with power, stride)
T={0:((0x60aab-3,8),(3-1,5-1),(0x6087c,5)),1:((0x606ee-2,8),(2,4),(0x5fd74,3)),2:((0x60452-2,8),(2,4),(0x5fcfc,3)),3:((0x6058c-4,6),(2,4),(0x60026-2,4))}
e=Emu(ROOT/'build'/'rooms.sfc',ROOT/'work'/'seed08.srm');e.field();w=e.w;e.tap('X',wait=80);bad=0
for v,n in sorted(foes.NEW_ITEMS.items()):
    t,k=v>>12,v&0xfff
    if t>3:continue
    (a,s),(p,m),(b,q)=T[t];r=A[a+s*k:a+s*k+s];g=A[b+q*k:b+q*k+q];price=r[p]|r[p+1]<<8;have=w[0x7800+2*n]|w[0x7801+2*n]<<8
    x=[]
    if price!=have:x.append(f'price {have} DS {price}')
    if r[m]!=w[0x7a00+n]:x.append(f'wearers {w[0x7a00+n]:02X} DS {r[m]:02X}')
    if t<3 and g[0]!=w[0x7c00+n]:x.append(f'power {w[0x7c00+n]} DS {g[0]}')
    bad+=bool(x);print('FAIL' if x else 'PASS',f'{n:02X} {I[n]}',f'price {have} wearers {w[0x7a00+n]:02X} power {w[0x7c00+n]}',x or '',flush=True)
# ---- every byte of the records: first (power, critical rate, effect), second (price, wearers, boost), accessories, food, the table of boosts
from roms import SNES
N=(ROOT/'build'/'rooms.sfc').read_bytes();x=[]
FIRST={0:(0x6087c,5,0xc0262,90,0),1:(0x5fd74,3,0xc047e,33,90),2:(0x5fcfc,3,0xc04e1,25,123)};SEC={0:0x60aab-3,1:0x606ee-2,2:0x60452-2}
sec=lambda n:(0xc06a4+6*n) if n<0xe8 else 0xc4640+6*(n-0xe8)
for t,(a,s,o,c,b) in FIRST.items():assert A[a:a+s*c]==SNES[o:o+s*c] and all(A[SEC[t]+8*k+2:SEC[t]+8*k+7]==SNES[sec(b+k)+1:sec(b+k)+6] for k in range(1,c)),t          # the original's own pieces are the DS's: so the tables are the right ones
place={0x1d:0xc44b0,0x1e:0xc44b3,0x2c:0xc44b6,0x2d:0xc44b9,0x5a:0xc047e}                                             # records of their own (gear18.asm)
for v,n in sorted(foes.NEW_ITEMS.items()):
    t,k=v>>12,v&0xfff
    if t in FIRST:
        a,s,o,c,b=FIRST[t];d=A[a+s*k:a+s*k+s];g=N[(p:=place.get(n,0xc4670+3*(n-0xe8) if n>=0xe8 else o+s*n)):p+s]
        if d!=g and n not in(0x2b,0xe9):x.append(f'{I[n]}: first record {g.hex()} DS {d.hex()}')                                  # the effects 3A and 39 (Spellslinger, Regal Gown) are not in the SNES's table: code (gear.asm)
        if N[sec(n)+1:sec(n)+6]!=A[SEC[t]+8*k+2:SEC[t]+8*k+7]:x.append(f'{I[n]}: second record')
    elif t==3:
        d=A[0x60024+4*k:0x60028+4*k];q={0x7b:0xf2,0xbc:0xf3}.get(n,n+2 if n>=0xf2 else n);g=N[0xc052c+4*(n-0x94):][:4] if n==0x94 else N[0xc4518+4*(q-0xee):][:4]
        if d!=g:x.append(f'{I[n]}: record {g.hex()} DS {d.hex()}')
    elif t==4 and N[0x24b300+4*(n-0xbc):][:4]!=A[0x5feb0+4*k:][:4]:x.append(f'{I[n]}: what it gives')
x+=[f'{I[n]}: sounds' for a,b in foes.weapon_sounds() for n in foes.NEW_ITEMS.values() if a in(0xd6d4c+n,0xd6dac+n) and N[a]!=b]
if N[0xc4600:0xc463a]!=A[0x5fb94:0x5fbce]:x.append('the table of stat boosts')
bad+=len(x);print('FAIL' if x else 'PASS',f'{len(foes.NEW_ITEMS)} new things: every byte of their records',x);sys.exit(bad)
