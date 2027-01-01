"""Plays the game by the pad: walks with walk.py, reads texts, talks, opens, fights. For the playthrough in story order (docs/ROUTE.md) and for as-played tests.
Nothing is put into memory but, where a test asks for it, the party's strength. Every step reports what it saw; a step that does not come to its end raises Stuck with a picture."""
import sys;from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'tests'),str(R/'src'/'dsport')]
from emu import *;from roms import unlz,event_id;from walk import Floor,DIR
class Stuck(Exception):pass
class Scene(Exception):pass
def exits(room,_c={}):
    """the room's exits from the DS program (the same as the original's): x, y, length, kind, room, place"""
    if not _c:
        import struct;from roms import _blz,NDS
        h=struct.unpack_from('<I',NDS,80)[0]+4*32;f=struct.unpack_from('<I',NDS,72)[0]+8*struct.unpack_from('<I',NDS,h+24)[0];a,b=struct.unpack_from('<II',NDS,f);o=_blz(NDS[a:b]);base=struct.unpack_from('<I',NDS,h+4)[0]
        _c.update(o=o,s=struct,i=struct.unpack_from('<I',o,0xcfa28-0xb2320)[0]-base,e=struct.unpack_from('<I',o,0xcfa38-0xb2320)[0]-base)
    i,j=_c['s'].unpack_from('<HH',_c['o'],_c['i']+2*room);return [_c['s'].unpack_from('<BBBBHBB',_c['o'],_c['e']+8*k) for k in range(i,j)]
class Play:
    def __init__(s,rom='build/rooms.sfc',sram=None,say=print):
        s.e=Emu(R/rom,sram);s.w=s.e.w;s.say=say;s.strong=False;s.log=[];s.counts={};s.fights=0;s.trace=[];s.tried=set();s.until=1<<40;s.never={};s.first='attack';s.patience=80;s.shy=False;s.rom=(R/rom).read_bytes()
    W=lambda s,a:s.w[a]|s.w[a+1]<<8
    # ---- what is going on
    def room(s):r=s.e.room();return 512+s.w[0x1016f] if r==0x1c0 else r
    def story(s):return s.w[0x10000]
    def outside(s):return 0x1f0<=s.e.room()<0x200                                  # on a world map
    # 7E0126: a text window is open; the control flag stays on during short talks
    def control(s):return bool(s.w[0x11f]&1) and s.w[0x1801+s.leader()]<64 and not s.w[0x126] and not s.w[0x117]&0x40 and not s.outside() and s.e.room()>0 and not s.fight()          # 7E0117 bit 6: a menu is open (shop)
    def leader(s):return s.W(0x197)
    def sand(s):
        """does the ground under him push (bits 2, 3 of the second property byte: how fast, bits 0, 1: where to; C09D6D)? The desert's sand takes a walker's whole speed away, only the dash gets on"""
        return s.room() in(0xa0,0xa1,630)
    def belt(s,d):
        """a belt under him that runs against the way he goes (it takes a walker's whole speed away)"""
        x,y=s.cell();v=s.w[0x7000+256*(y&s.w[0x1d1f])+(x&s.w[0x1d1e])];return bool(v&12) and d==('DOWN','UP','RIGHT','LEFT')[v&3]
    def pos(s):k=s.leader();return s.W(0x1800+k),s.W(0x1880+k),s.w[0x155]
    def cell(s):x,y,_=s.pos();return x>>8,y>>8
    def count(s,room):
        """how many objects the room's script has (its first byte in the ROM)"""
        if room not in s.counts:
            rom=s.rom;at24=lambda a:(lambda q:q-0xc00000 if q>=0xc00000 else q)(int.from_bytes(rom[a:a+3],'little'))
            a=at24(at24(at24(0x56e5)+13)+0xc00+3*(room-512)) if room>=512 else at24(0x3cf9f0+3*event_id(room))
            s.counts[room]=unlz(a,rom)[0]
        return s.counts[room]
    def fight(s):
        """the object count changes only while a fight runs"""
        if s.outside() or s.e.room()==0:return False
        hp=[s.W(0x5e30+0x80*q) for q in range(3)]
        return s.w[0x12000]!=s.count(s.room()) and (0<hp[0]<=999 or hp[0]==0 and s.w[0x5e4a]&0x80>0 and any(0<h<=999 for h in hp[1:]))      # the first may be down while the others fight on
    def enter(s):
        s.here=s.room();s.tried=set()
        if s.strong:s.train()
    def train(s):
        """strong: a well trained party (level and values 99, speed 16), whatever weapons it has; techs and equipment stay as they are"""
        for q in range(7):
            a=0x2600+0x50*q
            if s.w[a+0x12]:s.w[a+0xb:a+0x13]=s.w[a+0x2f:a+0x37]=bytes([99,99,16,99,99,99,99,99])
            if s.w[a+0x12] and s.story()>=0xd5 and s.W(a+3)<=999:s.w[a+3:a+7]=(999).to_bytes(2,'little')*2;s.w[a+7:a+11]=(99).to_bytes(2,'little')*2      # the end of the game: also the hit points of such a party
    def stands(s,k):return s.w[0x1801+2*k],s.w[0x1881+2*k]
    # ---- the floor as it is now, with the doors the scenes have opened
    def floor(s,avoid=(),hidden=True):
        w=s.w;mx,my=s.mask();c=[]
        for y in range(my+1):
            a=256*y;c+=[bytes([w[0x30c0+a+x]&127,w[0x7000+a+x],w[0x7040+a+x]]) for x in range(mx+1)]
        party={s.leader(),s.W(0x199),s.W(0x19b)}
        still={(s.stands(k)[0],max(0,s.W(0x1880+2*k)-0x20)>>8) for k in range(s.w[0x12000]) if 2*k not in party and w[0xf00+2*k] and w[0x1b01+2*k]&1 and not w[0x1100+2*k]&0x80 and (w[0x1a81+2*k]&1 or hidden and w[0x1100+2*k]!=5) and (hidden is not None or w[0x1100+2*k]!=5)}      # as the engine asks (C09923): 0F00 not 0 (somebody the script has sent away has 0 there), solid (84), also when hidden (91), but not the enemies (kind 5) who wait hidden or are beaten
        f=Floor(c,mx+1,(),still|set(avoid)|s.never.get(s.room(),set()));f.exit={(x,y):w[0x7080+256*y+x] for y in range(my+1) for x in range(mx+1) if not w[0x7080+256*y+x]&0x80}
        E=exits(s.room()) if any(e[1]>my for e in exits(s.room())) else ();f.half={i:e[1] for i,e in enumerate(E)} or ({-1:0} if w[0x1d1d]>my else {});f.top=w[0x1d1c];f.gate=s.e.room()==0x1c0 and s.rom[0x5b71]==0x22;f.one=s.room()==617;return f
    def mask(s):return s.w[0x1d1e],s.w[0x1d1f]                                    # width - 1 and height - 1 of the map (the walking code runs with direct page 1D00)
    # ---- moving
    def walk(s,done,tries=40,what=''):
        """walk until done(place, exit) holds; plans anew when somebody stands in the way"""
        if s.sand() and not getattr(s,'rock',False):return s.desert(done,tries,what)
        avoid=[];ban=set();start=s.room()
        for t in range(tries):
            if s.e.frame>s.until:raise Stuck(f'too long {what}, at {s.cell()} in room {s.room():X}')
            for wait in range(12):                                                 # somebody may stand in the only way: he walks on after a while
                s.settle()
                if s.room()!=start:return 'room'
                s.free();x,y,l=s.pos();f=s.floor(avoid);f.ban=ban;way=f.way((x,y,l),done)
                if way is None:f=s.floor(avoid,False);f.ban=ban;way=f.way((x,y,l),done)          # not every hidden thing is in the way (stones that enemies throw)
                if way is None:f=s.floor(avoid,None);f.ban=ban;way=f.way((x,y,l),done)           # an enemy who waits in the only way: up to him, the fight begins
                if way is not None:break
                avoid=[]
                if getattr(s,'trying',False):raise Stuck('no way '+what)                # already on the way to a door
                s.trying=True
                try:opened=s.doors()
                finally:s.trying=False
                if not opened:s.e.run(40)
                if s.e.frame>s.until:break
            if way is None:raise Stuck(f'no way {what} from {s.cell()} in room {s.room():X}, somebody in the way at {avoid}')
            r=s.room();ok=True
            for d,(tx,ty,_) in way:
                dx,dy=DIR[d];goal=(tx if dx else ty);sign=dx or dy;old=None;same=0;most=abs(goal-s.pos()[0 if dx else 1])//8+90
                while (goal-(s.pos()[0] if dx else s.pos()[1]))*sign>8:
                    s.last=s.cell();s.e.run(1,d,*(('B',) if getattr(s,'haste',False) or s.belt(d) else ()));p=s.pos()[:2];same=same+1 if p==old else 0;old=p
                    if s.room()!=r:s.enter_wait();return 'room'
                    if not s.control():return s.interrupted(done,tries,what,r)
                    if s.jumped(s.last):                                          # another part of the room, or a fight begins
                        s.e.run(12)
                        if s.fight():return s.interrupted(done,tries,what,r)
                        s.enter_wait();return 'room'
                    most-=1
                    if same>20 or most<0:ok=False;ban.add((*s.pos()[:2],d));break
                if not ok:break
            if ok:return 'there'
            s.aside(d,t)
            c=s.cell();q=(c[0]+DIR[d][0],c[1]+DIR[d][1]);avoid=(avoid+[q])[-3:]
        raise Stuck(f'{what}: not there after {tries} plans, at {s.cell()} in room {s.room():X}')
    def desert(s,done,tries,what):
        """over ground that pushes him about: from cell to cell with the dash, always towards the next cell of the shortest way, whatever the sand does meanwhile"""
        r=s.room();s.settle();old=None;still=0;end=s.e.frame+9000;bad={}
        while s.e.frame<end:
            if s.room()!=r:return 'room'
            f=s.floor();ok=lambda x,y:0<=x<f.W and 0<=y<f.H and f.free(x<<8|0x80,y<<8|0xf0,1) and f.free(x<<8|0x80,y<<8|0x90,1)
            c=s.cell();todo=[c];back={c:None};goal=None

            for q in todo:
                if done((q[0]<<8|0x80,q[1]<<8|0xff,1),f.exit.get(q)):goal=q;break
                for dx,dy in DIR.values():
                    n=(q[0]+dx,q[1]+dy)
                    if n not in back and ok(*n) and bad.get(n,0)<2:back[n]=q;todo.append(n)
            if goal is None:                                                      # stairs, rock: the usual way of walking
                s.rock=True
                try:return s.walk(done,tries,what)
                finally:s.rock=False
            if goal==c:return 'there'
            way=[]
            while goal!=c:way.append(goal);goal=back[goal]
            nx,ny=way[-1]
            for _ in range(24):
                x,y,_=s.pos();a,b=(nx<<8|0x80)-x,(ny<<8|0xc0)-y;z=f.c[(y>>8)%f.H*f.W+(x>>8)%f.W][1];v=(0,8,16,32)[z>>2&3];px,py=((0,-v),(0,v),(-v,0),(v,0))[z&3]
                if abs(a)<=8 and abs(b)<=24:break
                side=nx==c[0];best=None                                            # the way leads up or down: the middle of the column counts first
                for m,run in((16,()),(32,('B',))):
                    for ux in(-1,0,1):
                        for uy in(-1,0,1):
                            if ux or uy:
                                e=abs(a-ux*m-px)*(4 if side else 1)+abs(b-uy*m-py)*(1 if side else 4)
                                if best is None or e<best[0]:best=(e,run+(() if not ux else ('RIGHT',) if ux>0 else ('LEFT',))+(() if not uy else ('DOWN',) if uy>0 else ('UP',)))
                s.e.run(1,*best[1])
                if s.room()!=r:s.enter_wait();return 'room'
                if not s.control():return s.interrupted(done,tries,what,r)
                if s.cell()==(nx,ny) and len(way)>1:break
            p=s.pos()[:2];still=still+1 if old and abs(p[0]-old[0])+abs(p[1]-old[1])<24 else 0;old=p
            if still>4:bad[(nx,ny)]=bad.get((nx,ny),0)+1;still=0;s.aside(('LEFT','UP','RIGHT','DOWN')[len(bad)%4],len(bad))
        raise Stuck(f'{what}: not there over the sand, at {s.cell()} in room {s.room():X}')
    def sprint(s,x,y,most=1500):
        """dashes to a cell on the shortest way, corners cut: two directions of the pad at once move him as fast along both"""
        r=s.room();s.settle();f=s.floor();l=s.pos()[2]
        import heapq
        for edges in((0x30,0x80,0xd0),(0x80,)):                                   # first only where there is room on both sides, else also through narrow places
            free=lambda a,b:0<=a<f.W and 0<=b<f.H and all(f.free(a<<8|u,b<<8|v,l) for u in edges for v in(0x90,0xf0))
            far={(x,y):0};heap=[(0,(x,y))]                                       # distance from the goal, so that he can join the way anywhere
            while heap:
                n,q=heapq.heappop(heap)
                if far[q]<n:continue
                for dx in(-1,0,1):
                    for dy in(-1,0,1):
                        c=(q[0]+dx,q[1]+dy)
                        if (dx or dy) and free(*c) and (not(dx and dy) or free(q[0]+dx,q[1]) and free(q[0],q[1]+dy)):
                            v=f.c[c[1]*f.W+c[0]][1];up=v&12 and (v&3)==0;down=v&12 and (v&3)==1
                            cost=n+(1.05 if dx and dy else 1.01)+(1 if down and dy>0 else -.3 if up and dy>0 else 0)      # from c to q; a belt helps or hinders
                            if cost<far.get(c,1e9):far[c]=cost;heapq.heappush(heap,(cost,c))
            if s.cell() in far:break
        end=s.e.frame+most;old=None;still=0
        while s.e.frame<end:
            c=s.cell()
            if c==(x,y):return 'there'
            if s.room()!=r or not s.control():return 'scene'
            N=[(far[c[0]+dx,c[1]+dy],dx,dy) for dx in(-1,0,1) for dy in(-1,0,1) if (c[0]+dx,c[1]+dy) in far and (not(dx and dy) or (c[0]+dx,c[1]) in far and (c[0],c[1]+dy) in far)]
            if not N:raise Stuck(f'{c} is off the way to {x},{y}')
            _,dx,dy=min(N);px,py,_=s.pos();mx=(c[0]<<8|0x80)-px;keys=[]
            if dx:keys.append('RIGHT' if dx>0 else 'LEFT')
            elif abs(mx)>0x20:keys.append('RIGHT' if mx>0 else 'LEFT')           # keeps to the middle of the column
            if dy:keys.append('DOWN' if dy>0 else 'UP')
            s.e.run(1,'B',*keys);p=(px,py)
            still=still+1 if p==old else 0;old=p
            if still>12:s.aside('LEFT' if still%2 else 'RIGHT');still=0
        raise Stuck(f'the dash to {x},{y} took too long')
    def aside(s,d,t=0):
        """somebody's body (it is larger than his cell) stops him: a few dots to the side, away from him"""
        w=s.w;x,y,_=s.pos();party={s.leader(),s.W(0x199),s.W(0x19b)};near=[]
        for k in range(w[0x12000]):
            a,b=s.W(0x1800+2*k)-x,s.W(0x1880+2*k)-y
            if 2*k not in party and w[0x1b01+2*k]&1 and not w[0x1100+2*k]&0x80 and max(abs(a),abs(b))<0x1a0:near.append((abs(a)+abs(b),a,b))
        if near:
            _,a,b=min(near);h='LEFT' if a>0 else 'RIGHT';v='UP' if b>0 else 'DOWN'
            if t<4:s.e.run(3,h if d in('UP','DOWN') else v)
            else:                                                                 # that did not help: clear of the body, first to the side, then up or down
                for _ in range(8+4*(t%5)):
                    if not s.control() or s.fight():break
                    s.e.run(1,h if t%2==0 else v)
    def free(s):
        """a scene may leave the hero in the cell of a solid thing: out of it, the way that opens"""
        for _ in range(4):
            c=s.cell()
            if c not in s.floor().blocked:return
            for d in DIR:
                p=s.pos()
                for _ in range(20):
                    s.e.run(1,d)
                    if s.cell()!=c or not s.control():break
                if s.cell()!=c:break
    def doors(s):
        """one round of the doors; on the way to a door no other round begins"""
        was=getattr(s,'trying',False);s.trying=True
        try:return s.push_doors()
        finally:s.trying=was
    def push_doors(s):
        """pushes against closed doors in reach (somebody without a figure stands in the opening); True if the floor changed"""
        if s.shy:return False
        w=s.w;f=s.floor();seen,_,_=f.search(s.pos());can={(q[0][0]>>8,q[0][1]>>8) for q in seen.values()};floor=bytes(w[0x30c0:0x70c0])
        for k in sorted(range(s.w[0x12000]),key=lambda k:s.stands(k) in can):
            x,y=s.stands(k)
            if x>63 or (s.room(),k) in s.tried or w[0x1a81+2*k]&1 and w[0x1b01+2*k]&1 or w[0x1100+2*k]&0x80:continue
            for d,(dx,dy) in DIR.items():
                c=next((c for c in ((x-dx,y-dy),(x-dx+dy,y-dy+dx),(x-dx-dy,y-dy-dx)) if c in can),None)          # right before it or half a cell to the side
                if c is None:continue
                s.tried.add((s.room(),k))
                try:
                    a,b=s.W(0x1800+2*k),s.W(0x1880+2*k)                               # touching counts within ten dots to the side
                    if s.walk(lambda p,i:(p[0]>>8,p[1]>>8)==c and abs(p[1]-b if dx else p[0]-a)<=0x90,tries=3,what=f'before the door {k}')=='room':return True
                except Stuck:continue
                for _ in range(30):
                    s.e.run(1,d)
                    if bytes(w[0x30c0:0x70c0])!=floor or not s.control():s.e.run(30);return True
        s.tried=set();return False
    def jumped(s,c):
        """some exits lead to another part of the same room"""
        x,y=s.cell();return abs(x-c[0])+abs(y-c[1])>4
    def interrupted(s,done,tries,what,before):
        s.trace.append(('interrupted',s.room(),s.cell(),what,s.e.frame,'11F %02X 126 %02X fight %d'%(s.w[0x11f],s.w[0x126],s.fight())))
        r=before;c=s.last;n=s.fights;s.settle();s.tried=set()                        # after a scene a door may open that was shut before
        if getattr(s,'once',False):raise Scene
        return 'room' if s.room()!=r or n==s.fights and s.jumped(c) else s.walk(done,tries if s.fights!=n else tries-1,what)
    def until_scene(s,done,what=''):
        """walks until a scene interrupts him, and plays that; True if one came"""
        try:s.once=True;s.walk(done,what=what);return False
        except Scene:return True
        finally:s.once=False
    def onto(s,x,y,story,what='',times=8):
        """to a cell, through the scenes on the way, until the story has moved on"""
        for _ in range(times):
            if s.story()>=story or s.outside():return
            s.until_scene(lambda p,i:(p[0]>>8,p[1]>>8)==(x,y),what or f'to {x},{y}')
        if s.story()<story:raise Stuck(f'story {story:02X} not reached at {x},{y}, it is {s.story():02X}')
    def go(s,x,y):return s.walk(lambda p,i:(p[0]>>8,p[1]>>8)==(x,y),what=f'to cell {x},{y}')
    def leave(s,number=None):
        """by the exit with this number in the room's list (any if None)"""
        assert not s.outside(),"leave: he is on a world map"
        r=s.room();E=exits(r)
        for t in range(6):
            n=s.walk(lambda p,i:i is not None and (number is None or i==number),what=f'to exit {number}');c=s.cell()
            if n!='room':
                for _ in range(60):
                    if s.room()!=r or s.jumped(c):break
                    s.e.run(5)
                s.enter_wait()
            if not s.outside():s.settle()
            if s.room()!=r:return s.room()
            if number is not None and E[number][4]==r and abs(s.cell()[0]-E[number][5])+abs(s.cell()[1]-E[number][6])<8:return r      # another part of the same room
        raise Stuck(f'exit {number} of room {r:X} leads nowhere')
    def to(s,*goals):
        """on foot over several rooms to one of these"""
        import rooms;n=0
        while s.room() not in goals:
            n+=1;r=s.room();x,y=s.cell()
            if n>60:raise Stuck(f'going round in circles in room {r:X} on the way to {[hex(g) for g in goals]}')
            _,can,_=s.floor().search(s.pos());w=rooms.way(r,x,y,goals,set(can),shut=30 if n<30 else 5)
            if not w:raise Stuck(f'no chain of rooms from {r:X} to {[hex(g) for g in goals]}')
            s.trace.append(('to',hex(r),(x,y),'exits',w[:8]));s.leave(w[0])
    def enter_wait(s):s.e.run(90);s.enter()
    # ---- the world maps: steps of 8 dots (C23619-C239C3), wall bits of the two cells above the new place (C262AE), 192 x 128 cells; places 7 bytes each at 7E7E00 (C232D7)
    def spot(s):return s.W(0x283)>>3,s.W(0x285)>>3
    def shut(s,x,y,bits=3):
        w=s.w;x%=192;y%=128;v=w[0x7000+2*w[0x5800+(y>>1)*96+(x>>1)]+(y&1)];return (v if x&1 else v>>4)&bits
    def places(s):return [(s.w[a]&127,s.w[a+1]&63) for a in range(0x7e00,0x7e00+7*s.w[0x1b38],7) if s.w[a]&128]
    def travel(s,x,y,door=False):
        """on the world map to the cell x, y of 16 dots (as in the list of places); door: where the place can be entered (bit 2 of both cells, C239AE)"""
        for t in range(8):
            p=s.spot();todo=[p];seen={p:None};goal=None
            for q in todo:
                if (q[0]>>1,q[1]>>1)==(x,y) and (not door or s.shut(q[0]-1,q[1]-1,4) and s.shut(q[0],q[1]-1,4)):goal=q;break
                for d,(dx,dy) in DIR.items():
                    n=((q[0]+dx)%192,(q[1]+dy)%128)
                    if n not in seen and not s.shut(n[0]-1,n[1]-1) and not s.shut(n[0],n[1]-1):seen[n]=(q,d);todo.append(n)
            if goal is None:raise Stuck(f'no way on map {s.room():X} from {p} to {x},{y}; places {s.places()}')
            way=[]
            while seen[goal]:way.append((seen[goal][1],goal));goal=seen[goal][0]
            r=s.room()
            for d,n in way[::-1]:
                for _ in range(40):
                    if s.spot()==n and not s.W(0x283)&7 and not s.W(0x285)&7:break
                    s.e.run(1,d)
                    if s.room()!=r:s.enter_wait();return
                else:break
            s.e.run(4)
            if s.spot()==way[0][1] if way else True:return
        raise Stuck(f'map {s.room():X}: not at {x},{y} but at {s.spot()}')
    def visit(s,x,y):
        """into the place at x, y"""
        r=s.room();w=s.w;P={(w[q]&127,w[q+1]&63):bytes(w[q+3:q+7]) for q in range(0x7e00,0x7e00+7*w[0x1b38],7) if w[q]&128}      # a big place has several cells: the first that can be reached
        same=[q for q in P if P[q][:2]==P.get((x,y),b'??')[:2] and abs(q[0]-x)+abs(q[1]-y)<4] or [(x,y)]
        for q in sorted(same,key=lambda q:q!=(x,y)):
            try:s.travel(*q,True);break
            except Stuck as no:last=no
        else:raise last
        for _ in range(12):
            if s.room()!=r:s.enter_wait();return s.room()
            s.e.tap('A',wait=30)
        raise Stuck(f'the place {x},{y} of map {r:X} does not open')
    def board(s):
        """on foot to the Dactyls or the Epoch, where they were left (7E029A; the Epoch with wings 7E0290), and up"""
        x,y=(s.W(0x290),s.W(0x292)) if s.story()>=0xd2 else (s.W(0x29a),s.W(0x29c))
        if max(abs(s.W(0x283)-x),abs(s.W(0x285)-y))>40:                              # near it already (a clearing two steps high): straight to it
            for q in((x-1)>>4,(y-1)>>4),(x>>4,y>>4):
                try:s.travel(*q);break
                except Stuck as no:last=no
            else:raise last
        for n in range(4):
            if n==2:                                                                 # something in the way both times: around it
                try:s.travel(x>>4,y>>4)
                except Stuck:pass
            for a,goal,less,more in ((0x283,x,'LEFT','RIGHT'),(0x285,y,'UP','DOWN'))[::1-2*(n&1)]:      # right onto it, the other way round next time
                for _ in range(30):
                    if abs(s.W(a)-goal)<2:break
                    s.e.run(1,more if s.W(a)<goal else less)
                s.e.run(6)
            s.e.tap('A',wait=150)
            if s.story()<0xd2 or s.w[0x28f]:break                                    # 7E028F: in the air (Epoch)
    def landable(s,x,y):
        """spots of 8 dots where the Epoch can come down, near ones first: 2 x 3 cells must be free of walls and places (C24531)"""
        ok=lambda a,b:not any(s.shut(a-i,b+j,7) for i in(0,1) for j in(-1,0,1))
        return sorted(((a,b) for a in range(2*x-11,2*x+13) for b in range(2*y-11,2*y+13) if ok(a,b)),key=lambda q:abs(q[0]-2*x-1)+abs(q[1]-2*y-1))
    def fly(s,x,y,at=None):
        """over the world map (Dactyl, Epoch) to the cell x, y of 16 dots, and down there; the map goes round (1536 x 1024 dots)"""
        r=s.room()
        for t in range(4):
            for a,goal,size,(less,more) in ((0x283,at[0]*8+4 if at else 16*x+8,1536,('LEFT','RIGHT')),(0x285,at[1]*8+4 if at else 16*y+8,1024,('UP','DOWN'))):
                for _ in range(900):
                    d=(goal-s.W(a)+size//2)%size-size//2
                    if abs(d)<4:break
                    s.e.run(1,more if d>0 else less)
                s.e.run(20)
            if s.spot()==at if at else abs((16*x+8-s.W(0x283)+768)%1536-768)<8 and abs((16*y+8-s.W(0x285)+512)%1024-512)<8:break
        s.e.tap('A',wait=150)                                                     # down; another A would lift off again
        if s.room()!=r:s.enter_wait()
        return s.room()
    # ---- texts, people, things
    def beside(s,x,y):
        """to a cell next to x, y and turned to it"""
        side={(x,y+1):'UP',(x,y-1):'DOWN',(x-1,y):'RIGHT',(x+1,y):'LEFT'}
        s.walk(lambda p,i:(p[0]>>8,p[1]>>8) in side,what=f'beside {x},{y}');s.e.run(3,side.get(s.cell(),'UP'));s.e.run(4)
    def lock(s,x,y,a,bit):
        """a console that wants L and R held with A; a, bit: the flag that shows it worked"""
        s.go(x,y);s.e.run(20,'UP')
        for _ in range(4):
            if s.w[0x10000+a]&bit:s.settle();return
            s.e.run(4,'L','R');s.e.run(4,'L','R','A');s.e.run(20);s.settle()
        raise Stuck(f'the console at {x},{y} in room {s.room():X} does not work')
    def towards(s,k,far=0x140):
        """direction to somebody who stands right beside the hero, else None"""
        x,y,_=s.pos();a,b=s.W(0x1800+2*k)-x,s.W(0x1880+2*k)-y
        if not 0xa0<=max(abs(a),abs(b))<=far or min(abs(a),abs(b))>0x58:return None
        return ('RIGHT' if a>0 else 'LEFT') if abs(a)>abs(b) else ('DOWN' if b>0 else 'UP')
    def reach(s,k,tries=None):
        """up to somebody, who may walk about; False when a scene began on the way"""
        none=0;s.over=False;ban=set();doors=0
        for t in range(tries or s.patience):
            if t>24:s.over=True                                                   # he cannot get closer, whatever he tries
            if not s.control():return False
            if s.towards(k) or s.over and s.towards(k,0x260):return True
            a,b=s.W(0x1800+2*k),s.W(0x1880+2*k);x,y,l=s.pos();near=lambda p,i:0xb0<=max(abs(p[0]-a),abs(p[1]-b))<=(0x238 if s.over else 0x138) and min(abs(p[0]-a),abs(p[1]-b))<=0x48;f=s.floor();f.ban=ban;way=f.way((x,y,l),near)
            if not way:f=s.floor(hidden=False);f.ban=ban;way=f.way((x,y,l),near)
            if not way:
                none+=1;s.e.run(20);s.free()
                if none==3 and doors<3 and s.doors():none=0;doors+=1
                s.over=none>5;continue                          # nobody gets near: across a counter
            p0=s.pos()
            for d,(tx,ty,_) in way[:max(4,len(way)-16)]:                         # a long way in one go, near him a few steps at a time
                dx,dy=DIR[d];goal=tx if dx else ty;old=None;same=0;t0=s.e.frame
                if max(abs(s.pos()[0]-tx),abs(s.pos()[1]-ty))>0x180:break                          # off the way
                while (goal-(s.pos()[0] if dx else s.pos()[1]))*(dx or dy)>8 and same<6 and s.e.frame-t0<150:
                    s.e.run(1,d,*(('B',) if same>3 and s.sand() else ()));q=s.pos()[:2];same=same+1 if q==old else 0;old=q
                    if not s.control():return False
            if s.pos()==p0:none+=1;s.over=none>5;ban.add((*p0[:2],way[0][0]))
        raise Stuck(f'object {k} at {s.stands(k)} in room {s.room():X} cannot be reached from {s.cell()}')
    def press(s,x,y,d,until=None):
        """stands in a cell, looks in a direction and presses A (organs, switches, chests)"""
        for _ in range(4):
            s.go(x,y);s.e.run(6,d);s.e.tap('A',wait=8)
            if not s.control() or until and until():s.settle();return True
        raise Stuck(f'nothing happens at {x},{y} looking {d} in room {s.room():X}')
    def bump(s,k,tries=60):
        """walks into somebody until his scene begins"""
        for _ in range(tries):
            if not s.reach(k):s.settle();return True
            d=s.towards(k,0x260)
            for _ in range(12):
                s.e.run(1,d)
                if not s.control():s.settle();return True
        raise Stuck(f'nothing happens on touching object {k} at {s.stands(k)} in room {s.room():X}')
    def chase(s,k,until,frames=4000):
        """after somebody who runs away, dashing (B), and A as soon as he is near"""
        end=s.e.frame+frames;way=None;age=99;idle=0;last='DOWN'
        while s.e.frame<end and s.stands(k)[0]<64:
            if until():s.settle();return True
            if not s.control():                                                   # a short scene: on at once when it is over
                if s.w[0x126]:s.look();s.e.tap('A',wait=1)
                else:s.e.run(1)
                continue
            d=s.towards(k,0x200)
            if d:s.e.run(1,d,'B');s.e.run(2,'A',d,'B');s.e.run(1,d,'B');continue
            x,y,l=s.pos();a,b=s.W(0x1800+2*k),s.W(0x1880+2*k)
            if age>10 or not way:way=s.floor().way((x,y,l),lambda p,i:abs(p[0]-a)+abs(p[1]-b)<0x280);age=0
            if not way:s.e.run(1,last,'B');age=99;continue
            last,(tx,ty,_)=way[0];d=last;dx,dy=DIR[d];q=s.pos()[:2];s.e.run(1,d,'B');age+=1
            left=((tx if dx else ty)-(s.pos()[0] if dx else s.pos()[1]))*(dx or dy);idle=idle+1 if s.pos()[:2]==q else 0
            if left<=24 or idle>2:way.pop(0);idle=0
        return until()
    def talk(s,k,tries=40,until=None):
        """presses A at somebody or something; until(): what shows that it worked, where no text or scene follows"""
        pressed=False
        for _ in range(tries):
            if not s.reach(k):
                s.settle()
                if pressed or until and until():return True                                         # the answer came a little late
                continue
            s.e.run(3,s.towards(k,0x260));s.e.tap("A",wait=5);pressed=True
            for _ in range(12):                                                    # some answer only after a moment
                if not s.control() or until and until():break
                s.e.run(4)
            if until and until():s.settle();return True
            if not s.control():s.settle();return True
        raise Stuck(f'object {k} at {s.stands(k)} in room {s.room():X} does not answer')
    def settle(s,limit=4000,answer=None):
        """texts and scenes to their end, fights won, until the player has the controls again"""
        n=quiet=0;r=s.room()
        while n<limit:
            if s.room()!=r:s.enter_wait();r=s.room()
            if s.fight():s.win();continue
            if s.control():
                quiet+=1
                if quiet>3:return
                s.e.run(4);n+=1;continue
            quiet=0;s.e.tap('A',wait=8);n+=1
        raise Stuck(f'no controls after {limit} presses, room {s.room():X}, story {s.story():02X}')
    def foes(s):
        """hit points of the enemies who stand"""
        return tuple(s.W(0x5fb0+0x80*q) for q in range(8))
    def book(s):
        """every fight that is played goes on a list: room, enemies (work/play/fights.txt)"""
        try:
            with open(R/'work'/'play'/'fights.txt','a') as f:f.write('%d %s\n'%(s.room(),' '.join('%02X'%v for v in sorted(s.w[0xaf0d+q] for q in range(8) if s.w[0xaf0d+q]!=0xff))))
        except OSError:pass
    def hand(s,row):
        """the hand of the battle menu to a row of the orders (0 attack, 1 techs, 2 items), lists and targets closed first; False when nobody's orders are open. 7E95D5 whose, 95DB which list, 9609 a target is chosen, 95DC+ the rows"""
        w=s.w
        for _ in range(12):
            q=w[0x95d5]
            if q>2:return False
            if w[0x95db] or w[0x9609]:s.e.tap('B',wait=8)
            elif w[0x95dc+q]==row:return True
            else:s.e.tap('UP' if w[0x95dc+q]>row else 'DOWN',wait=6)
        return False
    def win(s,limit=6000):
        """everybody who is ready attacks; where the enemies' hit points stop falling, another target, then the techs one after the other; where nothing helps, the party runs (L and R). With `strong` the party's strength is raised, as a well trained one"""
        s.fights+=1;s.trace.append(('fight',s.room(),s.cell(),s.e.frame));s.book();best=None;since=s.e.frame;way=s.first;turn=0
        for i in range(limit):
            if not s.fight():s.e.run(30);return
            if s.strong:
                for q in range(3):
                    if 0<s.W(0x5e30+0x80*q)<=999:s.w[0x5e30+0x80*q:0x5e32+0x80*q]=(999).to_bytes(2,'little');s.w[0x5e34+0x80*q]=max(s.w[0x5e34+0x80*q],60)
            if s.e.frame>s.until+30000:break
            f=s.foes();h=(s.w[0x12000],sum(x for x in f if 1<x<65000))
            if best is None or h[0]!=best[0] or h[1]<best[1]:best=h;since=s.e.frame                 # only a new low counts: some heal themselves
            t=s.e.frame-since;new=way if t<1500 else {'attack':'other','other':'tech','tech':'run','run':'attack'}[way]
            if new!=way:s.trace.append((new,f,s.e.frame));way=new;since=s.e.frame
            turn+=1
            if getattr(s,'aim',None):                                             # a certain target: the hand goes there from the first one (the head of a Lavos spawn, never its shell)
                for k in ['B','A',*s.aim,'A']:s.e.tap(k,wait=12)
            elif getattr(s,'plan',None):                                           # a plan for this fight: lists of keys, one after the other for whoever is ready
                for k in s.plan[turn%len(s.plan)]:s.e.tap(k,wait=10)
            elif way in('attack','other') and s.w[0x95d5]<3 and (s.w[0x95db] or not s.w[0x9609] and s.w[0x95dc+s.w[0x95d5]]):s.hand(0)      # a list was left open, or the hand is not on Attack: A would open the items for ever
            elif way=='attack':s.e.tap('A',wait=8)
            elif way=='other':                                                    # attack, but not the enemy the hand shows first
                for k in ['A']+['RIGHT','DOWN','LEFT','UP'][turn%4:][:1]*(1+turn//4%3)+['A']:s.e.tap(k,wait=10)
            elif way=='tech':
                for k in ['DOWN','A']+['DOWN']*(turn%4)+['A']+['RIGHT']*(turn//4%3)+['A','B','B']:s.e.tap(k,wait=10)
            else:s.e.run(60,'L','R')
        raise Stuck(f'fight in room {s.room():X} without end, at {s.cell()}, objects {s.w[0x12000]} of {s.count(s.room())}, foes {s.foes()}')
