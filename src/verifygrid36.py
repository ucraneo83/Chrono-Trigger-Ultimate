from pathlib import Path
import story
from grid33 import rooms,adapt,expand
from io import BytesIO
r=Path('Native36.sfc').read_bytes()
story.s=r
def word(i):return int.from_bytes(r[i:i+2],'little')
src=BytesIO(Path('rooms32.bin').read_bytes())
for j,(n,stage,record,camera,dx,dy) in enumerate(rooms):
 z=src.read(20);raw=src.read(int.from_bytes(src.read(2),'little'))
 assert int.from_bytes(z[8:10],'little')==n
 if stage:assert word(0x24b440+2*stage)==record
 loc=record+0x360000
 assert r[loc+10:loc+14]==bytes(camera)
 assert word(loc+4)==220+j
 q=0x361e00+3*word(loc+4)
 a=int.from_bytes(r[q:q+3],'little')
 obj=story.lz(a);expected=adapt(raw,n,dx,dy)
 assert obj.startswith(expected) and not any(obj[len(expected):])
 old,new=expand(raw),expand(obj[:len(expected)])
 if n in (564,570):
  for y in (12,13):
   for x in range(6,13):
    v=y*64+x
    assert new[v][0]==0 and obj[6+v]==0 and obj[4102+v]!=0,(n,x,y,new[v],obj[6+v],obj[4102+v])
 checked=0
 for y in range(camera[1],camera[3]+1):
  for x in range(camera[0],camera[2]+1):
   u=(y-dy)*64+x-dx;v=y*64+x
   if n in (564,570) and y>=12:u-=128
   if not (0<=x-dx<64 and 0<=y-dy<64):continue
   if n==536 and (x,y) in [(8,14),(9,14),(10,14),(9,15),(10,15)]:
    assert obj[4102+v]==29 and new[v]==bytes([0,0,1]);continue
   if n==536:
    if x>=14:
     assert obj[6+v] in (0xc2,0xb4) and obj[4102+v]==29 and new[v][0]==5
     continue
    if 11<=x<=13 and 2<=y<=7:
     assert new[v][0]==5 and obj[6+v] in (0xb0,0xc0,0xd0,0xdb,0xc2,0xb4)
     continue
    if (2<=y<10 and x<(3 if y<5 else 2) and (x,y)!=(0,9)) or (13<=y<=16 and x<5) or (x,y)==(0,12):
     assert obj[6+v]==0 and obj[4102+v]==21 and new[v][0]==6
     continue
    if x==5 and 13<=y<=16:
     assert obj[4102+v]==17 and new[v][0]==4
     continue
    if x in (2,3) and y in (6,7):
     assert obj[4102+v]==21
     continue
    if (x,y)==(9,11):
     assert obj[4102+v]==29 and new[v][0]==0
     continue
    if (x,y)==(3,15):
     assert obj[6+v]==0

     continue
   if n in (569,572) and y>=14:
    assert obj[6+v]==28 and new[v][1]==128
    if y==14 and 7<=x<=9:assert new[v][0]==1
    continue
   assert old[u]==new[v],(n,x,y)
   for layer in (6,4102,8198):assert raw[layer+u]==obj[layer+v],(n,x,y)
   checked+=1
 print('Map',n,'unchanged camera cells across three layers + collision properties',checked,hex(a))
assert not src.read()
assert word(0x24b49e)==0x207a
assert word(0x24b4be)>word(0x24b4bc)
print('PASS')
