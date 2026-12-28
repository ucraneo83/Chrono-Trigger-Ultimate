"""Align DS events with SNES events on a fixed sample. args: nds clean.sfc"""
import sys,difflib,random,time,io,contextlib
sys.argv=[sys.argv[0]]+sys.argv[1:3]
src=open('D:/ClaudeCode/ChronoTriggerUltimate/tools/format_test.py').read().split("print('sample names'")[0]
exec(src)
random.seed(1);t=time.time();rows=[];ops=__import__('collections').Counter()
ids=[i for i in range(0x1f0) if not 0x1c0<=i<0x1d0];random.shuffle(ids)
for i in ids:
    if time.time()-t>40 or len(rows)>=80:break
    e=W(0x360008+14*i);p=0x3cf9f0+3*e;a=lz(int.from_bytes(s[p:p+3],'little')&0x3fffff);b=files[f'PS_BIN/Atel/Atel_{e:04d}.dat']
    if not 200<len(a)<2600 or a[0]!=b[0]:continue
    a2,b2=a[1+32*a[0]:],b[1+32*b[0]:]
    m=difflib.SequenceMatcher(None,a2,b2,autojunk=False);same=sum(x.size for x in m.get_matching_blocks())
    for tag,i1,i2,j1,j2 in m.get_opcodes():
        if tag=='insert':ops['insert '+b2[j1:j2][:4].hex(' ')]+=1
        elif tag!='equal':ops[f'{tag} {i2-i1}->{j2-j1}']+=1
    rows.append((i,len(a2),len(b2),same/len(a2)))
rows.sort(key=lambda r:r[3]);print(len(rows),'rooms aligned; share of SNES script bytes found in order in DS:  min %.2f median %.2f max %.2f'%(rows[0][3],rows[len(rows)//2][3],rows[-1][3]))
print('rooms >= 95%:',sum(r[3]>=.95 for r in rows)); print('commonest differences',ops.most_common(14)); print('weakest',[(hex(r[0]),round(r[3],2)) for r in rows[:6]])
