"""The whole game in story order by the pad: story.py [first step] [last step]. Steps stand in STEPS; after each one the state of the emulator is kept in work/play, so any step can be played again.
Every text window is photographed when it is full; the sheets work/shots/play_<step>_<n>.png are to be looked at. No memory is changed but the party's hit points and strength in fights (play.py, strong)."""
import sys,os,time,shutil;from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'tests'),str(R/'src'/'dsport')]
from play import *
KEEP=R/'work'/'play'
class Story(Play):
    def __init__(s,rom='build/msu/Chrono Trigger - Ultimate.sfc'):super().__init__(rom);s.sheets=0;s.name='';s.old=None;s.strong=True;s.pick=0;s.nudge=False;s.stopif=None;s.most=int(os.environ.get("MOST","45000"))
    # ---- pictures
    def rows(s,a,b):
        """raw bytes of picture rows a to b (quick to compare)"""
        d,w,h,q=s.e.pic;return d[a*q:b*q]
    def window(s):return bool(s.w[0x126])                                          # 7E0126: a text window is open
    def naming(s):
        """the screen where a name is entered: a frame in the middle, black at the sides"""
        w,h,p=s.e.rgb();line=lambda y:{p[y][3*x:3*x+3] for x in range(56,200,8)}
        return any(len(line(y))==1 and max(p[y][3*60:3*60+3])>60 for y in range(69,76)) and all(max(p[y][3*x:3*x+3])<8 for y in range(20,200,20) for x in (8,16,240,250))
    def look(s):
        """keeps the picture of a text window once it stands still and is new"""
        if not s.window():return False
        a=None;same=0
        for i in range(90):                                                       # the text area must stand still for a while: letters come one by one, with pauses
            top=s.line(8) and s.line(87);b=s.rows(14,82) if top else s.rows(140,208) if s.line(136-1) or s.line(136) else None;s.e.run(9)
            if not s.window():return True
            same=same+1 if b is not None and b==a else 0;a=b
            if same>2:break
        if a!=s.old and s.window():s.old=a;s.photo()
        return True
    def line(s,y):
        """a straight line across the picture near row y: the frame of a window"""
        d,w,h,q=s.e.pic;n=4 if s.e.fmt==1 else 2
        return any(len({d[r*q+n*x:r*q+n*x+n] for x in range(24,232,8)})==1 and d[r*q+n*24:r*q+n*24+n]!=bytes(n) for r in range(max(0,y-3),y+4))
    def photo(s):
        s.e.keep()
        if len(s.e.sheet)>=24:s.flush()
    def flush(s):
        if s.e.__dict__.get('sheet'):s.e.contact(f'play_{s.name}_{s.sheets}',6);s.sheets+=1
    def settle(s,limit=1500,answer=None):
        """texts and scenes to their end, fights won, until the player has the controls again"""
        n=quiet=mute=0;r=s.room()
        while n<limit:
            if s.stopif and s.stopif():return
            if s.e.frame>s.until+8000:raise Stuck(f'scene without end at {s.cell()} in room {s.room():X}, 11F {s.w[0x11f]:02X} 126 {s.w[0x126]:02X} 136 {s.w[0x136]:02X} 159 {s.w[0x159]:02X}')
            if s.room()!=r:s.enter_wait();r=s.room();s.photo()
            if s.fight():s.photo();s.win();s.photo();continue
            if s.control():
                quiet+=1
                if quiet>3:return
                s.e.run(4);n+=1;continue
            quiet=0
            if s.look():
                for _ in range(s.pick):s.e.tap('DOWN',wait=6)                       # pick: which answer, 0 the first; no effect where there is no question
                s.e.tap('A',wait=8)
            elif s.naming():s.photo();s.e.tap('START',wait=40)
            elif s.w[0x117]&0x40 and not s.outside():                                  # a shop: a look, then out again
                s.e.run(60)
                if s.w[0x117]&0x40 and not s.naming():s.photo();s.e.run(8,'B');s.e.run(60)
            else:
                s.e.run(12);mute+=1
                if s.nudge and mute>8 and mute%4==0:s.e.tap('A',wait=8)                 # something that goes on until A is pressed (the dance at Ioka)
                if mute>4 and mute%5==0 and s.outside() and s.walks():return            # on a world map he can walk again
                if mute>30 and mute%8==0:s.e.run(8,'B');s.e.run(40)           # the menu to change the party waits for an answer
                if mute%25==24 and mute<160:s.photo()                                          # a long scene without a text, or a film: a picture every five seconds
                n+=1;continue
            n+=1;mute=0
        raise Stuck(f'no controls after {limit} looks, room {s.room():X}, story {s.story():02X}')
    def people(s):
        """everybody who stands in the room and is not of the party"""
        w=s.w;party={s.leader(),s.W(0x199),s.W(0x19b)};return [k for k in range(w[0x12000]) if 2*k not in party and w[0x1100+2*k]==4 and w[0x1a81+2*k]&1 and s.stands(k)[0]<64]
    def everybody(s):
        """talks to all who can be reached"""
        r=s.room()
        for k in s.people():
            if s.room()!=r:return
            s.until+=5000
            s.patience=14;s.shy=True                                               # no pushing at doors to get to somebody
            try:s.talk(k,tries=5)
            except Stuck as no:print('   ',no,flush=True);continue
            finally:s.patience=80;s.shy=False
            s.photo()
    def walks(s):
        """on a world map: does he answer to the pad? (tried out, then everything is put back)"""
        b=s.e.save();p=s.W(0x283),s.W(0x285);ok=False;s.e.run(30);still=(s.W(0x283),s.W(0x285))==p;s.e.load(b)
        if not still:s.e.run(1);return False                                       # a scene moves him
        for d in DIR:
            s.e.run(12,d);ok=ok or (s.W(0x283),s.W(0x285))!=p;s.e.load(b)
        s.e.run(1);return ok
    def flag(s,a,bit):return bool(s.w[0x10000+a]&bit)
    def stop(s,t):raise Stuck(t)
    def need(s,story,room=None):
        if s.story()!=story or room not in(None,s.room()):raise Stuck(f'story {story:02X} in room {room} expected')
    def state(s):return f'room {s.room():03X} at {s.cell()} story {s.story():02X} frame {s.e.frame}'
STEPS=[]
def step(f):STEPS.append(f);return f
sys.modules['story']=sys.modules[__name__]
import chapters                                                                    # the steps themselves
def main(a):
    if os.environ.get("DUMP"):import faulthandler;faulthandler.dump_traceback_later(int(os.environ["DUMP"]),exit=True)
    s=Story();names=[f.__name__ for f in STEPS];i=names.index(a[0]) if a else 0;j=names.index(a[1]) if len(a)>1 else i if a else len(names)-1
    if i:s.e.load((KEEP/(names[i-1]+'.state')).read_bytes());s.e.run(1);s.enter()
    for f in STEPS[i:j+1]:
        s.name=f.__name__;s.sheets=0;t=time.time();s.until=s.e.frame+s.most;s.trace=[]
        try:f(s)
        except Stuck as x:s.photo();s.flush();(KEEP/'stuck.state').write_bytes(bytes(s.e.save()));print('STUCK',s.name,x,'|',s.state());print(*s.trace[-10:],sep='\n');return 1
        s.photo();s.flush();(KEEP/(s.name+'.state')).write_bytes(bytes(s.e.save()));print('ok  ',s.name,s.state(),f'{time.time()-t:.0f} s, {s.sheets} sheets',flush=True)
    return 0
if __name__=='__main__':
    sys.exit(main(sys.argv[1:]))
