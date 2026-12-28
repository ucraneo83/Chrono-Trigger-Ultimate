from guards20 import guards
from story import s,event,word,Path,struct
import hashlib,sys,subprocess
assert hashlib.sha256(s).hexdigest()=='06d1c2b06b716052c5596aaa0c2e5632a027fee1a9a28439e509f813c30829a9'
rom=bytearray(s)
def put(a,d,empty=None):
 if empty!=None:assert s[a:a+len(d)]==bytes([empty])*len(d),(hex(a),len(d))
 rom[a:a+len(d)]=d
def u(n):return n.to_bytes(2,'little')
def ptr(n):return (n|0xc00000).to_bytes(3,'little')
def b(*a):return bytes(a)
def hx(a):return bytes.fromhex(a)
def text(t):
 symbols={' ':239,'.':232,',':237,'!':222,'?':223,'+':236,'\n':6,"'":231,'-':227}
 return bytes(symbols[c] if c in symbols else 160+'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789'.index(c) for c in t)
def gear():
 arm=Path('ds3.bin').read_bytes();assert len(arm)==1000
 d=0xc43c0
 for n,(idx,title,model,desc) in enumerate([
 (0x56,'Icewyrm',0x53,'40 percent critical rate'),
 (0x1b,'Stardust',0x19,'May confuse'),
 (0x2a,'Turboshot',0x25,'Speed +3'),
 (0x57,'Dinoblade',0x41,'Power +5'),
 (0x3a,'DragonArm',0x38,'15 percent critical rate'),
 (0x4a,'Judgment',0x4e,'May stop'),
 (0x58,'Dreamseek',0x55,'90 percent critical rate'),
 (0x1c,'Venus Bow',0x19,'Hits for 777'),
 (0x2b,'SpellSling',0x27,'Last MP digit sets damage'),
 (0x49,'Apocalypse',0x38,'Critical hits deal 9999'),
 (0x59,'Dreamreap',0x4d,'Fourfold critical damage'),
 (0x94,'DragonTear',0x95,'Raises critical rate')]):
  assert len(title)<=10
  a=0xc0b5e+idx*11
  assert not s[a+1:a+11].strip(b'\xef\xff')
  put(a,b(s[0xc0b5e+model*11])+text(title).ljust(10,b(239)))
  put(0xc2eb1+idx*2,u(d&65535))
  msg=text(desc)+b(0)
  put(d,msg,255);d+=len(msg)
  if idx==0x94:
   put(0xc0a1c,hx('04 02 00 fe'))
   continue
  for base in [0xd6cec,0xd6d4c,0xd6dac]:put(base+idx,b(s[base+model]))
  a=n*5
  w=arm[a:a+5]
  if idx==0x2b:w=w[:3]+b(0,0)
  put(0xc0262+idx*5,w)
  a=55+n*8;g=arm[a:a+8]
  put(0xc06a4+idx*6,g[:1]+g[2:7])
 put(0xc2a03,hx('80 05'))
 # Saurian Leathers, DS #146. Extend the original boost table to index 26.
 assert arm[935:938]==hx('58 00 00') and arm[938:946]==hx('00 00 80 3e fe 1a 00 00')
 assert arm[946:990]==s[0xc29d7:0xc2a03]
 put(0xc047e,arm[935:938],0)
 put(0xc06a4+6*0x5a,arm[938:939]+arm[940:945],0)
 put(0xc0b5e+11*0x5a,b(0x28)+text('Saurian').ljust(10,b(239)),239)
 put(0xc2eb1+2*0x5a,u(0x45a0))
 put(0xc45a0,text('Power and Speed +3')+b(0),255)
 put(0xc4600,arm[946:],255)
 assert s[0x292cf:0x292d2]==hx('d7 29 cc')
 put(0x292cf,ptr(0xc4600))
 assert d<0xc4580
 put(0xc2c6d+18*2,u(d&65535))
 put(d,hx('56 1b 2a 57 3a 4a be bf c1 c6 c7 c8 00'),255)
def compress(raw):
 # CT's 11-bit backreferences. Complete the last group with harmless padding.
 z=bytearray();i=0
 while i<len(raw):
  start=len(z);z.append(0)
  for bit in range(8):
   if i>=len(raw):z.append(0);continue
   length=2;dist=0
   for l in range(3,min(34,len(raw)-i)+1):
    p=raw.rfind(raw[i:i+l],max(0,i-2047),i+l-1)
    if p<0:break
    length=l;dist=i-p
   if dist:
    z[start]|=1<<bit;z+=u(((length-3)<<11)|dist);i+=length
   else:z.append(raw[i]);i+=1
 return u(len(z))+z+b(0xc0)
def objectCode(init=b(0,178),act=b(0),touch=None):
 return [init,act,touch or b(0)]
def compile_objects(objects,start=0):
 entries=bytearray();code=bytearray()
 for scripts in objects:
  for k in range(16):
   if k<len(scripts):
    pos=start+32*len(objects)+len(code);code+=scripts[k]
   entries+=u(pos)
 return b(len(objects))+entries+code
def augment(loc,extra):
 old=event(loc);n=old[0];add=compile_objects(extra,len(old)-1)
 p=struct.unpack_from('<%dH'%(16*n),old,1)
 off=32*len(extra)
 return b(n+len(extra))+b''.join(u(v+off) for v in p)+add[1:1+off]+old[1+32*n:]+add[1+off:]
def inject(loc,code,offset,limit):
 ind=word(0x360008+14*loc)
 packed=compress(bytes(code))
 assert len(packed)<=limit,(hex(loc),len(packed))
 put(offset,packed,0)
 put(0x3cf9f0+ind*3,ptr(offset))
 print('Event',hex(loc),len(code),len(packed))
def clone(target,source):
 a=0x360000+14*target;o=0x360000+14*source
 put(a,s[o:o+8]);put(a+10,s[o+10:o+14])
dialog=[]
def say(msg):
 dialog.append(text(msg)+b(0));return b(0xbb,len(dialog)-1)
def table():
 addr=0x1ba300
 t=bytearray();p=addr+len(dialog)*2
 for msg in dialog:t+=u(p&65535);p+=len(msg)
 print('Dialog',hex(p));assert p<=0x1bbf00;put(addr,t+b''.join(dialog),0)
def warp(m,x,y):
 return hx('e3 00 e0')+u(m|0x200)+b(x,y,0)
def when(flag,body):return b(0x16,0x3d,flag,0,len(body)+1)+body
def mark(n):return b(0x56,n,0x3d,0)
def villager(x,y,script,sprite=0x1e):
 return objectCode(b(0x82,sprite,0x8b,x,y,0xaa,1,0,0xb2),b(0xa9,0)+script+b(0))
def party():
 return [objectCode(hx('b8 00 a3 db 00 b2'))]+[objectCode(b(0x80,i,0,0xb0)) for i in range(7)]
def monsters():
 arm=Path('ds3.bin').read_bytes();assert len(arm)==1000
 stat=bytearray(s[0xc4700:0xc4700+256*23]);names=bytearray(s[0xc6500:0xc6500+256*11])
 for model,ds,name in [(0x4f,269,'Kingfrog'),(0x86,270,'Dire Rat'),(0x50,271,'Black Bat'),(0xc,262,'Pink Imp'),(0xe,261,'Slate Imp'),(0x74,266,'Ogan Chief')]:
  offset=143+(ds-261)*24
  stat[model*23:model*23+23]=arm[offset:offset+23]
  names[model*11:model*11+11]=text(name).ljust(11,b(239))
 put(0x1b8000,stat,0);put(0x1b9800,names,0)
 for model,ds,name in [(0x74,287,'Goldhammer'),(0,288,'Nu Guardian'),(0xe5,289,'Nu Master'),(0x15,276,'Jadewing'),(0x8d,275,'Herc Beetle'),(0x30,278,'Bone Knight'),(0xa5,292,'Arms Master'),(0x33,293,'Bladesman'),(0x26,264,'Deathcreep'),(0x1e,274,'Twin Snake'),(0xaa,272,'Chrysosaur'),(0x7f,290,'Archaeo Red'),(0x7e,291,'Archaeo Blu')]:
  offset=143+(ds-261)*24
  stat[model*23:model*23+23]=arm[offset:offset+23]
  names[model*11:model*11+11]=text(name).ljust(11,b(239))
 put(0x1bc100,stat,0);put(0x1bd900,names,0)
def check(addr,val,body):
 assert len(body)<=254
 return b(0x16,addr,val,0,len(body)+1)+body
def setbyte(addr,val):return b(0x56,val,addr,0)
def step(n,body):return check(0x3e,n,body)
def zone(n,body):return check(0x3f,n,body)
def advance(n):return setbyte(0x3e,{21:37,38:21,26:38,39:26,5:39,9:40,18:41,22:42}.get(n,n))
def back():return warp(0x1eb,0x37,0x0c)
# map selector, entry x/y and object y
places={1:(0x20,0x20,0x1e),2:(0x14,0x0c,9),3:(5,0x19,0x16),4:(0x34,9,9),5:(8,0x37,0x25),6:(8,0x1a,0x0f)}
def visit(n,stepId):
 x,y,_=places[n]
 if stepId==33:x,y=10,24
 return setbyte(0x3f,n)+warp(0x1ec,x,y)
# Each step is either an excursion or a hand-in. Key objects are stored as quest flags.
tasks=[
 (1,0,'Golden Hammer\nFind Golden Sand in the wood.\nWalk north and press A.','You found the Golden Sand!\nHold SELECT in the item list\nto see your quest items.'),
 (1,0,'Prehistory\nSprinkle the Golden Sand\non the young tree.','The sapling glows!\nTime to visit the future.'),
 (1,0x74,'600 AD\nAn Ogan stole the hammer!\nTry magic against his armor.','You got the Golden Hammer!'),
 (0,0,'The Golden Hammer!\nTake 100000 G in return.',(b(0xcd)+u(50000))*2),
 (2,0x00,'A child needs a Prismastone.\nDefeat the Nu guarding\nMount Emerald.','The Nu lets you pass.'),
 (2,0x15,'Climb Mount Emerald.\nUse magic on the Jadewing.','The Jadewing is gone.'),
 (2,0x8d,'One last guard at the peak!\nUse physical attacks.','The summit is clear!'),
 (2,0,'Collect the Prismastone\nat the summit.','You found a Prismastone!'),
 (0,0,'She is feeling better!\nTake two of each Tab.\nPlease keep the stone.',hx('ca cd ca cd ca ce ca ce ca cf ca cf')),
 (1,0,'Find the Reptmark in the\nwood to open the shrine.','You found the Reptmark!'),
 (3,0,'Prehistory\nSet the Prismastone on\nthe shrine pedestal.','The stone rests here now.'),
 (3,0,'600 AD\nRetrieve the stone from\nthe same pedestal.','The stone survived the ages!'),
 (3,0,'Prehistory\nBring the future stone\nbeside its younger self.','The two stones fused!\nYou got the Saintstone.'),
 (0,0,'So that is a Saintstone!\nTake this Dragon Arm.',hx('ca 3a')),
 (1,0,'The mountain ladder broke.\nGather Sturdy Vines in\nthe wood.','You found Sturdy Vines!'),
 (2,0,'Prehistory\nHang the vines from the\nmountain ledge.','The vines will grow strong.'),
 (2,0xe5,'600 AD\nThe Nu waits at the peak.\nHe wants one last fight!','The Nu is your friend now!'),
 (0,0,'The lonely Nu found a friend!\nYou got Nova Armor.',hx('ca 6b')),
 (3,0,'A bridge across the valley!\nFind a Steel Ingot in\nthe cave.','You found a Steel Ingot!'),
 (1,0,'Bring Godwood from the wood\nfor our bridge builder.','You found Godwood!'),
 (0,0,'The builder has your wood\nand steel. Take this Hearty\nLunch to Mount Emerald.',b''),
 (0,0,'The bridge is finished!\nYou got a Haste Helm.',hx('ca 91')),
 (4,0x30,'The new bridge is open.\nWalk left to reach the tower.\nA Bone Knight bars the way.','The road to the tower\nis clear!'),
 (5,0xa5,'Tower of the Ancients\nClimb the stairs. Two blades\nguard the throne.','The tower is safe!\nYou recovered a rusted blade.'),
 (0,0,'You got ChampBadge!\nEquip Frog to boost Masamune\nand cut MP costs in half.',hx('ca f3')),
 (1,0x5f,'The blade needs Lumicite.\nFind Wonder Rock in the wood.\nWalk north and press A.','You got a Lumicite Shard!'),
 (2,0,'Prehistory\nLet the Saintstone absorb\nsunlight on Mount Emerald.','You left the Saintstone\nat the peak.'),
 (2,0,'600 AD\nReturn for the stone.','The sun gave it light!\nYou got the Waystone.'),
 (1,0x26,'The Nu is hungry. A plant in\nthe wood has a Sweet Banana.','You got a Sweet Banana!'),
 (0,0,'The Nu shares his treasure!\nYou got Saurian Leathers.',hx('ca 5a')),
 (6,0x1e,'Primeval Fortress\nYour Waystone lit the path.\nWalk north to the gate.','The serpent is gone!'),
 (0,0,'Take this Judgment scythe\nbefore you enter the fort.',hx('ca 4a')),
 (6,0xaa,'A Chrysosaur guards the gate.\nBeware of light magic!','The gate is open!'),
 (6,0x7f,'Two Archaeofangs remain!\nWatch their elements.','The fortress is safe!'),
 (0,0,'You got ValorCrest!\nAyla lands more critical hits\nand counters enemy attacks.',hx('ca f2'))]
def guard_gate(i):
 return setbyte(0x3f,41+i)+warp(0x1ec,guards[i][1],12)
def patron():
 a=b''
 for n,(site,model,prompt,prize) in enumerate(tasks):
  if n==36:continue
  if site:a+=step(n,say(prompt)+visit(site,n))
  else:a+=step(n,prize+advance(n+1)+say(prompt)+b(0))
 for i,(_,_,_,_,hint) in enumerate(guards):
  a+=step(39+i,say(hint)+(setbyte(0x3f,46)+warp(0x1ec,7,7) if i==3 else guard_gate(i)))
 a+=step(36,say('The refuge is safe! Fight all\nfour guards again for practice.\nWalk south to return.')+guard_gate(0))
 a+=say('The tower and the fort are\nsafe. Thank you!')
 npc=villager(0x36,0x0e,a,0x1f)
 npc[0]=hx('83 01 04 8b 36 0e 0d 00 00 b2')
 npc[0]=b''.join(when(k,npc[0]) for k in range(9,15))+hx('91 00 b2')
 return npc
def extra_events(woods):
 spark=b'';collect=b''
 for n,(site,model,prompt,prize) in enumerate(tasks):
  if not site:continue
  x,y,obj=places[site]
  done=advance(n+1)+say(prize)+back()
  if model==0 and n!=4:
   spark+=step(n,b(0x82,0x1f,0x8b,x,obj,0xaa,1,0,0xb2) if n==37 else b(0x82,0x70,0x8b,x,obj,0xaa,2,0x84,0,0,0xb2))
   collect+=step(n,(hx('a9 00 e3 00 e8 b0') if n==37 else hx('e3 00 91 e8 b0'))+done)
  else:
   func=len(woods[0]);assert func<=15
   if n==22:x=0x0c
   if n in (23,33):
    second=step(n,b(0x83,0x33 if n==23 else 0x7e,7 if n==23 else 6,0x8b,x+3 if n==23 else x-2,obj,0x0d,0,0,0xb2))
    woods.append(objectCode(zone(0,hx('91 00 b2'))+second+hx('91 00 b2'),b(2,0,0x30+func,0)))
   init=step(n,b(0x83,model,3 if n==33 else 4,0x8b,x+2 if n==33 else x,obj,0x0d,0,0,0xb2))
   woods.append(objectCode(zone(0,hx('91 00 b2'))+init+hx('91 00 b2'),b(2,0,0x30+func,0)))
   if n==22:x=0x10
   if n==23:y=0x28
   if site==6:y=0x12
   woods[0].append(b(0xe3,0,0xd9,x,y,x-2,y,x+2,y,0xd8,0x10,0)+done)
 woods.append(objectCode(zone(0,hx('91 00 b2'))+spark+hx('91 00 b2'),collect+b(0)))


def gates():
 monsters()
 g=objectCode(hx('82 1e 8b 35 0b aa 01 18 d4 02 91 00 b2'),hx('a9 00 b8 00 a3 db')+say('Lost Sanctum\nTravel to the Reptite refuge.')+warp(0x1eb,0x37,0x0c))
 inject(0x116,augment(0x116,[g]),0x3f2060,0x3a0)
 clone(0x1eb,0x116);clone(0x1ec,0x123)
 put(0x360000+14*0x1ec,b(4))
 # Add one southern forest exit, retaining both last-room exits.
 assert word(0x2503da)==0x1a36 and not any(s[0x251a44:0x251a91])
 put(0x251a2f,hx('37 0f 01 16 03 37 0c 1d 22 07 eb 03 37 0c 12 0e 05 eb 03 37 0c 03 1c 05 eb 03 37 0c 36 05 89 eb 03 37 0c 04 3b 09 eb 03 37 0c 04 1e 09 eb 03 37 0c 03 0e 0a eb 03 37 0c 21 1d 08 eb 03 37 0c 08 1c 04 eb 03 37 0c 09 1a 01 eb 03 37 0c 06 0f 05 eb 03 37 0c')+s[0x251a36:0x251a44])
 for i in range(0x1ed,0x201):
  p=0x250000+2*i;put(p,u(word(p)+77))
 quest=b''
 for start,era in [(0,'Prehistory'),(5,'Middle Ages')]:
  for j in range(3):quest+=when(start+j,say(era+'\nClear Millennia Wood.\nFoes left  '+str(3-j))+b(0))
 quest+=when(3,b(0xca,0x94)+mark(4)+say('The forest is safe again!\nYou got the Dragon Tear.\nOur trader is on the right.')+b(0))
 quest+=when(4,say('Our future is in peril!\nSpeak to the guide on the\nleft to travel to 600 AD.')+b(0))
 quest+=when(8,b(0xca,0xc5)+mark(9)+say('The wood is safe once more!\nYou got a MegaElixir.\nSee me again for food!')+b(0))
 # A missing food is restocked, never an item the party still holds.
 refill=b''.join(b(0xc9,i,3,0x10,3,0xca,i) for i in range(244,249))
 meal=say('Take food for the road!\nCome back for more when\nyou run out.')
 for k in range(9,15):quest+=when(k,refill+meal)
 quest+=when(14,say('Talk to our friend by the\ndoor for more quests.')+b(0))
 quest+=say('Our guide offers five trials.\nSave outside before a fight!')
 shop=b''.join(when(j,hx('e3 00 c8 92 e3 01 00')) for j in range(4,15))+say('We cannot trade until\nthe forest is safe.')
 gate=when(3,say('Tell the elder your news.')+b(0))+when(8,say('Report back to the elder.')+b(0))+when(14,say('All five trials complete!')+b(0))
 gate+=when(4,say('The time gate is open!\nNext stop  600 AD.')+mark(5)+warp(0x1eb,0x37,0x0c))
 for j in range(9,14):gate+=when(j,say('Forest trial '+str(j-8)+' of 5.\nSouth to retreat.')+warp(0x1ec,0x20,0x20))
 gate+=say('Millennia Wood\nPress A by the foe to fight.\nWalk south to leave.')+warp(0x1ec,0x20,0x20)
 home=party()+[villager(0x37,0x0a,quest),villager(0x3a,0x0b,shop,0x1f),villager(0x35,0x0b,gate,0x1f)]
 # A different group greets the party in the Middle Ages.
 for obj,sprite in zip(home[8:],[0x1f,0x1e,0x1e]):
  init=obj[0];obj[0]=b''.join(when(j,init) for j in range(5))+b(0x82,sprite)+init[2:]
 home[0][0]=setbyte(0x3f,0)+home[0][0]
 home.append(patron())
 home.append(villager(0x38,0x0e,say('Dimensional Vortex\nChoose a guide. Walk south\nto leave between stages.')+setbyte(0x3f,7)+warp(0x1ec,7,12),0x1e))
 # Arena guide. Reload the refuge so the field loader can restore the PPU on exit.
 arena=say('Arena of the Ages\nRaise a monster and duel!\nPick a Smidge to begin.')+setbyte(0x3c,0)+setbyte(0x3f,30)+warp(0x1eb,0x37,0x0c)
 home.append(objectCode(hx('83 00 07 8b 39 0c 0d 00 00 b2'),arena))
 rewards=b''
 for stepid,gift in enumerate([0xbf,0xc1,0xca,0xcd,0xce,0xcf,0xc3,0xc5,0xee,0xef,0xf0,0xf1,0x7b,0xbc],1):
  rewards+=check(0x3c,0xe0+stepid,b(0xca,gift)+setbyte(0x3c,0))
 home[0][0]=zone(30,rewards)+home[0][0]
 inject(0x1eb,compile_objects(home),0x1bf000,0x500)
 woods=party();ctrl=b''
 trials=[(0xc1,0x1c,'Venus Bow'),(0xaa,0x2b,'Spellslinger'),(0x8e,0x49,'Apocalypse Arm'),(0x95,0x59,'Dreamreaper'),(0xc7,0x58,'Dreamseeker')]
 for j,foe in enumerate([0x4f,0x86,0x50,None,None,0x0c,0x0e,0x74,None]+[t[0] for t in trials]):
  if not foe:continue
  slot=4
  init=when(j,b(0x83,foe,slot,0x8b,0x20,0x1e,0x0d,0,0,0xb2))+hx('91 00 b2')
  fight=hx('e3 00 d9 20 20 1e 20 22 20 d8 10 00')+mark(j+1)
  if j in [0,1,5,6]:fight+=say('Foe '+str(j%5+1)+' defeated!')+warp(0x1ec,0x20,0x20)
  elif j in [2,7]:fight+=say('The forest is clear!')+warp(0x1eb,0x37,0x0c)
  else:
   _,item,name=trials[j-9];fight+=b(0xca,item)+say('You got the '+name+'!')+warp(0x1eb,0x37,0x0c)
  woods.append(objectCode(zone(0,init)+hx("91 00 b2"),hx('02 00 33 00')));ctrl+=when(j,fight)
 woods[0].append(ctrl+b(0))
 extra_events(woods)
 inject(0x1ec,compile_objects(woods),0x1be400,0xc00)
 table()


