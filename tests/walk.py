"""Where can the hero walk? The engine's own rules, read from C08AB5-C08BC0 (step to the side), C09AD3 (what a cell is at one spot) and C09C37 (floor levels).
Places are the engine's: 256 to a cell, 16 to a dot. The hero stands at the middle of the lower edge of a box from x-7 to x+7 and y-7 to y.
Floor(cells, width).way(start, goals) gives the directions to hold; reach(start) every place he can get to. Used for the playthrough and for t_walk.py (no emulator)."""
from collections import deque
KIND=bytes.fromhex('82020282810101818303038381010181830303838202');BASE=bytes.fromhex('3d03033d7d03c33d3e23031d3dc3037d1e03233d3d03');SIDE=bytes.fromhex('0000ffff0000ffff0000ffff0000ffff0000ffff0000')
OPEN,WALL=0,1
def _solid(c,x,y):
    """class c of a cell (first property byte >> 2) at dot place x, y inside it (0-255): wall?"""
    if c<2:return c==1
    t=c-2
    if t<22:
        k=KIND[t];a=x>>(k&127)
        if k&128:a^=255
        a=(BASE[t]+a-(y>>2))&255;return bool((SIDE[t]^a)&128)
    if t==22:return x<128
    if t==23:return y<128
    if t==24:return x<128 and y>=128
    if t==25:return x>=128 and y>=128
    if t==26:return x>=128 and y<128
    if t==27:return x<128 and y<128
    return False                                                                  # 28: stairs and ladders
DIR=dict(RIGHT=(1,0),LEFT=(-1,0),DOWN=(0,1),UP=(0,-1))
class Floor:
    def __init__(s,cells,width,exits=(),blocked=()):
        """cells: three property bytes each; exits: (x, y, how many more, downwards?) ; blocked: cells where somebody stands"""
        s.c=cells;s.W=width;s.H=len(cells)//width;s.memo={};s.exit={};s.half={};s.top=None;s.gate=False;s.one=False;s.is_ready=False                       # half: exit -> which repeat of the map it is in, for rooms that repeat downwards (199: 64 rows, the exit in row 122)
        for i,(x,y,n,down) in enumerate(exits):
            for k in range(n+1):s.exit[(x%s.W,(y+k)%s.H) if down else ((x+k)%s.W,y%s.H)]=i
        s.blocked=set(blocked);s.ban=set()                                              # ban: (x, y, direction) that did not work when tried
    def spot(s,x,y):
        """(floor bits, passes to any level) at a place"""
        a,b=x>>8,y>>8
        if (a,b) in s.blocked:return 0,0
        k=(x>>4)<<14|y>>4;r=s.memo.get(k)
        if r is None:
            if not(0<=a<64 and 0<=b<(128 if s.half else 64)):r=(0,0)
            else:                                                                 # the engine counts modulo the size of the map
                p=s.c[b%s.H*s.W+a%s.W];r=(p[2]>>3&3,p[2]&32) if _solid((p[0]&127)>>2,x&255,y&255) else (p[2]&3,p[2]&4)
            s.memo[k]=r
        return r
    def free(s,x,y,level):
        b,f=s.spot(x,y)
        if f:return level!=3
        return b==3 or b!=0 and (b==level or level==3)
    def level(s,x,y,old=1):
        b,f=s.spot(x,y);return old if f else b or 1
    def step(s,x,y,l,d):
        """one dot in a direction: new (x, y, level), or None if he stands still"""
        dx,dy=DIR[d];v=16
        if dy<0 and s.top is not None and y>>8<=s.top+(not s.gate):return None                  # C05B71: nobody walks up from the row under the top limit (top); gate: in the DS's rooms into that row, too (dsrooms.asm, TopRow)
        if dx:
            e=x+dx*(0x70+v);far=lambda q,o:s.free(e if o else x+dx*0x70,q,l);A,B=y,y-0x70
            if far(A,1):
                if far(B,1):m=(dx*v,0)
                elif not far(A+16,1):m=None
                elif far(B+16,1):m=(dx*v,16)
                else:m=(0,16) if far(A+16,0) else None
            elif not far(B,1):m=None
            elif far(A-16,1):m=(dx*v,-16) if far(B-16,1) else None
            else:m=(0,-16) if far(B-16,0) else None
        else:
            base=y if dy>0 else y-0x70;e=base+dy*v;far=lambda q,o:s.free(q,e if o else base,l);A,B=x+0x70,x-0x70
            if far(A,1):
                if far(B,1):m=(0,dy*v)
                elif not far(A+16,1):m=None
                elif far(B+16,1):m=(16,dy*v)
                else:m=(16,0) if far(A+16,0) else None
            elif not far(B,1):m=None
            elif far(A-16,1):m=None if not far(B-16,1) else (-16,dy*v)
            else:m=(-16,0) if far(B-16,0) else None
        if m is None:return None
        x,y=x+m[0],y+m[1]
        if not s.free(x,y,l):return None
        return x,y,s.level(x,y,l)
    KEPT={}
    def ready(s):
        """what does not change as long as the floor is the same is kept between searches: cells at one spot, moves, open ground (a cell and its neighbours free, of one level, without exits)"""
        k=(b''.join(s.c),s.W,s.top,s.gate,tuple(sorted(s.exit.items())),tuple(sorted(s.half.items())));m=Floor.KEPT.get(k)
        if m is None:
            if len(Floor.KEPT)>40:Floor.KEPT.clear()
            plain=set()
            if not s.half:
                kind=lambda a,b:s.c[b*s.W+a][2]&7 if 0<=a<s.W and 0<=b<s.H and (s.c[b*s.W+a][0]&127)>>2==0 and (a,b) not in s.exit and (s.top is None or b>s.top+1) else -1
                for b in range(s.H):
                    for a in range(s.W):
                        v=kind(a,b)
                        if v in(1,2,3) and all(kind(a+i,b+j)==v for i in(-1,0,1) for j in(-1,0,1)):plain.add((a,b,v))
            m=Floor.KEPT[k]=({},{},plain)
        s.memo,s.moves,s.plain=m;s.near={(a+i,b+j) for a,b in s.blocked for i in(-2,-1,0,1,2) for j in(-2,-1,0,1,2)};s.is_ready=True
    def hold(s,p,d,dots=8):
        """hold a direction: (new place, exit reached or None)"""
        if not s.is_ready:s.ready()
        c=(p[0]>>8,p[1]>>8)
        if c in s.near:return s._hold(p,d,dots)
        if dots==8 and (*c,p[2]) in s.plain:return (p[0]+128*DIR[d][0],p[1]+128*DIR[d][1],p[2]),None
        k=(p,d,dots);r=s.moves.get(k)
        if r is None:r=s.moves[k]=s._hold(p,d,dots)
        return r
    def _hold(s,p,d,dots=8):
        """hold a direction: (new place, exit reached or None)"""
        q=p
        for _ in range(dots):
            n=s.step(*q,d)
            if n is None:break
            q=n;i=s.exit.get(((q[0]>>8)%s.W,(q[1]>>8)%s.H))
            if i is not None and s.half.get(i,q[1]>>8)//s.H==(q[1]>>8)//s.H:return q,i
        return q,None
    def against(s,p,d):
        """a belt of full speed under this place that runs against the way (one: rooms where nobody gets on against them, not with a dash either)"""
        a,b=p[0]>>8,p[1]>>8;v=s.c[b*s.W+a][1] if 0<=a<s.W and 0<=b<s.H else 0;return v&12==12 and d==('DOWN','UP','RIGHT','LEFT')[v&3]
    def start(s,x,y):
        p=(x<<8|0x80,y<<8|0xff);return (*p,s.level(*p))
    def search(s,p,done=None,limit=60000):
        """all places from p on: {rough place: (place, from, direction)}, exits {number: rough place}. done(place, exit): stop there"""
        key=lambda q:(q[0]>>6,q[1]>>6,q[2]);seen={key(p):(p,None,None)};todo=deque([p]);out={}
        if done and done(p,None):return seen,out,key(p)
        while todo and len(seen)<limit:
            p=todo.popleft();k=key(p)
            for d in DIR:
                if (p[0],p[1],d) in s.ban:continue
                q,i=s.hold(p,d)
                if q==p or s.one and (s.against(p,d) or s.against(q,d)):continue
                n=key(q)
                if i is not None:
                    if i not in out:out[i]=(k,d,q)
                    if done and done(q,i):n=('exit',)+n;seen[n]=(q,k,d);return seen,out,n
                    continue                                                      # he has left the room
                if n in seen:continue
                seen[n]=(q,k,d)
                if done and done(q,None):return seen,out,n
                todo.append(q)
        return seen,out,None
    def way(s,p,done):
        """[(direction, place reached)] from p to the first place where done(place, exit) holds, or None"""
        seen,_,n=s.search(p,done)
        if n is None:return None
        w=[]
        while seen[n][1] is not None:w.append((seen[n][2],seen[n][0]));n=seen[n][1]
        return w[::-1]
