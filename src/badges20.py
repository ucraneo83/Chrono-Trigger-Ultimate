from core32 import b,u,put,Path,text
def install_badges(rom):
 ds=Path('ds17.bin').read_bytes()
 assert ds==bytes.fromhex('4000803204000200040000000000040002000800')
 # Eight consecutive records. Keep original technique names and description data intact.
 put(0xc4518,rom[0xc44bc:0xc44d4]+ds[:4]+ds[10:14],255)
 put(0xc4538,rom[0xc44d4:0xc44ec]+ds[4:5]+ds[6:9]+ds[14:15]+ds[16:19],255)
 p=0xc45b8
 for j,(title,line) in enumerate([('ValorCrest','Crit +25. Counter 50%'),('ChampBadge','Boost Masamune. Half MP')]):
  assert len(title)==10
  put(0xc4558+j*11,b(0x29)+text(title),255)
  put(0xc45b4+j*2,u(p&65535),255)
  data=text(line.rstrip('%'))+(b(0xed) if line.endswith('%') else b'')+b(0)
  put(p,data,255);p+=len(data)
 assert p<=0xc4600
 assert not any(rom[0x24b000:0x24b200])


