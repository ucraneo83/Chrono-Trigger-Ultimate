from rift36 import *
from story32 import scripted
DREAM=0xca
GATE=(0x18d,8,12,8,9,8,13)
ABYSS=(0x1d3,8,12,8,9,8,13)
GLADE=(0x123,32,32,32,30,32,32)
rooms.update({25:(GATE,()),26:(ABYSS,(DREAM,)),27:(GATE,()),28:(GLADE,()),29:(GATE,())})
def magus(x,y,act):
 return objectCode(b(0x81,6,0x8b,x,y,0xaa,1,0,0xb2),act+b(0))
def schala(x,y,act):
 return villager(x,y,act,9)
def sequence(z,body):
 z[0][0]=z[0][0][:-1]+hx('e3 00')+body
import json
lines=json.loads(Path('scene23.json').read_text())
def speech(*ids):
 result=b''
 for i in ids:
  for page in lines[str(i)]:
   result+=message(page)
   dialog[-1]=dialog[-1].replace(b(0xed),b(0xe9)).replace(text(' - '),b(239,235,239))
   for j,name in enumerate(['Crono','Marle','Lucca','Robo','Frog','Ayla','Magus']):
    dialog[-1]=dialog[-1].replace(text(name),b(0x13+j))
 return result
def present(hero,i):
 action=speech(i)
 return b(0xd2,hero,len(action)+1)+action
def eclipse(k):
 z=cast(k)
 if k<27:z[0][0]=hx('b8 00 f9 e3')+z[0][0][4:]
 hide=b''.join(b(0x7d,i*2) for i in range(1,8))
 if k==25:
  act=speech(7)+present(6,8)+speech(9,10,11)
  choice=message('A new enemy waits beyond.\n   Fight!\n   Turn back for now.')
  leave=back()
  act+=b(0xc0,choice[1],6,0x1a,2,len(leave)+1)+leave
  act+=hx('e3 00 e8 b0 7d 10 ad 10')+go(26)
  z.append(magus(8,9,act))
  z[0][0]=z[0][0][:-1]+hx('ea 0d b2')
 elif k==26:
  start=hx('02 00 33 00')
  z.append(sprite(DREAM,8,9,4,start))
  z.append(sprite(0xf7,8,7,7,start))
  z.append(magus(5,10,b(0)))
  z[0][0]=z[0][0][:-1]+hx('ea 39 b2')
  act=hx('e3 00')+speech(12,16,17,18)
  for j,i in enumerate([23,20,21,22,24,25],1):act+=present(j,i)
  act+=speech(26)+hx('e8 b0 7d 14 ad 08 d9 08 0d 06 0d 0a 0d d8 10 00')
  z[0].append(act+go(27))
 elif k==27:
  z.append(magus(6,10,b(0)))
  z.append(schala(9,8,b(0)))
  z[8].append(hx('a8 12 00'))
  act=hx('ea 14 02 10 33 ad 10')+speech(27,28)+hx('ad 12')+speech(30,31,32)
  act+=hx('e8 b0')+hide+hx('ad 18')+speech(33,34,35,36)
  act+=hx('7d 12 ad 14')+speech(37,38)
  sequence(z,act+hx('e8 b0 ad 0c')+go(28))
 elif k==28:
  z.append(magus(32,31,b(0)))
  z[8].append(hx('96 20 1c 00'))
  act=hide+hx('ea 08 ad 16')+speech(39,40,41)+hx('02 10 33 ad 0c')+speech(42)
  sequence(z,act+hx('7d 10 ad 18')+go(29))
 elif k==29:
  act=hide+hx('ea 4d ad 12')
  act+=message("                 Chrono Trigger\n\n               Dream's Epilogue")
  reward=b(0xca,0x58)+b''.join(setbyte(i,0x74) for i in (0x39,0x3a,0x3b))
  reward+=message('You received Dreamseeker!\nEquip it on Crono as Dreamseek.\nSave on the world map.')
  sequence(z,act+check(0x39,0x73,reward)+back())
 return z


def dream():
 record=Path('dream.bin').read_bytes()
 assert len(record)==24 and record[:2]==u(32000)
 put(0x1bc100+23*DREAM,record[:23])
 put(0x1bd900+11*DREAM,text('DreamDevour'))
 def attacks(techs):
  return b''.join(b(2,t,who,0,0,0)+hx('00 00 06 00') for t,who in techs)+b(254)
 none=hx('00 00 00 00 fe 00 00 06 00 fe ff')
 ai=hx('08 03 80 3e fe')+attacks([(0x9d,5),(0x25,5),(0x25,5),(0x88,5)])+hx('00 00 00 00 fe')+attacks([(0x25,5),(0x9d,5),(0x88,5)])+b(255)+none
 put(0x3f2400+2*DREAM,u(0xfe00),0)
 put(0xcfe00,ai,255)
 # Schala leaves the battlefield once the main body falls.
 head=0xf7
 put(0x1bd900+11*head,text('           '))
 put(0x3f2400+2*head,u(0xff00),0)
 put(0xcff00,hx('05 01 00 00 fe 02 7f 03 00 00 00 fe')+none+none,255)

def spriteTable():
 table=bytearray(s[0x24f600:0x24ffff+1])
 for i,p in [(0x9e,0),(0x9f,1),(0xa0,2),(0xf7,16)]:
  src=0x24f000+p*5
  table[10*i:10*i+10]=s[src:src+5]+hx('00 f0 0c 0c 11')
 from roster20 import roles
 data=Path('actors20.bin').read_bytes()
 assert len(data)==40*len(roles)
 pointers=bytearray(512)
 for j,(i,ds) in enumerate(roles):
  d=data[j*40:j*40+40]
  assert d[0]==i and d[2:4]==u(ds)
  old=s[0x24f600+d[1]*10:0x24f60a+d[1]*10]
  rec=d[4:16]
  assert old[:2]==rec[:2] and old[3]==rec[4]
  table[i*10:i*10+10]=rec[:3]+rec[4:5]+rec[6:]
  dest=0x1800+24*j if j<32 else 0x1f00+24*(j-32)
  assert dest+24<=0x2000
  palette=d[16:]
  if ds==277:
   # Lift the bronze midtones against the dark stone. Preserve outline and deep shadows.
   def contrast(c):
    rgb=[(c>>k)&31 for k in (0,5,10)]
    if max(rgb)<=4:return c
    return sum(min(31,a+min(8,(a+2)//2))<<k for a,k in zip(rgb,(0,5,10)))
   palette=b''.join(u(contrast(c)) for c, in struct.iter_unpack('<H',palette))
  put(0x240000+dest,palette,0)
  pointers[i*2:i*2+2]=u(dest)
 assert roles[5]==(0x74,266)
 inks=Path('shadectl.bin').read_bytes()
 assert len(inks)==72
 put(0x241b00,inks,0)
 for k,actor in enumerate((0x9e,0x9f,0xa0)):
  pointers[2*actor:2*actor+2]=u(0x1b00+24*k)
 put(0x3f2600,pointers,0)
 # Dedicated Nu alias in the local table keeps the Sanctum Guardian separate.
 assert not any(s[0xc5e00+7*96:0xc5e07+7*96]) and not any(s[0xc4700+23*96:0xc4702+23*96])
 table[960:970]=s[0x24f600:0x24f60a]
 put(0x30f600,table,0)


def eclipsePalette():
 # Recolor only the carapace and leave the animated gate separately indexed.
 base=0x3656ca
 pal=bytearray(s[base:base+210])
 for row in (1,2,6):
  for i in range(15):
   pos=30*row+i*2
   color=word(base+pos)
   r,g,b0=(color&31,color>>5&31,color>>10&31)
   light=(2*r+4*g+b0)//7
   if not color:continue
   nr=min(31,light*2+max(0,r-g))
   ng=max(0,light-5)
   nb=min(31,(light*2)//3)
   pal[pos:pos+2]=u(nr+ng*32+nb*1024)
 put(0x366dc2,pal,0)


def save_strings(base,end):
 tabledata=bytearray()
 top=base+2*len(dialog)
 for line in dialog:tabledata+=u(top&65535);top+=len(line)
 assert len(dialog)<256 and top<=end,hex(top)
 put(base,tabledata+b''.join(dialog),0)
 print('Strings',len(dialog),hex(top))
 dialog.clear()
def build():
 assert not any(s[0x24de00:0x24eff0])
 eclipsePalette()
 assert len(tasks)==35
 tasks.append((0,0,'The fort is safe!\nLucca can use this.\nYou got the Element Aegis!',hx('ca ea')))
 tasks.extend([(0,0,'',b''),(2,0,'The builder is hungry!\nTake his lunch north to\nthe ledge on Mount Emerald.','Thank you for the lunch!\nThe bridge is ready now.'),(0,0,'The shard restored the blade!\nHere is a new Icewyrm!',hx('ca 56'))])
 spriteTable();gear();gates();load_stats();strategy();dream();dialog.clear()
 put(0x1bc100+23*96,s[0xc4700:0xc4717])
 for actor in [96,130]:put(0x1bd900+11*actor,text('Nu').ljust(11,b(239)))
 put(0x3f2400+2*96,s[0xc8b08:0xc8b0a],0)
 p=0x24cce0
 for i in rooms:
  if i==25:
   print('Fixed packets end',hex(p))
   save_strings(0x1ce000,0x1ced00)
   p=0x242e40
  if i==26:p=0x241b50
  if i==27:save_strings(0x23f900,0x240000)
  code=compile_objects(atrium() if i==7 else scripted(i) if i<25 else eclipse(i))
  resume=p
  if i==17:p=0x24ee00
  if i==18:p=0x24a600
  packet=compress(bytes(code))
  print('Slot',i,hex(p),len(packet))
  assert p+len(packet)<(0x24f000 if i==17 else 0x24a800 if i==18 else 0x24dad4 if i<25 else 0x243000 if i==25 else 0x241f00)
  put(0x24cc60+i*2,u(rooms[i][0][0]*14),0)
  put(0x24cca0+i*2,u(p&65535),0)
  assert not any(rom[p:p+len(packet)])
  put(p,packet,0);p+=len(packet)
  if i in (17,18):p=resume
 extra_packets()
 print('Episodes end',hex(p))
 save_strings(0x1bf500,0x1bfe00)
 from coregear12v20 import install
 install(rom)
 from coregear13v20 import extend_gear
 extend_gear(rom)
 from gear14v20 import accessories
 accessories(rom)
 from badges20 import install_badges
 install_badges(rom)
 from food20 import install_food
 install_food(rom)
 # Local Wonder Rock keeps the Rubble sprite. No timed escape.
 put(0x3f2400+2*0x5f,u(0xfd50),0)
 put(0xcfd50,hx('00 00 00 00 fe 02 60 05 00 00 50 00 00 06 00 00 00 06 00 fe ff 00 00 00 00 fe 00 00 06 00 fe ff'),255)
 from journal27 import build_pages
 build_pages()
 assert rom[0xc37d0:0xc3800]==b(255)*48
 put(0xc37d0,u(0x37d2)+text('Release to return.')+b(0),255)
 path=Path('Base36.sfc');path.write_bytes(rom)
 subprocess.run(['asar/asar.exe','actors36.asm',str(path)],check=True)
 print(sha256(path.read_bytes()).hexdigest())
if __name__=='__main__':build()



