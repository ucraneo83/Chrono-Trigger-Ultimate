from pathlib import Path
import struct,collections
s=Path('Chrono Trigger (USA).sfc').read_bytes()
def word(p):return int.from_bytes(s[p:p+2],'little')
def lz(a):
 end=a+2+word(a)
 shift=11 if s[end]&192 else 12
 p=a+2;out=bytearray()
 while p<end:
  m=s[p];p+=1
  for j in range(8):
   if m>>j&1:
    z=word(p);p+=2;off=z&((1<<shift)-1)
    for i in range((z>>shift)+3):out.append(out[-off])
   else:
    out.append(s[p]);p+=1
  if p==end and s[p]&63:
   end=a+word(p+1);p+=3
   m=s[p];p+=1
   for j in range(8):
    if p>=end:break
    if m>>j&1:
     z=word(p);p+=2;off=z&((1<<shift)-1)
     for i in range((z>>shift)+3):out.append(out[-off])
    else:out.append(s[p]);p+=1
 return bytes(out)
def event(id):
 p=0x3cf9f0+3*word(0x360008+14*id)
 return lz(int.from_bytes(s[p:p+3],'little')&0x3fffff)
if __name__=='__main__':
 a=collections.defaultdict(list)
 for i in range(0x1f0):
  if 0x1c0<=i<0x1d0:continue
  z=event(i)
  for p in range(32*z[0]+1,len(z)-1):
   if z[p]==90:a[z[p+1]].append((i,p,z[p-4:p+6]))
 for k,v in sorted(a.items()):
  if k>=0x40 and k<0xe0:print('%02x'%k,' '.join('%03x:%04x'%(i,p) for i,p,b in v[:10]))



