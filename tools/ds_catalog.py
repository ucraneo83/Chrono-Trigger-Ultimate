"""Read-only catalogue of the DS cartridge. Usage: ds_catalog.py <rom.nds>"""
import sys,struct,collections,hashlib
data=open(sys.argv[1],'rb').read()
fnt,_,fat,_=struct.unpack_from('<4I',data,64); files={}
def walk(i=0,path=''):
    p,n,_=struct.unpack_from('<IHH',data,fnt+8*i); p+=fnt
    while data[p]:
        l=data[p];p+=1;name=path+data[p:p+(l&127)].decode('latin1');p+=l&127
        if l&128: walk(int.from_bytes(data[p:p+2],'little')&4095,name+'/');p+=2
        else:
            a,b=struct.unpack_from('<II',data,fat+8*n);n+=1;files[name]=data[a:b]
walk()
print('files',len(files),'code',data[12:16])
d=collections.defaultdict(list)
for k in files:
    q=k.split('/'); d['/'.join(q[:-1][:3])].append(k)
for k in sorted(d): print(f"{k or '(root)':44} {len(d[k]):5} files {sum(len(files[f]) for f in d[k]):9} bytes  distinct {len({hashlib.md5(files[f]).digest() for f in d[k]})}")
print('--- message-like'); 
for k in sorted(files):
    if any(s in k.lower() for s in ('msg','mes','ms','text','.txt','word','name')) and len(files[k]): print(k,len(files[k]),files[k][:24].hex(' '))
