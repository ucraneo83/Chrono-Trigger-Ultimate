"""Randomized approach to the three Vortex paths. All maps and movement use Chrono Trigger USA."""
from quiz32 import *
hints=["Three Pterranyx circle the\npeak of Mount Emerald.\nClear the way to the summit.","Three Exiles block the hall.\nDrive them out to find\nthe Reptmark.","Three living jars guard\nthe bridge. Defeat them to\nreach the Steel Ingot.","Two halls lie ahead. Defeat\nthe lone guard and then\nhis allies in the tower."]
for ix,prompt in enumerate(hints):guards[ix]=(*guards[ix][:4],prompt)

# Map, enemy actors, altar code. Entry is (8,12) in every extra room.
extra=[
 (0x02b,(0x71,0x72),''),
 (0x0ff,(0x73,),''),
 (0x130,(0x30,0x0e),''),
 (0x080,(0x53,),''),
 (0x134,(0x57,0x0c),''),
 (0x057,(),'L R R L'),
 (0x164,(),'R L L R'),
 (0x149,(),''),
 (0x1ac,(),'')]
# Itinerary IDs are stored in SRAM. Keep these rows stable across releases.
def itineraries():
 seq=[(7,3,5,0,1),(1,4,6,7,2),(8,5,2,3,0),(3,1,4,8,6),
      (0,4,5,7,2),(5,0,2,1,7),(6,8,1,4,2),(2,3,0,8,6),
      (4,3,5,1,7),(7,6,0,2,4),(1,3,5,0,8),(8,2,6,1,4),
      (0,7,3,5,2),(5,7,3,1,4),(2,0,4,8,6),(6,8,1,3,0)]
 assert len(set(seq))==16
 for row in seq:
  assert len(set(row))==5 and sum(j<5 for j in row)==3
  assert sum(j in (5,6) for j in row)==1 and sum(j in (7,8) for j in row)==1
 return seq
def new_room(i):
 loc,foes,lock=extra[i]
 z=party()
 # Keep route index in $38. Only puzzle input and release state reset.
 z[0][0]=hx('b8 00 f5 db')+setbyte(0x3c,0)+hx('00 b2')
 advance=setbyte(0x3f,0x43)+warp(0x1ec,8,12)
 if foes:
  for j,foe in enumerate(foes):
   z.append(objectCode(b(0x83,foe,4+j,0x8b,8+2*j,9,0x0d,0,0x17,0,0xb2),hx('02 00 33 00')))
  z[0].append(hx('e3 00 d9 08 0c 06 0c 0a 0c d8 10 00')+advance)
 else:
  if lock:
   label='Cathedral' if i==5 else 'Royal Seal'
   act=check(0x3c,5,hx('e8 b0 ad 08')+message('The gate is open!')+advance)
   act+=message(label+'     '+lock+'\nPress the buttons in order.\nThen check the light with A.')+setbyte(0x3c,1)+b(0)
  else:
   act=b''
   for route,(item,name) in enumerate([(0xc3,'Elixir'),(0x59,'Dreamreaper'),(0xc5,'MegaElixir')]):
    act+=check(0x38,route,b(0xca,item)+hx('e8 b0')+message('You found '+name+'!')+advance)
   act+=b(0)
  z.append(objectCode(hx('82 70 8b 08 09 aa 02 00 00 b2'),act))
 return z
def guard_room(i):
 loc,x,actor,goal,_=guards[i]
 z=party()
 z[0][0]=hx('b8 00 f5 db 00 b2')
 # DS Atel 548, 564, 536 and 570. On replay, 553 and 572.
 def actor_at(model,slot,dx,y):
  if i==2:dx,y={3:(-2,9),4:(0,10),5:(2,9)}[slot]
  if i in (1,3):
   dx,y={3:(0,10),4:(3,10),5:(6,10),6:(4,10),7:(7,10),8:(8,12)}[slot]
  return b(0x83,model,slot,0x8b,x+dx,y,0x0d,0,0x17,0,0xb2)
 def add(init):
  z.append(objectCode(init,hx('02 00 33 00')))
 def mix(story,again):
  add(step(36,again)+story)
 off=hx('91 00 b2')
 if i<3:
  for slot,dx,y in [(3,-3,8),(4,0,10 if i==0 else 9),(5,3,8)]:add(actor_at(actor,slot,dx,y))
  if i==0:
   for slot,dx,y in [(6,-2,11),(7,1,8),(8,5,10)]:mix(off,actor_at(0x50,slot,dx,y))
 else:
  add(actor_at(actor,3,0,10))
  add(actor_at(0x30,6,-3,8))
  mix(actor_at(0x2e,7,3,8),actor_at(0x30,7,3,8))
  mix(off,actor_at(0x30,8,0,8))


 victory=guard_gate(i+1) if i<3 else message('All four groups defeated!')+back()
 # Rematches preserve the finished quest and all one-time rewards.
 cleared=step(36,victory)+step(39+i,setbyte(0x3e,goal)+message(['The path to the summit is open.','The way is clear!','You can reach the ingot now.','The bridge is clear!'][i])+back())+back()
 if i in (1,3):x=9
 z[0].append(b(0xe3,0,0xd9,x,13,x-2,13,x+2,13,0xd8,0x10,0)+cleared)
 return z
def watch_room(cleared=False):
 z=party()
 z[0][0]=hx('b8 00 f5 db 00 b2')
 # Read the current leader after combat, including parties without Crono.
 loop=hx('ad 01 20 08')+b''.join(b(0x12,8,i,0,5,0x22,i,9,10) for i in range(7))
 gate=setbyte(0x3f,44)+warp(0x1ec,8,13)
 def at(k,value,body):return b(0x12,k,value,0,len(body)+1)+body
 loop+=at(9,15,at(10,8,gate))
 loop+=b(0x11,len(loop)+1)
 if cleared:
  z[0][0]=hx('b8 00 f5 db 00')+loop
 else:
  z.append(objectCode(hx('83 7c 03 8b 0a 0b 0d 00 17 00 b2'),hx('02 00 33 00')))
  z[0].append(hx('e3 00 d9 08 0d 06 0d 0a 0d d8 10 00')+message('Take the stairs on the right.')+hx('e3 01')+loop)
 return z
def extra_packets():
 p=0x21f540
 for i,(loc,_,_) in enumerate(extra):
  if i==8:
   put(0x24b480+2*i,u(loc*14),0)
   put(0x24b4a0+2*i,u(shared&65535),0)
   continue
  if i==7:shared=p
  packet=compress(bytes(compile_objects(quiz_room() if i==7 else new_room(i))))
  put(0x24b480+2*i,u(loc*14),0)
  put(0x24b4a0+2*i,u(p&65535),0)
  assert p+len(packet)<=0x220000,hex(p+len(packet))
  put(p,packet,0);p+=len(packet)
 for i,(loc,*_) in enumerate(guards):
  packet=compress(bytes(compile_objects(guard_room(i))))
  put(0x24b480+2*(i+9),u(loc*14),0)
  put(0x24b4a0+2*(i+9),u(p&65535),0)
  assert p+len(packet)<=0x220000,hex(p+len(packet))
  put(p,packet,0);p+=len(packet)
 print('Guard end',hex(p))
 p=0x25fc00
 packet=compress(bytes(compile_objects(punishment())))
 put(0x24b49a,u(0x130*14),0)
 put(0x24b4ba,u(p&65535),0)
 assert p+len(packet)<=0x260000 and not any(rom[p:p+len(packet)])
 put(p,packet,0);p+=len(packet)
 for i,(first,*_) in enumerate(routes):
  put(0x24b4c0+2*i,b(*rooms[first][0][1:3]),0)
  put(0x24b4c8+i,b(first),0)
 seq=itineraries()
 put(0x24b500,b(*(32+seq[j][i] for i in range(5) for j in range(16))),0)
 p=0x25fd40
 packet=compress(bytes(compile_objects(watch_room())))
 put(0x24b4bc,u(p&65535),0)
 assert p+len(packet)<=0x260000
 put(p,packet,0)
 p+=len(packet)
 packet=compress(bytes(compile_objects(watch_room(cleared=True))))
 put(0x24b49e,u(0x207a),0)
 put(0x24b4be,u(p&65535),0)
 assert p+len(packet)<=0x260000
 put(p,packet,0)
 print('Passages',hex(p),seq)







