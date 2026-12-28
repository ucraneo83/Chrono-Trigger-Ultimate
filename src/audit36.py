from pathlib import Path
from roster20 import roles
from guards20 import guards
from journal27 import steps,held
from core20 import text
from hashlib import sha256
r=Path('Native36.sfc').read_bytes()
s=Path('Chrono Trigger (USA).sfc').read_bytes()
d=Path('shades.bin').read_bytes()
assert r[0xc4700:0xc7000]==s[0xc4700:0xc7000]
assert r[0x24f600:0x250000]==s[0x24f600:0x250000]
assert {ds for _,ds in roles}==set(range(260,296))-{263}
for actor,ds in roles+[(0x5f,263)]:
 base=0x1b8000 if (actor,ds)==(0x74,266) else 0x1bc100
 off=base+23*actor
 assert r[off:off+23]==d[24*(ds-252):24*(ds-252)+23],(actor,ds)
for i,(_,_,a,goal,_) in enumerate(guards):
 assert held(39+i)==held(goal)
 k=0x1bd900+11*a
 assert r[k:k+11].rstrip(b'\xef')==text(['Pterranyx','Exile','Jackpot','Deathguard'][i])
 assert r[0x7d8000+(39+i)*256+48:0x7d8000+(39+i)*256+72].rstrip(b'\0')==text(steps[39+i][1])
assert len(steps)==43
print('36 DS battle records, original tables, four guard names and four journal pages PASS')
print(sha256(r).hexdigest())
