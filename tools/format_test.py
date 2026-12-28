"""Read-only: do DS event files (Atel) and maps match the SNES originals? args: nds clean.sfc"""
import sys,struct,difflib,collections,hashlib
nds,s=[open(p,'rb').read() for p in sys.argv[1:3]]
fnt,_,fat,_=struct.unpack_from('<4I',nds,64);files={}
def walk(i=0,path=''):
    p,n,_=struct.unpack_from('<IHH',nds,fnt+8*i);p+=fnt
    while nds[p]:
        l=nds[p];p+=1;name=path+nds[p:p+(l&127)].decode('latin1');p+=l&127
        if l&128: walk(int.from_bytes(nds[p:p+2],'little')&4095,name+'/');p+=2
        else:
            a,b=struct.unpack_from('<II',nds,fat+8*n);n+=1;files[name]=nds[a:b]
walk()
W=lambda p:int.from_bytes(s[p:p+2],'little')
def lz(a):
    end=a+2+W(a);shift=11 if s[end]&192 else 12;p=a+2;out=bytearray()
    while p<end:
        m=s[p];p+=1
        for j in range(8):
            if m>>j&1:
                z=W(p);p+=2;off=z&((1<<shift)-1)
                for _ in range((z>>shift)+3):out.append(out[-off])
            else:out.append(s[p]);p+=1
        if p==end and s[p]&63:
            end=a+W(p+1);p+=3;m=s[p];p+=1
            for j in range(8):
                if p>=end:break
                if m>>j&1:
                    z=W(p);p+=2;off=z&((1<<shift)-1)
                    for _ in range((z>>shift)+3):out.append(out[-off])
                else:out.append(s[p]);p+=1
    return bytes(out)
print('sample names',[k for k in files if k.startswith('PS_BIN/Atel/')][:3],[k for k in files if k.startswith('PS_BIN/MapTable/')][:3],[k for k in files if k.startswith('PS_BIN/ChipTable/')][:3])
rows=[];miss=0
for i in range(0x1f0):
    if 0x1c0<=i<0x1d0: continue
    try: a=lz(int.from_bytes(s[(p:=0x3cf9f0+3*W(0x360008+14*i)):p+3],'little')&0x3fffff)
    except Exception: miss+=1;continue
    k=f'PS_BIN/Atel/Atel_{W(0x360008+14*i):04d}.dat'
    if k not in files: miss+=1;continue
    b=files[k]; n=min(len(a),len(b))
    same=sum(x==y for x,y in zip(a,b)); rows.append((i,len(a),len(b),a[0],b[0],same/max(len(a),len(b),1),a==b))
print('compared',len(rows),'missing',miss)
print('same object count',sum(r[3]==r[4] for r in rows),'| same length',sum(r[1]==r[2] for r in rows),'| identical bytes',sum(r[6] for r in rows))
h=collections.Counter(int(r[5]*10) for r in rows);print('positional match deciles',dict(sorted(h.items())))
for r in rows[:12]: print('room %03X snes %5d ds %5d objects %d/%d match %.2f'%r[:6])
# maps
maps={k:v for k,v in files.items() if k.startswith('PS_BIN/MapTable/')}
mp=[]
