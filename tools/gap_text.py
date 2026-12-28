"""Read-only: how much DS text is already in the SNES ROM. args: nds clean.sfc current.sfc"""
import sys,struct,re
sys.path.insert(0,'D:/ClaudeCode/ChronoTriggerUltimate/tools')
nds,clean,cur=[open(p,'rb').read() for p in sys.argv[1:4]]
fnt,_,fat,_=struct.unpack_from('<4I',nds,64);files={}
def walk(i=0,path=''):
    p,n,_=struct.unpack_from('<IHH',nds,fnt+8*i);p+=fnt
    while nds[p]:
        l=nds[p];p+=1;name=path+nds[p:p+(l&127)].decode('latin1');p+=l&127
        if l&128: walk(int.from_bytes(nds[p:p+2],'little')&4095,name+'/');p+=2
        else:
            a,b=struct.unpack_from('<II',nds,fat+8*n);n+=1;files[name]=nds[a:b]
walk()
font=files['msg/big/msgcmn.fnt']
codes={int.from_bytes(font[12+2*i:14+2*i],'little'):chr(i) for i in range(32,127)};codes[17]=' / '
def msgs(key):
    d=files['msg/big/'+key+'.msg'];n=int.from_bytes(d[9:12],'little');idx=struct.unpack_from('<%dI'%(4*n),d,16)
    return [''.join(codes.get(c,'{%02x}'%c) for c in d[idx[i+1]:idx[i+2]] if c!=2) for i in range(0,len(idx),4)]
tot=0
for k in sorted(files):
    if k.startswith('msg/big/') and k.endswith('.msg'):
        try:
            m=msgs(k[8:-4]); c=sum(len(re.sub(r'\{..\}','',x)) for x in m); tot+=c
            s=next((re.sub(r'\{..\}','',x) for x in m if len(re.sub(r'\{..\}','',x))>12),'')
            print(f"{k[8:-4]:14} {len(m):5} strings {c:7} chars | {s[:70]!r}")
        except Exception as e: print(k,'ERR',e)
print('total chars',tot)
print('--- bytes changed per 64K bank, clean 4 MiB vs current')
for b in range(64):
    a=clean[b<<16:(b+1)<<16];c=cur[b<<16:(b+1)<<16];d=sum(x!=y for x,y in zip(a,c))
    if d: print(f"{0xC0+b:02X}:{d}",end='  ')
print()
tbl={**{0xa0+i:chr(65+i) for i in range(26)},**{0xba+i:chr(97+i) for i in range(26)},**{0xd4+i:chr(48+i) for i in range(10)},0xef:' ',0xff:' ',0xde:'!',0xdf:'?',0xe0:'/',0xe6:"'",0xe9:'-',0xeb:'.',0xe8:'.'}
def names(rom,n=242,at=0x0c0b5e,w=11): return [''.join(tbl.get(c,'~') for c in rom[at+w*i:at+w*i+w]).strip() for i in range(n)]
a,c=names(clean),names(cur); print('item names changed vs clean:',sum(x!=y for x,y in zip(a,c)),[(x,y) for x,y in zip(a,c) if x!=y][:40]); print('sample SNES',a[1:12],a[189:200])
it=[re.sub(r'\{..\}','',t).strip() for t in msgs('item') if t.startswith('{3e}')]; print('DS item names',len(it),it[:12],it[-60:-40])
same=set(x.strip('~ ').lower().replace(' ','') for x in c); ds=[x for x in it if x]; print('DS names found as-is in the ROM table:',sum(x.lower().replace(' ','') in same for x in ds),'of',len(ds))
