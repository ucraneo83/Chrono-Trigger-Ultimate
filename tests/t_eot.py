"""The way into the Arena from the End of Time as played, and back: t_eot.py"""
import sys;from pathlib import Path
R=Path(__file__).resolve().parents[1];src=(R/'tests'/'t_hall.py').read_text(encoding='utf8');i=src.index('e.field()');sys.argv=sys.argv[:1];exec(compile(src[:i],'t_hall','exec'))
room=lambda:e.room() if e.room()!=0x1c0 else 512+w[0x1016f]
e.field();b=e.save()
def visit(story,eras,want):
    e.load(b);w[0x10000]=story;w[0x1010f]=eras
    for a in [*range(VAR,VAR+4),*range(REC,REC+27),*range(0x101d4,0x101df),*range(ITEMS,ITEMS+11)]:w[a]=0
    e.warp(0x1d0,27,18,260);talk(lambda:w[0x11f]==1 and quiet(),30);e.keep();go(27*16+8,16*16+9,tol=3);e.run(30);e.keep()
    for t in range(4):
        e.run(6,'A');e.run(70);e.keep()
        if e.room()==0x1c0:break
    e.run(480 if want else 60);e.keep();check((room()==667)==want,f'story {story:02X}, eras {eras:02X}: room {room()} at {at()}');return room()==667
visit(0x40,0x1f,False)
if visit(0x60,0x1f,True):
    check(talk(lambda:w[VAR+1]&4,220),'the first visit is played');e.run(60)
    for _ in range(30):
        if quiet():break
        e.tap('A',wait=20)
    print('0E',hex(w[VAR+3]));go(56,222)if False else None
    w[VAR+1]|=8;w[VAR]=1;w[REC]=1
    e.warp(667,16,13,200);go(56,222);e.run(40,'LEFT');e.run(30);e.run(6,'A');e.run(110);e.keep();e.tap('A',wait=30)
    for t in range(60):
        if room()==0x1d0:break
        e.run(10)
    for t in range(120):                                      # through time, then the landing
        if t>48 and w[0x11f]==1:break
        e.run(10)
    e.run(20);y=at();e.run(24,'DOWN');e.run(4);z=at();e.keep();check(room()==0x1d0 and z!=y,f'back at the End of Time, walking: room {room():x} from {y} to {z}, 0E {w[VAR+3]:02X}')
e.contact('t_eot',6);print('PASS' if not bad else 'FAIL',bad);sys.exit(bool(bad))
