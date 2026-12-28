"""The Arena's hall as played, second part: the merchant, setting the monster free (new smidges come in), the door to the End of Time, the door to the title screen: t_hall2.py"""
import sys;from pathlib import Path
R=Path(__file__).resolve().parents[1];src=(R/'tests'/'t_hall.py').read_text(encoding='utf8');i=src.index('e.field()');sys.argv=sys.argv[:1];exec(compile(src[:i],'t_hall','exec'))       # its helpers
def start(form,flags,var0e):
    for a in [*range(VAR,VAR+4),*range(REC,REC+27),*range(0x101d4,0x101df),*range(ITEMS,ITEMS+11)]:w[a]=0
    w[VAR+1]=flags;w[VAR+3]=var0e;w[VAR+4]=0x1f;w[REC]=form;w[REC+20]=1;w[ITEMS:ITEMS+8]=bytes([1]*8);e.warp(667,16,13,220)
e.field();MASTER,BOSS,SHOP=8,9,10
start(1,0x0f,1);w[0x2c53]=0xd0;w[0x2c54]=7;w[0x2c55]=0;gold=lambda:u(0x2c53)|w[0x2c55]<<16;print('merchant at',at(SHOP))
beside(SHOP,'D');e.keep();check(talk(screen,20),'the merchant');e.run(90);e.keep();g=gold();n=bytes(w[ITEMS:ITEMS+8])
e.tap('A',wait=40)                                         # Slops, 100 G
for k in ('DOWN','DOWN','A'):e.tap(k,wait=40)                # Seafang, 200 G
e.keep();e.tap('B',wait=90);e.keep()
if screen():e.tap('B',wait=90)
e.tap('A',wait=60);e.run(40,'DOWN');e.run(30);m=list(w[ITEMS:ITEMS+8]);check(g-gold()==300 and m==[2,1,2,1,1,1,1,1],f'bought: {g} -> {gold()} G, items {m}')
beside(MASTER,'L');check(talk(screen,20),'the stable');e.run(100)
for k in ('DOWN','DOWN','A'):e.tap(k,wait=30)
e.keep()
for k in ('UP','A'):e.tap(k,wait=60)                       # the hand begins at No
e.keep()
for _ in range(8):
    if not screen():break
    e.tap('A',wait=60)
e.run(330);e.keep()
for i in range(60):                                          # the gate opens, the monster goes, the hall anew
    if w[0x11f]==1 and not w[VAR+1]&0x10:break
    e.run(20)
e.run(60);e.keep();print('record after',w[REC],'flags',hex(w[VAR+1]),'var 0B',hex(w[VAR]))
check(w[REC]==0,'set free')
check(w[0x11f]==1,'one can walk again');beside(MASTER,'L');r=talk(lambda:at(16)[1]<330,60);e.run(60);talk(quiet,40);e.keep();check(r,f'new smidges come in {[at(o) for o in range(16,20)]}')
start(1,0x0f,1);before=e.save()
leave=lambda:(go(56,222),e.run(40,'LEFT'),e.run(30),e.run(5,'A'),e.run(110),e.keep(),e.tap('A',wait=30))       # the rug, A, Yes
x=e.room();leave()
for i in range(60):
    if e.room()!=x:break
    e.run(20)
e.run(120);e.keep();check(e.room()==0x1d0,f'the door leads to the End of Time (room {e.room():x})')
e.load(before);start(1,0x0f,3);leave()
for i in range(40):
    e.run(20)
    if i in(3,12,25,39):e.keep()
check(any(max(bytes(r)) for r in e.rgb()[2]),'back at the title');e.keep()
e.contact('t_hall2',5);print('PASS' if not bad else 'FAIL',bad);sys.exit(bool(bad))
