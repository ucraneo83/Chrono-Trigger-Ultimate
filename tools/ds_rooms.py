"""Read-only: DS room table (ARM9 0x59E04, 20-byte records) vs SNES location table. args: nds clean.sfc out.csv"""
import sys,struct,collections,hashlib,csv
src=open('D:/ClaudeCode/ChronoTriggerUltimate/tools/format_test.py').read().split("print('sample names'")[0]
out=sys.argv[3]; exec(src)
u=lambda b,i:struct.unpack_from('<I',b,i)[0]
def blz(z):
    n=u(z,len(z)-8);end=len(z)-(n&0xffffff);p=len(z)-(n>>24);o=bytearray()
    while p>end:
        p-=1;flag=z[p]
        for j in range(7,-1,-1):
            if p<=end:break
            if flag>>j&1:
                p-=2;k=int.from_bytes(z[p:p+2],'little')
                for _ in range(3+(k>>12)):o.append(o[-3-(k&4095)])
            else:p-=1;o.append(z[p])
    return z[:end]+o[::-1]
p=u(nds,32);arm=blz(nds[p:p+u(nds,44)])
rec=lambda i:arm[0x59e04+20*i:0x59e18+20*i]
for i in (0,1,2,3,0x111): print('DS',rec(i).hex(' '),'| SNES',s[0x360000+14*i:0x36000e+14*i].hex(' '))
same=collections.Counter()
for i in range(495):
    d,a=rec(i),s[0x360000+14*i:0x36000e+14*i]
    q=struct.unpack('<10H',d); 
    for n,v in (('music',a[0]),('tiles12',a[1]),('tiles3',a[2]),('pal',a[3]),('map',a[4]|a[5]<<8),('event',a[8]|a[9]<<8)):
        for f in range(8):
            if q[f]==v: same[(n,f)]+=1
best={n:max(((c,f) for (m,f),c in same.items() if m==n)) for n in ('music','tiles12','tiles3','pal','map','event')}
print('field match (hits of 495, DS word index):',best)
use=lambda r,n:struct.unpack('<10H',r)[best[n][1]]
old={n:{use(rec(i),n) for i in range(495)} for n in best}
new=range(512,669); rows=[]
for i in new:
    r=rec(i); v={n:use(r,n) for n in best}; mk=f"PS_BIN/MapTable/MapTable_{v['map']:04d}.dat"; ek=f"PS_BIN/Atel/Atel_{v['event']:04d}.dat"
    ev=files.get(ek,b''); rows.append([i,v['map'],v['event'],v['tiles12'],v['tiles12'] in old['tiles12'],v['pal'],v['pal'] in old['pal'],v['music'],v['music'] in old['music'],len(files.get(mk,b'')),len(ev),ev[0] if ev else 0])
csv.writer(open(out,'w',newline='')).writerows([['room','map','event','tileset','tileset_in_original_rooms','palette','palette_in_original_rooms','music','music_in_original_rooms','map_bytes','event_bytes','objects']]+rows)
print('DS-only rooms',len(rows),'distinct maps',len({r[1] for r in rows}),'distinct events',len({r[2] for r in rows}),'event bytes',sum({r[2]:r[10] for r in rows}.values()))
print('rooms whose tileset is used by original rooms:',sum(r[4] for r in rows),'palette:',sum(r[6] for r in rows),'music:',sum(r[8] for r in rows)); print('new tilesets',sorted({r[3] for r in rows if not r[4]}),'new palettes',sorted({r[5] for r in rows if not r[6]}))
