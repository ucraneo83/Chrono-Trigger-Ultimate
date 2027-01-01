"""The endings, each from the last battle to the title: endings.py 1 1e 2 2e 3 4 ... 12 (none: all for which there is a state).
The story point decides (rooms 0B and 52, scripts 8 and 9); from D4 on it is 1 with Crono back in the party and 2 without him, and both have a second
form (1e, 2e) when the Epoch was flown into Lavos (flag 6D.7, set by room 1B0). Ending 13 is in t_final.py and t_films.py. For each ending a state of the playthrough (tests/story.py, work/play) with such a point;
the party goes in as by the Telepod's light of New Game + (room 8, object 26), beats Lavos and walks on inside him. Sheets work/shots/play_end<n>_<k>.png are to be looked at."""
import sys,os,time,ctypes as C
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from story import *
from chapters import *
RANGE={3:(0x0c,0x27),4:(0x27,0x2d),5:(0x2d,0x54),6:(0x54,0x66),7:(0x66,0x75),8:(0x75,0x84),9:(0x84,0x8a),10:(0x8a,0x99),11:(0x99,0xa2),12:(0xa2,0xab)}
class End(Story):
    honest=False                                                                    # True: the fights as they are, by Story.win; not the last form (1DF): the driver does not know which of the three to hit
    calm=False                                                                      # True after Lavos: nobody fights in an ending
    def fight(s):
        if s.calm or s.outside() or s.e.room()==0 or s.w[0x12000]==s.count(s.room()):return False
        hp=[s.W(0x5e30+0x80*q) for q in range(3)];return 0<hp[0]<=9000 or hp[0]==0 and s.w[0x5e4a]&0x80>0 and any(0<h<=9000 for h in hp[1:])      # the first may be down while the others fight on (until 2026-12-31 the driver laid down the pad then: three lost fights in 1b)
    def win(s,limit=6000):
        """Lavos beaten by a party of any point of the story (for ending 3 it is Crono alone, a beginner): ten seconds as it is, then whoever stands has one hit point left.
        The party has 9000 hit points meanwhile: one blow of the core takes 999 from a beginner"""
        if s.honest and s.room()!=0x1df:t0=s.e.frame;f=s.foes();r=s.room();Story.win(s,20000);print('  fight in',f'{r:X}',f,s.e.frame-t0,'frames',flush=True);return
        s.fights+=1;t0=s.e.frame;s.trace.append(('fight',s.room(),s.foes(),t0));w=s.w
        for i in range(limit):
            if not s.fight():
                for q in range(7):
                    if s.W(0x2603+0x50*q)>999:w[0x2603+0x50*q:0x2607+0x50*q]=(999).to_bytes(2,'little')*2
                s.e.run(30);print('  fight in',f'{s.room():X}',s.e.frame-t0,'frames',flush=True);return
            for q in range(3):
                if 0<s.W(0x5e30+0x80*q)<=9000:w[0x5e30+0x80*q:0x5e36+0x80*q]=(9000).to_bytes(2,'little')*2+(99).to_bytes(2,'little')
            if s.e.frame-t0>600:
                for q in range(8):
                    if 1<s.W(0x5fb0+0x80*q)<65000:w[0x5fb0+0x80*q:0x5fb2+0x80*q]=b'\1\0'
            if i in(20,60):s.photo()
            if i%40<30:s.e.tap('A',wait=8)
            else:                                                                   # another target than the first
                for k in ['A']+['RIGHT','DOWN','LEFT','UP'][i%4:][:1]*(1+i//40%3)+['A']:s.e.tap(k,wait=10)
        raise Stuck(f'fight in room {s.room():X} without end, foes {s.foes()}')
def number(n):return int(''.join(c for c in n if c.isdigit()))
def crono(s):return 0 in bytes(s.w[0x2980:0x2989])                                  # among the three in front or those who wait
def states(s):
    """{ending: a step whose saved state has a story point for it, in a room and with the controls}"""
    out={}
    for f in STEPS:
        p=kept(f.__name__)
        if not p.exists():continue
        s.e.load(p.read_bytes());s.e.run(1);t=s.story()
        for n,(a,b) in RANGE.items():
            if a<=t<b and str(n) not in out and not s.outside() and s.control():out[str(n)]=f.__name__
        if t>=0xd4 and not s.outside() and s.control():
            for n in ('1','1e') if crono(s) else ('2','2e'):out.setdefault(n,f.__name__)
    for c,(f,_) in WAYS.items():
        if kept(f).exists():out['1'+c]=f
    return out
def begun(s):
    """the ending has begun: rooms 0B and 52 have chosen its number"""
    return s.room() in(0x0b,0x52) or 0<s.w[0x10182]&0x3f<14 and s.story()!=0 and s.room() not in(0,0x1d3,0x1da,0x1db,0x1df)
def front(s,k,until):
    """to somebody broad: from below, then from the sides, and A"""
    x,y=s.stands(k)
    for dx,dy,d in ((0,1,'UP'),(-1,0,'RIGHT'),(1,0,'LEFT'),(0,2,'UP'),(-2,0,'RIGHT'),(2,0,'LEFT'),(1,1,'UP'),(-1,1,'UP'),(1,1,'LEFT'),(-1,1,'RIGHT'),(0,-1,'DOWN')):
        try:s.go(x+dx,y+dy)
        except Stuck:continue
        for _ in range(3):
            s.e.run(12,d);s.e.run(12,'A');s.e.run(12)
            if until() or s.window():s.settle();return
    s.stop(f'object {k} at {(x,y)} does not answer from any side')
def speak(s,k,until):
    try:s.talk(k,until=until)
    except Stuck:front(s,k,until)
def statue(s,done):
    """the statue beyond the fence: from the edge (8,8) he leaps over to it, looks at it (Up), A; then he leaps back (the same in the original game, frame by frame)"""
    for _ in range(6):
        if done():return
        if s.cell()[0]>5:
            try:s.until_scene(lambda p,i:(p[0]>>8,p[1]>>8) in((9,8),(8,8)),'to the edge')
            except Stuck:pass
            for _ in range(60):
                if not s.control():break
                s.e.run(1,'LEFT')
            s.settle();s.photo()
        s.e.run(60,'UP');s.e.run(14,'A');s.e.run(20);s.settle()
    s.stop(f'the statue does not answer, he stands at {s.cell()}')
def dream(s):
    """ending 3 is walked: seven of the developers in the rooms behind the columns, the one who then opens the door, and the five in the last room"""
    v=lambda n:s.w[0x10000+n];WHO={0x17b:(2,14),0x187:(0,8),0x152:(1,10),0x17a:(3,12),0x155:(4,12),0x156:(5,8),0x154:(6,11)}
    s.settle()
    for _ in range(40):                                                             # he may be drawn into a column on his way: any order is right
        r=s.room();bit,k=WHO.get(r,(None,None))
        if v(0x78)&0x7f==0x7f and r==0x17b:break
        if r!=0x17b:
            if bit is not None and not v(0x78)>>bit&1:
                if r==0x155 and not s.w[0x1020c]:s.talk(8,until=lambda:s.w[0x1020c]);s.e.run(60);s.photo()      # the lever opens the gate to the upper half
                speak(s,k,lambda:v(0x78)>>bit&1 or s.room()!=r)
                s.settle();s.photo();print('   talked in',f'{r:X}','78 =',f'{v(0x78):02X}',flush=True)
            for _ in range(20):                                                     # who was spoken to leaves by the same door and stands in it for a moment (152)
                if s.room()!=r or inreach(s)[1]:break
                s.e.run(30)
            if s.room()==r:through(s,0x17b)
            continue
        left=[q for q in WHO if q!=0x17b and not v(0x78)>>WHO[q][0]&1]
        if not left:statue(s,lambda:v(0x78)>>2&1);s.settle();s.photo();print('   talked in 17B 78 =',f'{v(0x78):02X}',flush=True)
        else:
            near=[E[4] for i in sorted(inreach(s)[1]) for E in [exits(r)[i]]];s.photo();print('    from',s.cell(),'in reach',*map(hex,near),flush=True)
            through(s,next((q for q in left if q in near),near[0]))
    speak(s,8,lambda:v(0x78)>>7&1);s.settle();s.photo();print('   the door',f'{v(0x78):02X}',flush=True);through(s,0x157);s.photo()
    s.stopif=lambda:v(0x77)&0x1f==0x1f                                              # after the fifth the closing scene begins
    for bit,k in ((2,8),(1,9),(0,10),(3,11),(4,12)):
        if s.room()!=0x157 or v(0x77)&0x1f==0x1f:break
        speak(s,k,lambda:v(0x77)>>bit&1);s.photo();print('   the last room','77 =',f'{v(0x77):02X}',flush=True)
def reunion(s):
    """ending 2 is walked: Marle (or who leads) wakes the others at the End of Time, they leave to the left; then the night of the festival"""
    v=lambda n:s.w[0x10200+2*n]
    if not v(0x0b):s.talk(7,until=lambda:v(0x0b));s.settle();s.photo()                # the Nu first
    for _ in range(4):
        if s.room()!=0x54 or v(0x15)>=4:break
        for k in range(2,7):
            if s.room()==0x54 and v(0x15)<4 and s.w[0x1a81+2*k]&1 and s.stands(k)[0]<64:
                n=v(0x15)
                try:s.talk(k,tries=6,until=lambda:v(0x15)>n)
                except Stuck as x:print('    ',x,flush=True)
                s.settle()
        print('   awake',v(0x15),s.state(),flush=True)
    s.photo()
    if s.room()==0x54:s.until_scene(lambda p,i:p[0]>>8<=18,'to the left');s.settle();s.photo()
    festival(s)
def festival(s):
    """endings 1 and 2: the castle garden (50), Leene Square at night (51), the tent (55); then it goes on by itself"""
    been=[];s.stopif=lambda:s.w[0x10182]&0xc0 or s.e.roll() or s.room() not in(0,0x50,0x51,0x55)      # the other rooms need nobody
    for _ in range(14):
        s.settle();r=s.room();been.append(r);s.photo();print('   ',s.state(),s.people(),'6D %02X 6E %02X 6F %02X 182 %02X'%tuple(s.w[0x10000+a] for a in(0x6d,0x6e,0x6f,0x182)),flush=True)
        if s.w[0x10182]&0xc0 or r not in(0x50,0x51,0x55) or not s.control():return
        if r==0x50:through(s,0x51)
        elif r==0x51:
            for bit,k in enumerate((13,14,15,16)):                                 # without Crono and without the Epoch: first the farewell of the four friends in the square
                if s.w[0x1006e]==2 and not s.w[0x1006f]>>bit&1 and s.room()==r and s.stands(k)[0]<64 and s.w[0x1a81+2*k]&1:
                    try:speak(s,k,lambda:s.w[0x1006f]>>bit&1)
                    except Stuck as x:print('    ',x,flush=True)
                    s.settle();s.photo();print('    farewell',k,'6F %02X'%s.w[0x1006f],s.cell(),flush=True)
            if s.w[0x1006d]&8 and 9 in s.people():s.talk(9,until=lambda:s.room()!=r)      # after the tent: who waits in the square
            elif s.cell()[1]>2:s.until_scene(lambda p,i:p[1]>>8<=2,'up to the stage')
        else:
            through(s,0x51)
def castle4(s):
    """ending 4 is walked: from the Telepod to the square, where somebody calls him to the castle"""
    s.settle();through(s,0x1b7);through(s,5);s.photo();print('   ',s.state(),s.people(),flush=True);s.stopif=lambda:s.room()==0x4f
    s.talk(27,until=lambda:s.room()==0x4f);s.stopif=None
WALK={3:(0x17b,dream),4:(8,castle4),2:(0x54,reunion),1:(0x50,festival)}
# ---- the ways a player takes to Lavos, every fight as it is, also the bosses he copies before his shell is hit (NOT PLAYED yet)
def before(s,what):
    """from the way in to the passage inside the shell (1DA): the copies of the bosses, then the shell itself"""
    s.honest=True;old=None;s.stopif=lambda:s.room()==0x1da
    for _ in range(120):
        s.settle(9000);r=s.room()
        if (r,s.cell())!=old:old=(r,s.cell());s.photo();print('  ',what,s.state(),'AA %02X AB %02X DD %02X'%tuple(s.w[0x10000+a] for a in(0xaa,0xab,0xdd)),flush=True)
        if r==0x1da:break
        if s.story()==0:raise Stuck('the party lost against Lavos')
        if s.control():
            if r==0x1d2:s.until_scene(lambda p,i:p[1]>>8<=18,'up the passage')
            elif r==0x1d3:                                                         # before each copy he may heal; the fight begins when he steps up to it and presses A
                here=[k for k in range(9,s.w[0x12000]) if s.w[0x1a81+2*k]&1 and s.w[0x1b01+2*k]&1 and not s.w[0x1100+2*k]&0x80 and 1<=s.stands(k)[0]<=15]
                print('   there stand',[(k,s.stands(k)) for k in here],flush=True)
                for k in here:
                    try:s.talk(k,tries=4,until=lambda:s.fight() or not s.control())
                    except Stuck as x:print('    ',x,flush=True);continue
                    break
            else:s.everybody()
        s.e.run(60)
    s.stopif=None
    if s.room()!=0x1da:s.stop(f'{what} does not lead inside Lavos, he is in {s.room():X}')
def bucket(s):
    """the bucket at the End of Time (1D0, object 35)"""
    s.talk(35,until=lambda:s.room()==0x1d2);before(s,'bucket')
def flight(s):
    """the Epoch to 1999"""
    lift(s,2);before(s,'flight')
def fallen(s):
    """behind the Queen of the Black Omen"""
    before(s,'omen')
WAYS={'b':('revive',bucket),'f':('revive',flight),'o':('immortal',fallen)}
def play(s,n,start,later=0):
    """from the state after step `start` to the title; the ending's number as the game counts it"""
    s.e.load(kept(start).read_bytes());s.e.run(2+later);s.name=f'end{n}';s.sheets=0;s.trace=[];s.until=s.e.frame+400000;w=s.w;s.strong=True;s.calm=False
    print(f'ending {n} from {start}, story {s.story():02X}',flush=True)
    s.honest=False
    if n.endswith('e'):w[0x1006d]|=0x80                                            # as after the flight into the shell
    if n[-1] in WAYS:s.enter();WAYS[n[-1]][1](s)
    else:w[0x100ce]=7;w[0x100de]=0x0a;s.e.warp(0x1d3,7,10,200)                     # what the light does before it leads away
    s.stopif=lambda:s.room()==0x1da or begun(s)
    s.settle(9000);s.photo();print('  outside done',s.state(),flush=True)
    if s.story()==0:raise Stuck('the party lost against Lavos')
    if s.room()==0x1da:
        s.stopif=None;s.settle();s.stopif=lambda:begun(s)
        s.until_scene(lambda p,i:p[0]>>8 in(7,8) and p[1]>>8<=1,'to the end of the passage');s.settle(9000);s.photo();print('  inside done',s.state(),flush=True)
        if s.story()==0:raise Stuck('the party lost against Lavos')
    s.stopif=None;s.calm=True;t0=s.e.frame;last=None;seen=[];got=same=0;num=number(n)
    if num in WALK:
        for i in range(1500):                                                       # the scenes before it
            if s.room()==WALK[num][0] and s.control():break
            if s.window():s.look();s.e.tap('A',wait=8)
            s.e.run(20)
            if s.room()!=last:last=s.room();seen.append('%X'%last);s.photo()
            elif i%30==0:s.photo()
        WALK[num][1](s);s.stopif=None
        got=w[0x10182]&0x3f if 0<w[0x10182]&0x3f<14 else 0                         # the walk may have led to the staff roll already
    while s.e.frame-t0<60000 and same<6 and not s.e.roll():                              # the ending itself: a picture every ten seconds and at each new room
        s.e.run(10);v=w[0x10182]
        if s.room() and 0<v&0x3f<14 and v&0x3f!=got:got=v&0x3f;print('  ending',got,'chosen in room',f'{s.room():X}','after',s.e.frame-t0,flush=True)
        same=same+1 if s.room() and v&0xc0 and v&0x3f==got else 0                  # over: the mark stands (between the rooms other things lie here)
        if s.window():s.look();s.e.tap('A',wait=8)
        if num in(1,3) and (s.e.frame-t0)%900<10:s.photo();s.e.tap('A',wait=8)              # "The End" stands until a button is pressed
        if s.room()!=last:last=s.room();seen.append('%X'%last);s.e.run(60);s.photo()
        elif (s.e.frame-t0)%600<10:s.photo()
    s.photo();print('  the game says ending',got,'over' if same or s.e.roll() else 'NOT OVER','after',s.e.frame-t0,'frames, rooms',*seen,flush=True)
    s.e.tap('A',wait=60);t1=s.e.frame;sm=(C.c_ubyte*8192).from_address(s.e.D.retro_get_memory_data(0));rolled=False;faults=[]
    for i in range(1500):                                                           # film (1 only), staff roll, the first time the three scenes with the Vortex, the completion screen
        s.e.run(10)
        if s.e.roll() and not rolled:s.e.run(600);s.photo();rolled=s.e.skip_roll();s.photo()
        elif i%60==0:s.photo()
        if w[0xf8]==num and w[0x28]==15 and w[0x6100]==1:break
    else:faults.append('no completion screen')
    if not rolled:faults.append('no staff roll')
    s.e.run(30);s.photo();marks=sm[0x1fe4]|sm[0x1fe5]<<8
    if not marks>>num-1&1:faults.append(f'ending not marked ({marks:04X})')
    for i in range(14):                                                             # the messages up to the question about saving: No; back to the title: Yes
        if w[0x50]==1 and w[0x78]==1:break
        s.e.run(4,'A');s.e.run(26);s.photo()
    s.e.run(4,'A');s.e.run(26);s.photo();s.e.tap('LEFT',wait=20);s.e.run(4,'A');s.e.run(900)
    s.photo();s.flush();(KEEP/f'end{n}.state').write_bytes(bytes(s.e.save()));print('  after it',faults or 'staff roll, completion, mark: all there',s.state(),s.e.frame-t1,'frames',flush=True);return got,faults
def main2(a):
    if os.environ.get('DUMP'):import faulthandler;faulthandler.dump_traceback_later(int(os.environ['DUMP']),exit=True)
    s=End();q=states(s);print('states',q,flush=True);bad=[]
    if a==['states']:return 0
    for n in a or sorted(q,key=lambda n:(number(n),n)):
        if n not in q:print('no state for ending',n,flush=True);bad.append((n,'no state'));continue
        try:
            for k in range(3):                                                      # the three ways to Lavos are fought as they are, and that can be lost: another try with a little other timing, said openly; three losses are a fault
                try:g,faults=play(s,n,q[n],41*k);break
                except Stuck as x:
                    if k==2 or n[-1] not in WAYS or 'lost against Lavos' not in str(x):raise
                    print(f'  LOST against Lavos in ending {n}, try {k+1} of 3',s.state(),flush=True)
            if g!=number(n) or faults:bad.append((n,g,*faults))
        except Stuck as x:s.photo();s.flush();(KEEP/f'end{n}_stuck.state').write_bytes(bytes(s.e.save()));print(f'STUCK end{n}',x,s.state(),*s.trace[-5:],sep='\n  ');bad.append((n,'stuck'))
    print('PASS' if not bad else 'FAIL',bad);return len(bad)
if __name__=='__main__':sys.exit(main2(sys.argv[1:]))
