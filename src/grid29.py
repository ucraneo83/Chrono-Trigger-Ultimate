from itertools import groupby
def expand(z):
 p=6+3*4096
 cells=[]
 while p<len(z):
  v=z[p:p+3];p+=3;n=1
  if v[0]&128:
   v=bytes([v[0]&127])+v[1:];n=z[p] or 256;p+=1
  cells.extend([v]*n)
 assert len(cells)==4096
 return cells
def encode(cells):
 out=bytearray()
 for v,run in groupby(cells):
  n=len(list(run))
  while n:
   if n==1:out+=v;break
   out+=bytes([v[0]|128])+v[1:]+bytes([min(n,256)&255]);n-=min(256,n)
 return out
if __name__=='__main__':
 from maps29 import layout
 for i in [564,570]:
  cells=expand(layout(i))
  for y in range(5,14):print(y,' '.join(x.hex()[:2] for x in cells[64*y:64*y+18]))
def shift(z):
 assert z[:6]==bytes.fromhex('ff8f00004b03')
 def slide(v,pad):
  result=[pad]*4096
  for y in range(62):result[(y+2)*64+4:(y+3)*64]=v[y*64:y*64+60]
  return result
 out=bytearray(z[:6])
 for i in range(3):
  a=z[6+4096*i:6+4096*(i+1)]
  out+=bytes(slide(a,a[0]))
 props=slide(expand(z),bytes([5,128,1]))
 out+=encode(props)
 assert expand(out)==props
 return bytes(out)
