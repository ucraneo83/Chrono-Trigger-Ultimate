import struct
def u(x):return struct.pack('<H',x)
# Literals [1,127], 0 terminator. Matches use 12-bit distance, 3..9 or 10+byte.
def compress(d):
 out=bytearray();p=q=0;n=len(d);last={}
 def literals(q,p):
  while p>q:
   size=min(127,p-q)
   out.append(size);out.extend(d[q:q+size]);q+=size
 while p+2<n:
  seq=d[p:p+3]
  found=last.get(seq,-5000)
  last[seq]=p
  if p-found>4095:p+=1;continue
  start=max(0,p-4095);length=2
  for j in range(4):
   m=3
   while m+8<=min(265,n-p) and d[found+m:found+m+8]==d[p+m:p+m+8]:m+=8
   while m<min(265,n-p) and d[found+m]==d[p+m]:m+=1
   if m>length:at=found;length=m
   if length>=64 or length>=n-p:break
   found=d.rfind(d[p:p+length+1],start,found+length)
   if found<0:break
  literals(q,p)
  off=p-at
  out.extend((128+(min(length,10)-3)*16+(off>>8),off&255))
  if length>=10:out.append(length-10)
  for j in range(p+1,p+length):
   last[d[j:j+3]]=j
  q=p=p+length
 literals(q,n);out.append(0)
 return bytes(out)
def decode(d):
 o=bytearray();i=0
 while d[i]:
  t=d[i];i+=1
  if t<128:o+=d[i:i+t];i+=t;continue
  k=(t&15)*256+d[i];i+=1;n=3+((t>>4)&7)
  if n==10:n+=d[i];i+=1
  for _ in range(n):o.append(o[-k])
 return bytes(o)
if __name__=='__main__':
 import time
 from size9 import *
 for d in [False,True]:
  vals=[]
  for i in list(records)[::5]:
   t=grid(picture(i,d).quantize(16));b=compress(t);assert decode(b)==t;vals.append(len(b))
  print(d,sum(vals)*5)
 for sz in (88,104,120):
  s=0
  for f in list(Path('maps').glob('*.png'))[::18]:
   a=Image.open(f).convert('RGB');a.thumbnail((sz,sz))
   b=Image.new('RGB',((a.width+7)//8*8,(a.height+7)//8*8));b.paste(a)
   s+=len(compress(grid(b.quantize(8))))
  print(sz,s*18)

