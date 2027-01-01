from ex09 import *
from lz09 import *
def font9():return Path('font11.bin').read_bytes()
import pickle
from hashlib import sha256
r=wrap(Path('Base36.sfc').read_bytes())
r[0xffd8]=r[0x40ffd8]=7
def plain(d):
 """the older format of lz09.py without any copies: repack29 packs everything anew"""
 return b''.join(bytes([len(d[i:i+127])])+d[i:i+127] for i in range(0,len(d),127))+b'\0'
# the pages of the Extras: six bytes and the layout, the picture (src/dsport/galleries.py)
flat={k:[a[:6]+plain(a[6:]),plain(g)] for k,(a,g) in pickle.loads(Path('pages.pickle').read_bytes()).items()}
assert sorted(k for k in flat if k<0x1710)==list(range(0x1100,0x1710))
blobs=set()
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
for pg,items in sorted(flat.items()):
 pos=0x410000+6*(pg-0x1100)
 for blob in items:r[pos:pos+3]=offsets[blob];pos+=3
r[0x416800:0x417800]=font9()
if Path('music09.py').exists():
 from music09 import install
 def place(n):
  bank=min((k for k in free if free[k]>=n),key=free.get);dest=((bank+1)<<16)-free[bank]-(32768 if bank==0x7d else 0);free[bank]-=n;print('song at',hex(dest),n);return dest
 install(r,place)
bg=Path('back11.bin').read_bytes()
assert len(bg)==0x3800 and all(x==255 for x in r[0x41c800:0x420000])
r[0x41c800:0x420000]=bg
journal=Path('journal27.bin').read_bytes()
assert len(journal)<=32768 and all(v==255 for v in r[0x7d8000:0x7e0000])
r[0x7d8000:0x7d8000+len(journal)]=journal
assert len(journal)<=0x3500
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


