import sys
src=open('D:/ClaudeCode/ChronoTriggerUltimate/tools/ds_rooms.py').read().split("for i in (0,1,2,3,0x111)")[0]
exec(src)
S=lambda i:s[0x360000+14*i:0x36000e+14*i]
for name,db,sb in (('music',0,0),('tiles12',10,1),('tiles3',4,2),('palette',5,3)):
    hit=sum(rec(i)[db]==S(i)[sb] for i in range(495)); old={S(i)[sb] for i in range(495)}; new=[rec(i)[db] for i in range(512,669)]
    print(f"{name:8} same as SNES in {hit}/495 shared rooms | DS-only rooms with a value the SNES rooms never use: {sum(v not in old for v in new)} {sorted({hex(v) for v in new if v not in old})}")
