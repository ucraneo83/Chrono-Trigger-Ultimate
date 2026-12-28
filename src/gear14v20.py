from core32 import b,put,Path,text,u
def accessories(rom):
 data=Path('ds14.bin').read_bytes()
 assert len(data)==60
 assert not any(rom[0x1cfe00:0x1d0000])
 ptr=0xc36f4
 for i,(idx,title,desc) in enumerate([
 (238,'Nu Arcana','May leave a foe at 1 HP'),
 (239,'Sky Mirror','Counter except Lightning'),
 (240,'Sea Mirror','Counter except Water'),
 (241,'Sun Mirror','Counter except Fire'),
 (123,'DarkMirror','Counter except Shadow'),
 (188,'War Mirror','Counter except physical')]):
  rec=data[i*10:i*10+10]
  assert rec[:4]==(bytes.fromhex('40008019') if i else bytes(4))
  put(0xc44bc+4*i,rec[:4],255)
  put(0xc44d4+4*i,rec[4:5]+rec[6:9],255)
  put(0xc0b5e+idx*11,b(0x29)+text(title).ljust(10,b(239)),239)
  put(0x3fb310+2*idx,u(0xb509))
  put(0xc2eb1+2*idx,u(ptr&65535))
  msg=text(desc)+b(0);put(ptr,msg,255);ptr+=len(msg)
 assert ptr<0xc3800

