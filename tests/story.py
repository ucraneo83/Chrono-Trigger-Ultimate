"""The whole game in story order by the pad: story.py [first step] [last step]. Steps stand in STEPS; after each one the state of the emulator is kept in work/play, so any step can be played again.
Every text window is photographed when it is full; the sheets work/shots/play_<step>_<n>.png are to be looked at. No memory is changed but the party's hit points and strength in fights (play.py, strong)."""
import sys,os,time,shutil;from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'tests'),str(R/'src'/'dsport')]
from play import *
MESEN=os.environ.get('CORE')=='mesen';KEEP=R/'work'/('play_mesen' if MESEN else 'play');KEEP.mkdir(parents=True,exist_ok=True)      # the two emulators cannot read each other's states
KIT=R/'work'/'play_kit'                                                             # states of an earlier run, brought along to another machine (tools/cloud_kit.py): where this run got stuck, it goes on from there
def kept(name):
    p=KEEP/(name+'.state')
    if MESEN or p.exists() or not (KIT/(name+'.state')).exists():return p
    print('   from the kit:',name,flush=True);return KIT/(name+'.state')
class Story(Play):
    def __init__(s,rom='build/msu/Chrono Trigger - Ultimate.sfc'):super().__init__(rom);s.sheets=0;s.unseen=0;s.torn=set();s.odd=set();s.name='';s.old=None;s.strong=True;s.pick=0;s.nudge=False;s.stopif=None;s.most=int(os.environ.get("MOST","45000"))
    def fresh(s):
        """a step begins with the player's settings as they are at the start, whatever the step before it has left (one that got stuck may leave anything): in a chain as when it is played alone"""
        s.strong=True;s.pick=0;s.nudge=s.shy=s.haste=s.once=s.trying=s.rock=False;s.stopif=s.aim=s.plan=None;s.first='attack';s.patience=80;s.never={};s.tried=set()
        for k in('doors','win'):s.__dict__.pop(k,None)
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
        if s.e.__dict__.get('sheet'):s.e.contact(f'{"mesen" if MESEN else "play"}_{s.name}_{s.sheets}',6);s.sheets+=1
    def framed(s):
        """the player has the controls: does he see whom he leads? $1D0A, $1D0E: the picture's corner in half cells. Until 2026-12-31 a camera order of the DS sent the picture on its way over the whole map
        (dome of 2300 A.D., Death Peak), the scenes went on unseen, a fight too, and every step here passed"""
        def out():
            x,y,_=s.pos();a=(x>>7)-s.W(0x1d0a);b=(y>>7)-s.W(0x1d0e);return None if 0<=a<=32 and 0<=b<=30 else (a//2,b//2)      # not folded onto the map: the engine does not either and draws nobody
        for _ in range(12):                                                         # it may still be on its way to him
            if not out() or not s.control():return
            s.e.run(10)
        s.unseen+=1;print(f'   PICTURE: {s.name}, room {s.room():X}, the leader at {s.cell()} stands {out()} cells from the corner of the picture, camera order {s.w[0x1d00]}',flush=True);s.photo()
    def bag(s):
        """is the item bag whole? In a sound one every item has a number and every number an item. Until build 9 a fade of colours ran into it (the fall of Zeal), and every step here passed"""
        w=s.w;odd=sum(bool(w[0x2400+i])!=bool(w[0x2500+i]) or w[0x2500+i]>99 for i in range(256))
        if odd>2 and s.name not in s.torn:s.torn.add(s.name);print(f'   BAG: {s.name}, room {s.room():X}, {odd} places of the item bag are not in order',flush=True)
    def answers(s):
        """does the leader go where the pad points (tried out, then everything is put back)? The original leaves the controls on in some of its scenes, and nobody can do anything with them"""
        if not s.w[0x1a81+s.leader()]&1:return False                                 # nobody sees him: a scene without the party
        b=s.e.save();ok=False;s.e.run(8);q=s.pos();s.e.load(b)                     # where he is without the pad: the ground may carry him
        for d,k,v in (('DOWN',1,1),('UP',1,-1),('LEFT',0,-1),('RIGHT',0,1)):
            s.e.run(8,d);ok=(s.pos()[k]-q[k])*v>0;s.e.load(b)
            if ok:break
        s.e.run(1);return ok
    def worn(s):
        """what each of the seven wears: helmet, armor, weapon, accessory"""
        return [bytes(s.w[0x2627+0x50*k:0x262b+0x50*k]) for k in range(7)]
    def gear(s):
        """is everything worn in its place? Until build 10 heroes came back from the Blackbird with a weapon's number for an armor or without their own things, and every step here passed"""
        KIND=(lambda v:0x7b<=v<=0x93 or v in(0xec,0xed),lambda v:0x5a<=v<=0x7a or 0xe8<=v<=0xeb,lambda v:v<0x5a,lambda v:0x94<=v<=0xbb or 0xee<=v<=0xf3)
        for k,q in enumerate(s.worn()):
            for n,ok,v in zip(('helmet','armor','weapon','accessory'),KIND,q):
                if any(q) and not ok(v) and (k,n,v) not in s.odd:s.odd.add((k,n,v));print(f'   GEAR: {s.name}, room {s.room():X}, hero {k} wears number {v:02X} as {n}',flush=True)
    def settle(s,limit=1500,answer=None):
        """texts and scenes to their end, fights won, until the player has the controls again"""
        n=quiet=mute=0;r=s.room();busy=False                                        # busy: something happened; then the scene may go on after a pause, though the controls are on (the original's 16F)
        while n<limit:
            if s.stopif and s.stopif():return
            if s.e.frame>s.until+8000:raise Stuck(f'scene without end at {s.cell()} in room {s.room():X}, 11F {s.w[0x11f]:02X} 126 {s.w[0x126]:02X} 136 {s.w[0x136]:02X} 159 {s.w[0x159]:02X}')
            if s.room()!=r:s.enter_wait();r=s.room();busy=True;s.photo()
            if s.fight():busy=True;s.photo();s.win();s.photo();continue
            if s.control():
                quiet+=1
                if quiet>(8 if busy else 3) and (quiet>80 or s.answers()):s.bag();s.gear();return s.framed()
                s.e.run(4 if quiet<4 else 12);n+=1;continue
            quiet=0;busy=True
            if s.look():
                for _ in range(s.pick):s.e.tap('DOWN',wait=6)                       # pick: which answer, 0 the first; no effect where there is no question
                s.e.tap('A',wait=8)
            elif s.naming():s.photo();s.e.tap('START',wait=40)
            elif s.w[0x117]&0x40 and not s.outside():                                  # a shop: a look, then out again
                s.e.run(60)
                if s.w[0x117]&0x40 and not s.naming():s.photo();s.e.run(8,'B');s.e.run(60)
            else:
                s.e.run(12);mute+=1
                if s.room()==0x179 and mute%10==9:s.e.tap('XY'[mute//10%2],wait=8)       # on the Epoch the friends name a button to try, first Y, then X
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
def step(f):
    assert f.__name__ not in [g.__name__ for g in STEPS],f'two steps are called {f.__name__}'      # the second would start at the place of the first
    f.after=None;STEPS.append(f);return f
def quest(after):
    """a step that begins at the place of the step `after`, not of the one before it in the list (side quests)"""
    def add(f):step(f).after=after;return f
    return add
sys.modules['story']=sys.modules[__name__]
import chapters                                                                    # the steps themselves
def main(a):
    if not a:print('story.py FIRST [LAST] | all; the steps:',*[f.__name__ for f in STEPS]);return 2      # hours of play are never started by mistake
    if a==['all']:a=[]
    if os.environ.get("DUMP"):import faulthandler;faulthandler.dump_traceback_later(int(os.environ["DUMP"]),exit=True)
    s=Story(os.environ.get('ROM','build/msu/Chrono Trigger - Ultimate.sfc'));names=[f.__name__ for f in STEPS];i=names.index(a[0]) if a else 0;j=names.index(a[1]) if len(a)>1 else i if a else len(names)-1
    at=None;stuck=[]
    for n,f in enumerate(STEPS[i:j+1],i):
        was=f.after or (names[n-1] if n else None)
        if was!=at:s.e.load(kept(was).read_bytes());s.e.run(1+int(os.environ.get('LATER','0')));s.enter()      # LATER: pictures to wait first, so that a second try is not the same one again
        at=f.__name__;s.name=f.__name__;s.sheets=0;t=time.time();s.until=s.e.frame+s.most;s.trace=[];s.fresh()
        try:
            f(s)
            if s.story()==0 and f.__name__ not in('title',):raise Stuck('the party has lost, the game is over')
        except Stuck as x:
            s.photo();s.flush();(KEEP/'stuck.state').write_bytes(bytes(s.e.save()))
            print('STUCK',s.name,x,'|',s.state());print(*s.trace[-10:],sep='\n',flush=True);stuck.append(s.name)
            if not (KIT/(s.name+'.state')).exists():return 1
            (KEEP/'stuck.state').replace(KEEP/f'stuck_{s.name}.state');at=None;continue
        s.photo();s.flush();(KEEP/(s.name+'.state')).write_bytes(bytes(s.e.save()));print('ok  ',s.name,s.state(),f'{time.time()-t:.0f} s, {s.sheets} sheets',flush=True)
    if stuck:print('FAIL steps that got stuck (the run went on from the kit):',stuck)
    if s.unseen:print('FAIL the player did not see whom he leads:',s.unseen,'times (lines PICTURE)')
    if s.torn:print('FAIL the item bag was damaged in',*sorted(s.torn),'(lines BAG)')
    if s.odd:print('FAIL heroes wear what does not belong there:',sorted(s.odd),'(lines GEAR)')
    return 1 if stuck else 4 if s.torn or s.odd else 3 if s.unseen else 0
if __name__=='__main__':
    sys.exit(main(sys.argv[1:]))
