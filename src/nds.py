from pathlib import Path
import struct,collections
data=next(Path().glob('*.nds')).read_bytes()
fnt,sz,fat,fs=struct.unpack_from('<4I',data,64)
files={}
def walk(id=0,path=''):
 p,i,_=struct.unpack_from('<IHH',data,fnt+8*id)
 p+=fnt
 while data[p]:
  l=data[p];p+=1
  name=path+data[p:p+(l&127)].decode('latin1');p+=l&127
  if l&128:
   walk(int.from_bytes(data[p:p+2],'little')&4095,name+'/');p+=2
  else:
   a,b=struct.unpack_from('<II',data,fat+8*i);i+=1
   files[name]=(a,b-a)
walk()
