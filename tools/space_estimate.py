"""Rough size of what is still missing. zlib is only a stand-in for the SNES packer. args: nds clean.sfc current.sfc"""
import sys,zlib,csv,re
cur=open(sys.argv[3],'rb').read(); a=sys.argv[:]; sys.argv=[a[0],a[1],a[2],'x']
exec(open('D:/ClaudeCode/ChronoTriggerUltimate/tools/ds_rooms.py').read().split("for i in (0,1,2,3,0x111)")[0])
rows=list(csv.DictReader(open('D:/ClaudeCode/ChronoTriggerUltimate/work/ds_rooms.csv')))
m={r['map'] for r in rows};e={r['event'] for r in rows}
z=lambda b:len(zlib.compress(b,9))
M=[files[f'PS_BIN/MapTable/MapTable_{int(i):04d}.dat'] for i in m];E=[files[f'PS_BIN/Atel/Atel_{int(i):04d}.dat'] for i in e]
print(f'maps {len(M)}: raw {sum(map(len,M))} packed ~{sum(map(z,M))}');print(f'events {len(E)}: raw {sum(map(len,E))} packed ~{sum(map(z,E))}')
ff=sum(len(x.group()) for x in re.finditer(rb'\xff{256,}',cur));print('ROM size',len(cur),'runs of 256+ FF bytes total',ff)
half=[sum(len(x.group()) for x in re.finditer(rb'\xff{256,}',cur[o:o+0x400000])) for o in (0,0x400000)];print('free-looking in first/second 4 MiB',half)
