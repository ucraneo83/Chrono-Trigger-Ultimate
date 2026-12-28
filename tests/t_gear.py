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
sys.exit(bad)
