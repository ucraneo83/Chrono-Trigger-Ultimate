from core32 import *
from hashlib import sha256
# Monster IDs on the left select SNES attack scripts and graphics.
enemies={
 0x81:(273,'Pterranyx'), 0x1:(260,'Exile'), 0x45:(265,'Jackpot'), 0x7c:(277,'Deathguard'),
 0x71:(267,'Ogan Youth'),0x72:(268,'Ogan Hammer'),0x73:(266,'Ogan Chief'),
 0x5f:(263,'Wonder Rock'),0x9e:(252,'Steel Shade'),0x9f:(253,'Alabaster'),0xa0:(254,'Crimson'),
 0xa2:(294,'King Dalton'),0x8a:(295,'Eggsterm.'),0x79:(281,'Snowbeast'),
 0x57:(280,'Chaos Mage'),0x2e:(279,'Soul Stalk'),0x7d:(282,'Red Ghaj'),
 0x5b:(283,'Fireball'),0x89:(284,'Prototype'),0x53:(285,'Searcher'),
 0xc1:(286,'Iron Maiden'),0x86:(270,'Dire Rat')}
def load_stats():
 d=Path('shades.bin').read_bytes()
 assert len(d)==44*24
 for i,(k,title) in enemies.items():
  record=d[(k-252)*24:(k-252)*24+23]
  put(0x1bc100+23*i,record)
  put(0x1bd900+11*i,text(title).ljust(11,b(239)))
# Map, entry, target, leader's battle position
HALL=(0x1d1,7,12,7,7,7,11)
ICE=(0xf6,36,28,36,25,36,27)
CLIFF=(0x109,8,27,8,20,8,23)
CAVE=(0x108,8,26,8,21,8,23)
LAVA=(0x12d,8,26,8,17,8,20)
LAB=(0xe4,9,24,9,20,9,23)
TWILIGHT=(0x18d,8,12,8,9,8,13)
rooms={
 7:(HALL,()),
 8:(ICE,(0x2e,)),9:(CLIFF,(0x57,0x0e)),10:(CAVE,()),11:(ICE,(0x79,)),12:(TWILIGHT,(0x9f,)),
 13:(LAVA,(0x86,0x26)),14:(CAVE,()),15:(LAVA,(0x7d,0x5b)),16:(CAVE,()),17:(LAVA,(0xa2,)),18:(TWILIGHT,(0x9e,)),
 19:(LAB,(0x89,)),20:(LAB,()),21:(CAVE,()),22:(LAB,(0x53,0x89)),23:(LAB,(0xc1,)),24:(TWILIGHT,(0xa0,0x8a))}
routes=[(8,12,1,0x9f,'12000 BC','Frozen Cliffs','Marle','Speed +2   Hit +5   Stamina +5'),
 (13,18,0,0x9e,'1000 AD','Volcano','Crono','Speed +1   Power +5   Hit +5'),
 (19,24,2,0xa0,'2300 AD','Temporal Research Lab','Lucca','Speed +3   Magic +5   Stam +5')]
def message(msg):
 lines=msg.split('\n')
 assert max(map(len,lines))<=31,msg
 return say(msg)
def go(k):
 _,x,y,*_=rooms[k][0]
 return setbyte(0x3f,k)+warp(0x1ec,x,y)
def cast(k):
 start=party()
 start[0][0]=hx('b8 00 e0 dc' if k<25 else 'b8 00 f5 db')+setbyte(0x38,0)+setbyte(0x3c,0)+hx('00 b2')
 return start
def sprite(i,x,y,slot,action):
 return objectCode(b(0x83,i,slot,0x8b,x,y,0x0d,0,0,0xb2),action+b(0))
def atrium():
 z=cast(7)
 for index,(first,last,who,model,era,title,hero,gains) in enumerate(routes):
  pos=0x39+index
  finished=message(era+'\n'+hero+' is whole again.\n'+gains)+b(0)
  all_done=message("Time's Eclipse\nThe last gate is open.\nWalk south to retreat.")+go(25)
  replay=message("Dream's Epilogue\nWatch the ending again.")+go(27) if index==1 else message("The gate has closed.\nSpeak to the middle guide\nto see the ending again.")+b(0)
  for flag in (0x39,0x3a,0x3b):all_done=check(flag,0x73,all_done)
  gifts=[(hx('ca e9 ca ed'),'Regal Gown and AngelTiara'),(hx('ca e8 ca ec'),'Regal Plate and MasterCrwn'),(hx('ca eb'),'ShadowRobe')]
  items,desc=gifts[index]
  award=items+message('A gift from the Vortex!\n'+desc+'.') 
  intro=check(pos,0x71,award+setbyte(pos,0x73)+b(0))+check(pos,0x72,award+setbyte(pos,0x74)+b(0))
  intro+=check(pos,0x74,replay)+all_done+check(pos,0x73,finished)
  for k in range(first,last+1):
   label=era+'   '+str(1+k-first)+' of '+str(last-first+1)+'\n'+title+'\nBring '+hero+' to the final gate.'
   intro+=check(pos,k,message(label)+go(k))
  door=setbyte(0x3f,0x40+index)+warp(0x1ec,8,12)
  resume=b''
  for j in range(5):
   act=message(era+'     Gate '+str(j+1)+' of 5\n'+title)+door
   resume+=b(0x16,pos,0x90+16*j,3,len(act)+1)+act
  intro+=b(0x16,pos,0x80,4,len(resume)+1)+resume
  intro+=message(era+'   '+title+'\nCross five Vortex gates.\nWalk south to retreat.')+door
  x,y=[(4,9),(7,6),(10,9)][index]
  z.append(sprite(model,x,y,index+4,intro))
 return z
def encounter(k):
 z=cast(k)
 ri=next(i for i,r in enumerate(routes) if r[0]<=k<=r[1])
 first,last,who,model,era,title,hero,gains=routes[ri]
 flag=0x39+ri
 layout,foes=rooms[k]
 _,px,py,x,y,bx,by=layout
 done=setbyte(flag,k+1)+go(k+1) if k!=last else setbyte(flag,0x70)+message(hero+' absorbed the shade!\n'+gains)+go(7)
 if foes:
  action=hx('02 00 33 00')
  if k==last:
   action=b(0xd2,who,1+len(action))+action+message('Bring '+hero+' to face the shade.')+b(0)
  if k==17: action=message('DALTON  You again?\nThis time I will rule Guardia!')+action
  for i,foe in enumerate(foes):
   z.append(sprite(foe,x+(3 if k==15 else 2)*i,y,4+(3 if k==15 else 1)*i,action))
  z[0].append(b(0xe3,0,0xd9,bx,by,bx-2,by,bx+2,by,0xd8,0x10,0)+done)
 else:
  prizes={10:(0x1c,'Venus Bow'),16:(0x2b,'Spellslinger'),21:(0x49,'Apocalypse Arm')}
  if k in prizes:
   prize,desc=prizes[k]
   act=b(0xca,prize)+message('You found the '+desc+'!')+done
  elif k==14:
   act=message('Emergency sluice\nLowering the lava level...')+hx('e8 b0 ad 10')+done
  else:
   act=check(0x3c,5,message('Clearance granted!')+done)
   act+=message('Lab lock   B A L L\nStep back and enter the code.\nCheck here again with A.')+setbyte(0x3c,1)+b(0)
  z.append(objectCode(b(0x82,0x70,0x8b,x,y,0xaa,2,0,0xb2),act))
 return z
def strategy():
 # Each 02 action invokes an enemy technique against the standard target.
 for actor,src in [(0x71,0x71),(0x72,0x74),(0x73,0x74)]:
  put(0x3f2400+2*actor,u(word(0xc8b08+2*src)),0)
 # Exile replaces the Reptite script that expects a dinosaur ally.
 put(0x3f2402,u(0xfdd0),0)
 put(0xcfdd0,hx('00 00 00 00 fe 00 00 06 00 02 12 05 00 00 00 fe ff 00 00 00 00 fe 00 00 06 00 fe ff'),255)
 offset=0xcfc60
 for model,attacks in [(0x7f,[0x8f,0x44,0x6b]),(0x7e,[0x51,0x9e,0x1f]),(0x9f,[0x25,0x9d]),(0x9e,[0x2b,0x30,0x9e]),(0xa0,[0x2a,0x9f]),(0x8a,[0x0d,0x25]),(0xa2,[0x74,0x80,0x88,0x9d])]:
  active=hx('00 00 00 00 fe')+b''.join(b(2,t,5,0,0,0) for t in attacks)+hx('fe ff')
  react=hx('00 00 00 00 fe 00 00 06 00 fe ff')
  put(0x3f2400+2*model,u(offset&65535),0)
  put(offset,active+react,255);offset+=len(active+react)
 assert offset<0xd0000

