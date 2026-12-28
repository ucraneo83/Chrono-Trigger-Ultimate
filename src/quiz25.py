from vortex20 import *
import json
questions=json.loads(Path('quiz25.json').read_text())
def book():
 assert len(questions)==35
 code=b''
 for lo,hi,base,end in [(0,15,0x1be850,0x1bf000),(15,25,0x251b00,0x252000),(25,35,0x1bbb00,0x1bbff0)]:
  lines=[]
  for i in range(lo,hi):
   _,prompt,choices,answer=questions[i]
   n=len(lines)
   for t in [prompt,'   '+'\n'.join('   '+x for x in choices)]:
    assert max(map(len,t.splitlines()))<=30,t
    lines.append(text(t).replace(b(0xed),b(0xe9)).replace(b(0xe3),b(0xeb))+b(0))
   body=b(0xb8)+ptr(base)+b(0xbb,n,0xc0,n+1,3,0x1a,answer,5)+setbyte(0x3c,254)
   code+=check(0x3c,i,body)
  data=b''
  for line in lines:
   data+=u((base+2*len(lines)+sum(map(len,lines[:len(data)//2])))&65535)
  data+=b''.join(lines)
  print('Quiz',hex(base+len(data)))
  assert base+len(data)<=end and not any(rom[base:base+len(data)])
  put(base,data,0)
 return code
def prize():
 act=b''
 for route,(item,name) in enumerate([(0xc3,'Elixir'),(0x59,'Dreamreaper'),(0xc5,'MegaElixir')]):
  act+=check(0x38,route,b(0xca,item)+hx('e8 b0')+message('You found '+name+'!')+setbyte(0x3f,0x43)+warp(0x1ec,8,12))
 return act
def quiz_room():
 z=party()
 z[0][0]=hx('b8 00 f5 db 00 b2')
 act=book()+hx('b8 00 f5 db')
 act+=check(0x3c,254,prize())+message('Wrong answer!\nTo the Hall of Punishment!\nDefeat the Nu to pass.')+setbyte(0x3f,45)+warp(0x1ec,8,12)
 z.append(villager(8,9,act,0x1f))
 return z
def punishment():
 z=party()
 z[0][0]=hx('b8 00 f5 db 00 b2')
 # Two, three and five Nu, taken from the three groups in Atel_0600.
 groups=[[(96,8,9),(130,10,8)],[(96,8,8),(130,5,9),(130,11,9)],
         [(96,8,8),(130,6,10),(96,5,8),(130,10,10),(96,11,8)]]
 for j in range(5):
  init=b''
  for route,g in enumerate(groups):
   if j<len(g):
    actor,x,y=g[j]
    init+=check(0x38,route,b(0x83,actor,3+j,0x8b,x,y,0x0d,0,0x17,0,0xb2))
  z.append(objectCode(init+hx('91 00 b2'),hx('02 00 33 00')))
 z[0].append(hx('e3 00 d9 08 0d 06 0d 0a 0d d8 10 00')+prize()+b(0))
 return z
