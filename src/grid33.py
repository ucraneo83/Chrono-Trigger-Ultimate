from grid29 import encode,expand,shift
# Scene, campaign stage, record, camera, translation from source to SNES.
rooms=[
 (564,42,0x1db4,(2,2,28,15),4,2),
 (570,44,0x1dc2,(2,2,28,15),4,2),
 (572,None,0x1dd0,(4,2,19,15),-36,-30),
 (536,43,0x1dde,(0,0,15,16),-18,-35),
 (548,41,0x205e,(12,0,28,18),11,-12),
 (553,None,0x206c,(15,1,30,15),15,-45),
 (569,46,0x207a,(4,2,19,15),-36,2)]
def adapt(z,n,dx,dy):
 if n in (564,570):
  from floor33 import battlefield
  return battlefield(shift(z),n)
 assert z[:2]==b'\xff\x8f'
 def slide(v,pad):
  result=[pad]*4096
  for y in range(64):
   for x in range(64):
    if 0<=x+dx<64 and 0<=y+dy<64:result[(y+dy)*64+x+dx]=v[y*64+x]
  return result
 if n==536:
  z=bytearray(z)
  for x,y in [(26,49),(27,49),(28,49),(27,50),(28,50)]:
   z[4102+y*64+x]=z[4102+48*64+25]
  # Clear the unused pickup marker and continue the treeline over the cropped ladder.
  z[4102+46*64+27]=29
  z[6+38*64+20]=0
  z[4102+38*64+20]=0x1e
  z[6+49*64+23]=0
  z[4102+49*64+23]=0x21
  z[6+50*64+21]=0
  for y in (41,42):
   for x in (20,21):z[4102+y*64+x]=0x15
  for y in range(37,43):
   z[6+y*64+29]=0xb0 if y==42 else 0
   z[4102+y*64+29]=z[4102+y*64+28]
  for y in (38,39,40,41,42):
   for x in (18,19):
    z[6+y*64+x]=0
    z[4102+y*64+x]=0x1e
  for y in range(35,54):
   for x in (32,33):
    a=y*64+x
    z[6+a]=(0xc2 if y%2==0 else 0xb4)
    z[4102+a]=29
    z[8198+a]=0
 if n==569:
  z=bytearray(z)
  for y in (13,14):
   for k in range(3):
    a=6+4096*k+64*y+40
    z[a:a+16]=z[a-64:a-48]
 if n==572:
  z=bytearray(z)
  for y in range(45,64):
   for k in range(3):
    a=6+4096*k+64*y+40
    z[a:a+16]=z[a-64:a-48]
 out=bytearray(z[:6])
 for i in range(3):
  a=z[6+4096*i:6+4096*(i+1)]
  out+=bytes(slide(a,a[0]))
 props=slide(expand(z),bytes([5,128,1]))
 if n==536:
  for x,y in [(26,49),(27,49),(28,49),(27,50),(28,50)]:props[(y+dy)*64+x+dx]=bytes([0,0,1])
  props[11*64+9]=bytes([0,0,1])
  props[3*64+2]=bytes([4,0,1])
  props[14*64+5]=bytes([4,0,1])
  for y in range(2,8):
   props[y*64+11]=props[y*64+10]
   for x in (0,1):props[y*64+x]=bytes([4,0,1])
  for y in range(19):
   for x in (14,15):props[y*64+x]=bytes([5,0,1])
  # Match the ripples across the old room boundary and fade the foam at the falls.
  for y in range(2,10):
   for x in range(3 if y<5 else 2):
    i=y*64+x
    if y==9 and x==0:continue
    out[6+i]=0
    out[4102+i]=0x15
    props[i]=bytes([6,0,1])
  for y in range(2,8):
   i=y*64+11
   out[6+i]=[0xb0,0xc0,0xd0,0xdb,0xb0,0xc0][y-2]
   out[4102+i]=out[4102+i-1]
   props[i]=bytes([5,0,1])
   out[6+i+1]=0xc2 if y%2 else 0xb4
   props[i+1]=bytes([5,0,1])
   out[6+i+2]=0xb4 if y%2 else 0xc2
   props[i+2]=bytes([5,0,1])
  for y in range(13,17):
   for x in range(5):
    i=y*64+x
    out[6+i]=0
    out[4102+i]=0x15
    props[i]=bytes([6,0,1])
  for y in (13,14,15,16):
   i=64*y+5
   out[4102+i]=0x11
   props[i]=bytes([4,0,1])
  out[4102+12*64]=0x15
  props[12*64]=bytes([6,0,1])
 if n in (569,572):
  for y in range(15,34):props[64*y+4:64*y+20]=[bytes([5,128,1])]*16
  for x in range(7,10):props[14*64+x]=bytes([1,128,1])
 out+=encode(props)
 assert expand(out)==props
 return bytes(out)
def install(r):
 from core20 import compress,u
 from pathlib import Path
 import io
 src=io.BytesIO(Path('rooms32.bin').read_bytes())
 p=0x7c0000
 for j,(n,stage,off,camera,dx,dy) in enumerate(rooms):
  z=src.read(20)
  assert int.from_bytes(z[8:10],'little')==n
  dat=src.read(int.from_bytes(src.read(2),'little'))
  a=0x360000+off;idx=220+j
  assert r[a:a+14]==bytes([255 if j<4 else 0])*14
  r[a:a+14]=z[:2]+bytes([z[4],z[6]])+u(idx)+bytes(2)+u(144)+bytes(camera)
  if stage:
   k=0x24b440+2*stage
   r[k:k+2]=u(off)
  mp=compress(adapt(dat,n,dx,dy));q=0x361e00+3*idx
  assert not any(r[q:q+3]) and all(x==255 for x in r[p:p+len(mp)])
  r[q:q+3]=p.to_bytes(3,'little')
  r[p:p+len(mp)]=mp;p+=len(mp)
 assert p<=0x7d0000 and not src.read()
 print('Map bank remaining',0x7d0000-p)













