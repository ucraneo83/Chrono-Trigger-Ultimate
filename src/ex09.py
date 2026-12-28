from pathlib import Path
def wrap(s):
 r=bytearray(s)+bytearray([255])*4194304
 r[0xffd5]=0x35;r[0xffd7]=13;r[0xffdc:0xffe0]=b'\xff\xff\0\0'
 r[0x400000:0x410000]=r[:65536]
 return r
def finish(r):
 c=sum(r)&65535
 for j in (0xffdc,0x40ffdc):r[j:j+4]=(65535-c).to_bytes(2,'little')+c.to_bytes(2,'little')
 assert sum(r)&65535==c
 return r
if __name__=='__main__':
 import smoke08 as t
 r=wrap(Path('Actors08.sfc').read_bytes())
 Path('Xtrial.sfc').write_bytes(finish(r))
 t.init(Path('Xtrial.sfc'));t.run(210);t.snap('xtrial0')
 for i in range(5):
  t.tap(3);t.run(84);t.tap(8);t.run(90);t.snap('xtrial'+str(i+1))
 t.finish()
