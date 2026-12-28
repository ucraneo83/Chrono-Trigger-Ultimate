from vortex20 import *
import json
scenes=json.loads(Path('dialog26.json').read_text())
# Dedicated text banks for the four encounters.
blocks={12:(0x367c00,0x368000),17:(0x16fa00,0x170000),18:(0x366f00,0x367370),24:(0x3dbb80,0x3dc000)}
def scene(k):
 pages=[]
 def sayline(i,selection=slice(None)):
  result=b''
  for line in scenes[str(i)][selection]:
   assert max(map(len,line.splitlines()))<=31 and line.count('\n')<=2,line
   raw=text(line).replace(b(237),b(233))
   for j,name in enumerate(['Crono','Marle','Lucca','Robo','Frog','Ayla','Magus']):
    raw=raw.replace(text(name),b(0x13+j))
   result+=b(0xbb,len(pages))
   pages.append(raw+b(0))
  return result
 def branch(person,yes,no=b''):
  return b(0xd2,person,len(yes)+3)+yes+b(0x10,len(no)+1)+no
 def reaction(pairs):
  result=b''
  for hero,line in reversed(pairs):result=branch(hero,sayline(line),result)
  return result
 base,limit=blocks[k]
 pre=b(0xb8)+ptr(base)
 post=b''
 if k==17:
  pre+=reaction([(2,108),(1,109),(6,110),(5,111),(3,112)])
  pre+=sayline(113)+hx('ad 13')+sayline(114)+sayline(115)
  post=sayline(116,slice(0,2))+branch(0,sayline(116,slice(2,3)),sayline(117))
  post+=sayline(116,slice(3,None))+sayline(178)+hx('e8 b0 ad 0a')
  post+=reaction([(1,122),(2,123),(4,124),(5,120),(6,121)])
 elif k==12:
  pre+=sayline(125)+reaction([(2,148),(5,149),(3,150),(4,151),(6,152)])
  pre+=sayline(153)+sayline(154)+sayline(155)
 elif k==18:
  pre+=reaction([(1,130),(2,129),(3,127),(4,128),(5,126)])
  pre+=reaction([(1,131),(2,132),(3,134),(4,133),(5,135)])
  pre+=reaction([(2,158),(1,157),(5,159),(3,160),(4,161)])
  pre+=reaction([(1,163),(2,164),(5,162),(3,165),(4,166),(6,167)])
 elif k==24:
  pre+=sayline(141)+reaction([(1,169),(5,170),(3,171),(4,172),(6,173)])
  pre+=sayline(174)+sayline(175)+sayline(176)
 if k!=17:
  post=hx('e8 b0 ad 0c')+sayline({12:156,18:168,24:177}[k],slice(0,1))
 p=base+2*len(pages)
 pointers=b''
 for line in pages:pointers+=u(p&65535);p+=len(line)
 print('Scene',k,hex(p),len(pages))
 assert p<=limit and not any(rom[base:p])
 put(base,pointers+b''.join(pages),0)
 return pre,b(0xb8)+ptr(base)+post+hx('b8 00 e0 dc')
def scripted(k):
 z=encounter(k)
 if k in (11,23):
  _,_,_,x,y,_,_=rooms[k][0]
  foe=rooms[k][1][0]
  y+=-1 if k==11 else 1
  adjust=2 if k==11 else 1
  battle=bytearray(z[0][3])
  for offset in (4,6,8):battle[offset]+=adjust
  z[0][3]=bytes(battle)
  z[8]=sprite(foe,x,y,3,hx('02 00 33 00'))
  z.append(sprite(foe,x+4,y,7 if k==11 else 6,hx('02 00 33 00')))
 if k not in blocks:return z
 pre,post=scene(k)
 if k==17:
  z[8][1]=hx('02 00 33 00 00')
  # The combat actor is removed on victory. Use a hidden field actor for the farewell.
  z.append(objectCode(hx('83 a2 07 0f 8b 08 11 91 00 b2')))
  post=hx('7c 12 ad 0c')+post.replace(hx('e8 b0 ad 0a'),hx('e8 b0 7d 12 ad 0a'))
 event=z[0][3]
 assert event[9:12]==hx('d8 10 00')
 z[0][3]=event[:2]+pre+event[2:12]+post+event[12:]
 return z






