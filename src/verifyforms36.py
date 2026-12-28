from pathlib import Path
import zpack
decode=lambda z:zpack.unpack(z)[0]
from hashlib import sha256
rom=Path('Native36.sfc').read_bytes()
def asset(entry,size):
 base=int.from_bytes(rom[entry:entry+3],'little')
 assert 0x420000<=base<0x7d8000
 chunk=decode(rom[base:min((base|65535)+1,0x7d8000)])
 assert len(chunk)==size
 return chunk
keys=set();variants=set()
for line in Path('forms22.tsv').read_text('utf8').splitlines():
 i,name,era,title,minimum,element,aff,rare,techs=line.split('\t')
 i=int(i);era=int(era);element=int(element);minimum=int(minimum)
 addr=0x7db500+16*i
 data=rom[addr:addr+9]
 branch=data[1]
 assert data[0]==era and data[2]==element and data[3]==minimum
 assert (branch>=15)==bool(int(rare))
 assert rom[0x7db500+16*data[4]+5]==i and rom[0x7db500+16*data[5]+4]==i
 sheet=asset(0x7dbc00+6*i,4128)
 assert any(sheet[:4096]) and any(sheet[4096:])
 asset(0x7dbc03+6*i,1920)
 for e in (range(4) if element==4 else [element]):
  assert rom[0x7db920+4*branch+e]==i
  for progress in range(minimum,14):
   code=(progress-2)*21+branch
   assert 0<=code<252 and (code,e) not in keys
   keys.add((code,e))
   q,s=divmod(code,21)
   assert q+2==progress and rom[0x7db920+4*s+e]==i
  v=data[8]+(e if element==4 else 0)
  assert v not in variants
  variants.add(v)
  ptr=0x7d0000+int.from_bytes(rom[0x7dba00+v*2:0x7dba02+v*2],'little')
  for j,n in enumerate([1920,960]+[1024]*32+[512]):asset(ptr+3*j,n)
assert len(keys)==750 and variants==set(range(78))
print('51 sheets, 78 skill variants and',len(keys),'distinct manual save combinations PASS')
print(sha256(rom).hexdigest())
