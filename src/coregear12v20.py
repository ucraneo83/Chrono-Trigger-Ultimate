from core32 import text,put,b,u,hx,Path
def install(rom):
 data=Path('ds12.bin').read_bytes()
 assert len(data)==44 and not any(rom[0x1cf900:0x1cfe00])
 desc=0xc44f0
 for n,(idx,title,about) in enumerate([(29,'DragonMail','Power +10'),(30,'Rept.Dress','Magic +10'),(44,'Dragonhead','Power +5'),(45,'Rept.Tiara','Magic +5')]):
  rec=data[11*n:11*n+11]
  assert rec[1:5]==bytes(4) and rec[9:]==bytes(2)
  put(0xc44b0+3*n,rec[:3],255)
  put(0xc06a4+6*idx,rec[3:4]+rec[5:10],0)
  a=0xc0b5e+idx*11
  assert not rom[a+1:a+11].strip(b(239))
  put(a,b(0x28 if n<2 else 0x27)+text(title).ljust(10,b(239)))
  put(0xc2eb1+2*idx,u(desc&65535))
  line=text(about)+b(0);put(desc,line,255);desc+=len(line)
 shop=0xc2c6d+18*2
 old=0xc0000+int.from_bytes(rom[shop:shop+2],'little')
 goods=rom[old:old+13]
 assert goods==hx('56 1b 2a 57 3a 4a be bf c1 c6 c7 c8 00')
 put(shop,u(0x4570))
 put(0xc4570,b(29,30,44,45)+goods,255)

 for idx in [29,30,44,45]:
  off=0x3fb310+idx*2
  assert rom[off:off+2]==u(0xb4f5)
  put(off,u(0xb503 if idx<44 else 0xb4fc))
