from core32 import Path,b,text,u,put
def install_food(rom):
 ds=Path('ds18.bin').read_bytes()
 names=['SmokedMeat','DriedMush.','Sweet Ban.','Mill.Fruit','SongbrdEgg']
 lines=['Restores 250 HP','Cures status in battle','Restores 20 MP','Restores 150 HP','Restores 40 MP']
 assert len(ds)==50
 prim=bytearray(rom[0xc05cc:0xc05cc+4*54]+bytes(8))
 sec=bytearray(rom[0xc0abc:0xc0abc+3*54]+bytes(6))
 target=bytearray(rom[0xc1bb5:0xc1bb5+56])
 labels=rom[0xc4558:0xc456e];ptrs=rom[0xc45b4:0xc45b8]
 addr=0xcfe86
 for i,base in enumerate([2,10,4,2,5]):
  rec=ds[10*i:10*i+10]
  assert rec[4:]==(b(148,0,0,0,128,0) if i==1 else b(150,0,0,0,128,0))
  prim+=rec[:4]
  sec+=b(rec[4]&0x86,0,0)
  target+=b(target[base])
  labels+=b(0xff)+text(names[i]).ljust(10,b(239))
  ptrs+=u(addr&65535)
  d=text(lines[i])+b(0)
  put(addr,d,255);addr+=len(d)
 assert len(labels)==77 and addr<=0xcff00
 put(0xcfd70,labels,255);put(0xcfe78,ptrs,255)
 assert len(sec)==183 and len(prim)==244 and len(target)==61
 put(0xcff30,sec,255)
 put(0xcfe60,prim[-20:],255)
 put(0x24b300,prim,0)
 put(0x24b400,target,0)

