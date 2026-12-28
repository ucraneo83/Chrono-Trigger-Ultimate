from ex09 import *
from lz09 import *
def font9():return Path('font11.bin').read_bytes()
import pickle
from hashlib import sha256
r=wrap(Path('Base36.sfc').read_bytes())
r[0xffd8]=r[0x40ffd8]=7
flat={}
for name in ('main','monsters','other','plans','arena'):
 flat.update(pickle.loads(Path(name+('16' if name=='arena' else '11')+'.romdata').read_bytes()))
assert sorted(k for k in flat if k<0x1710)==list(range(0x1100,0x1710))
flat.update(pickle.loads(Path('front11.romdata').read_bytes()))
metadata,forms,training=pickle.loads(Path('forms22.romdata').read_bytes())
flat.update(training)
blobs=set(b for l in forms.values() for b in l)
league=Path('league21.bin').read_bytes()
pool=[];p=220
for j in range(55*3):
 size=int.from_bytes(league[p:p+2],'little')
 blob=league[p+2:p+2+size]
 assert len(decode(blob))==(4128 if j%3!=2 else 3264)
 blobs.add(blob);pool.append(blob);p+=2+size
for i in range(16):
 size=int.from_bytes(league[p:p+2],'little')
 blob=league[p+2:p+2+size];p+=2+size
 assert len(decode(blob))==4128
 blobs.add(blob);flat[0x17b0+i]=[blob]
assert p==len(league)
# Remove redundant opponent-only sheets. League21 loads these via the rival pointers.
for i in range(8):flat[0x17c0+i]=flat[0x17b0]
blobs.update(b for l in flat.values() for b in l)
from repack29 import repack
mapping,dictionary=repack(flat,blobs)
blobs=set(mapping.values())
free={i:65536 for i in range(0x42,0x7e)};offsets={}
free[0x7d]=32768
free[0x7c]=0
free[0x42]-=len(dictionary);r[0x420000:0x420000+len(dictionary)]=dictionary      # zpack.asm
for blob in sorted(blobs,key=lambda b:(-len(b),b)):
 n=len(blob)
 assert any(v>=n for v in free.values()),(sum(map(len,blobs)),sum(free.values()))
 bank=min((k for k in free if free[k]>=n),key=free.get)
 dest=((bank+1)<<16)-free[bank]-(32768 if bank==0x7d else 0);free[bank]-=n
 r[dest:dest+n]=blob;offsets[blob]=dest.to_bytes(3,'little')
offsets={k:offsets[v] for k,v in mapping.items()}
print('Unique',len(blobs),sum(map(len,blobs)),'free',sum(free.values()))
arena=0x413200;reserve=0x417800
for pg,items in sorted(flat.items()):
 if pg<0x1710 or pg>=0x1800:
  pos=0x410000+6*(pg-0x1100)
 else:
  a=0x413000+(pg&255)*2
  if 0x17f0<=pg<=0x17ff:
   pos=(0x412480 if pg<0x17f8 else 0x412b00)+(pg&7)*99
   assert len(items)==33 and all(v==255 for v in r[pos:pos+99])
  elif 0x17dc<=pg<=0x17ef:
   pos=reserve;reserve+=len(items)*3
  else:
   pos=arena;arena+=len(items)*3
  r[a:a+2]=u(pos&65535)
 for blob in items:r[pos:pos+3]=offsets[blob];pos+=3
assert arena<=0x416800 and reserve<=0x418000
ptrs=b''.join(offsets[k] for k in pool)
assert len(ptrs)==495 and set(r[0x4127a0:0x4127a0+len(ptrs)])=={255}
r[0x4127a0:0x4127a0+len(ptrs)]=ptrs
r[0x416800:0x417800]=font9()
if Path('music09.py').exists():
 from music09 import install
 install(r)
bg=Path('back11.bin').read_bytes()
assert len(bg)==0x3800 and all(x==255 for x in r[0x41c800:0x420000])
r[0x41c800:0x420000]=bg
journal=Path('journal27.bin').read_bytes()
assert len(journal)<=32768 and all(v==255 for v in r[0x7d8000:0x7e0000])
r[0x7d8000:0x7d8000+len(journal)]=journal
assert len(journal)<=0x3500 and len(metadata)==0x900
r[0x7db500:0x7dbe00]=metadata
for at,items in forms.items():
 q=b''.join(offsets[b] for b in items)
 assert (0x7dbc00<=at<0x7dbe00 and set(r[at:at+len(q)])=={0}) or (0x7dc000<=at<0x7e0000 and set(r[at:at+len(q)])=={255})
 r[at:at+len(q)]=q
assert 0x7d8000+len(journal)<=0x7db500 and len(r)==8388608
from grid33 import install
install(r)
Path('Native36.sfc').write_bytes(r)
assert all(v==255 for v in r[0x419b00:0x41a000])
import subprocess
subprocess.run(['asar/asar.exe','zpack.asm','Native36.sfc'],check=True)
r=bytearray(Path('Native36.sfc').read_bytes())
finish(r)
Path('Native36.sfc').write_bytes(r)
print(sha256(r).hexdigest())


