from core32 import put,b,hx,u,text,Path
def extend_gear(rom):
 data=Path('ds13.bin').read_bytes()
 assert len(data)==70 and data[-4:]==hx('22 0a 02 14')
 put(0xc4636,data[-4:],255)
 desc=0xc4684
 for n,(title,line) in enumerate([
 ('RegalPlate','Stam and M Def +10'),
 ('Regal Gown','Cuts damage by 1 third'),
 ('Elem.Aegis','Nulls elements'),
 ('ShadowRobe','M Def +20 and Barrier'),
 ('MasterCrwn','Damage up. Status guard'),
 ('AngelTiara','Haste. Status guard')]):
  idx=232+n
  rec=data[11*n:11*n+11]
  assert rec[3:7]==hx('04 00 02 00') and rec[9:]==bytes(2)
  # Gown uses the damage hook instead of DS-only effect 39.
  put(0xc4670+3*n,rec[:3] if n!=1 else hx('5a 00 00'),255)
  put(0xc4640+6*n,rec[3:4]+rec[5:10],255)
  put(0xc0b5e+11*idx,b(0x28 if n<4 else 0x27)+text(title).ljust(10,b(239)),239)
  put(0x3fb310+idx*2,u(0xb503 if n<4 else 0xb4fc))
  put(0xc2eb1+idx*2,u(desc&65535))
  msg=text(line)+b(0)
  put(desc,msg,255);desc+=len(msg)
 assert desc<=0xc4700
 print('Description end',hex(desc),'cache',rom[0x29973:0x29977].hex())


