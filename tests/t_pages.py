"""Every line of the Extras' pages against the DS game's own texts and records. No emulator: t_pages.py [rom]
Nothing here asks encyclo.py or atlas.py, which make the pages, what is right: the places of the records, the numbers of the texts and the rules are read here a second time (docs/EXTRAS.md names the
DS routines). Up to 2026-12-30 the test asked the makers themselves, and prices, places of 32 key items and eight combined techs were wrong while it passed. Words, numbers and their order are compared;
commas, colons and brackets are ours and are not."""
import sys,re,struct,collections;from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'src'/'dsport')];ARG=sys.argv[1:];sys.argv=['x']
from roms import arm9
from chips import overlay
import text;from pages import Page
A=bytes(arm9())
class Over:
    """an overlay of the DS program by its addresses"""
    def __init__(s,n,base):s.z=bytes(overlay(n));s.b=base
    def h(s,a,n=1):return struct.unpack_from(f'<{n}H',s.z,a-s.b)
    def w(s,a,n=1):return struct.unpack_from(f'<{n}I',s.z,a-s.b)
O=Over(9,0x21216e0);half=lambda a:A[a]|A[a+1]<<8
HERO={'b7':'Crono','b8':'Marle','b9':'Lucca','ba':'Robo','bb':'Frog','bc':'Ayla','bd':'Magus'};H=list(HERO.values());ELEMENT={'53':'Fire','58':'Shadow','5d':'Light','5e':'Water'}
def tokens(t):
    t=re.sub(r'\{c5\}\{(b.)\}',lambda m:HERO[m[1]],t);t=re.sub(r'\{(..)\}',lambda m:' '+ELEMENT[m[1]]+' ' if m[1] in ELEMENT else 'x' if m[1]=='72' else 'up' if m[1]=='6f' else '',t)
    return re.findall(r"[A-Za-z0-9']+|\?|\+|%",t)
T=lambda f,i:tokens(text.msgs(f)[i])
OF_ITEM=O.h(0x21417fe,6);OF_PLACE=O.h(0x2141816,6)                                     # where each kind of item begins: names, descriptions and effects; the file of places has other numbers
item=lambda c:T('item',OF_ITEM[c>>12]+(c&0xfff))
def words(p,a,b,x=1):return tokens(' '.join(p.row(y)[x:31].strip() for y in range(a,b)))
class Check:
    def __init__(s,get):
        s.get=get;s.bad=[];s.n=0
        for f in (s.things,s.enemies,s.techs,s.lists,s.endings,s.atlas,s.personal):f()
    def same(s,page,got,want):
        s.n+=1
        if got!=want:
            i=next((i for i,(a,b) in enumerate(zip(got,want)) if a!=b),min(len(got),len(want)));s.bad.append((hex(page),'page',got[max(0,i-3):i+5],'DS',want[max(0,i-3):i+5]))
    def things(s):
        shops={c for k in range(29) for c in O.h(0x2153138+0x50*k,40)}-{0};n=dict(zip((0,3,4,1,5,2),struct.unpack_from('<6H',A,0x5fb20)));L=[]
        for kind in O.h(0x2141822,6):
            t=kind>>12;q=int.from_bytes(A[0x5fb44+4*t:0x5fb48+4*t],'little')-0x2000000;L+=[half(q+2*i) for i in range(n[t])]
        s.same(0x1236,[len(L)],[259])
        for k,c in enumerate(L):
            t,i=c>>12,c&0xfff;a,z={0:(0x60aa8,8),1:(0x606ec,8),2:(0x60450,8),3:(0x60588,6),4:(0x60110,6),5:(0x60214,6)}[t];r=A[a+z*i:a+z*i+z];w=item(c)+T('item_mes2',OF_ITEM[t]+i)
            e=T('item_sub',OF_ITEM[t]+i) or T('item_mes',OF_ITEM[t]+i)
            if e:w+=['Effects',*e]
            if t==0:w+=['Attack',*(['?']*3 if r[4]&0xfb==0 else [str(A[0x6087c+5*i])])]
            if t==1:w+=['Defense',str(A[0x5fd74+3*i])]
            if t==2:w+=['Defense',str(A[0x5fcfc+3*i])]
            if t<4 and r[4]&0xfe:w+=['Usable','by',*(['All'] if r[4]&0xfe==0xfe else [h for b,h in enumerate(H) if r[4]<<b&0x80])]
            price=9900 if c==0x500c else r[0] if t==5 else r[2]|r[3]<<8
            if price and (c in shops or c==0x500c):w+=['Purchase',str(price),'G']
            if price>>1 and not r[0]&4:w+=['Sell',str(price>>1),'G']
            s.same(0x1236+k,words(s.get(0x1236+k),4,25),w+T('ex_itemget',OF_PLACE[t]+i)+['File','In','bag']);s.same(0x1236+k,words(s.get(0x1236+k),1,2),['Item','Encyclopedia',str(k+1),'259'])
    def enemies(s):
        for k in range(246):
            boss=k>=158;e=O.h(0x213fd74+20*(k-158)+4 if boss else 0x2140454+20*k+4)[0];r=A[0x62868+24*e:0x62880+24*e];g=A[0x61b64+10*e:0x61b6e+10*e];i=k+2 if boss else k;p=s.get(0x1140+k)
            v=[r[0]|r[1]<<8,r[15],r[13],g[0]|g[1]<<8,g[8],g[2]|g[3]<<8];v=[['?']*3 if e==231 else [str(q)] for q in v]
            s.same(0x1140+k,words(p,4,12,12),T('ex_mon',i)+['HP',*v[0],*(['BOSS'] if boss else []),'Defense',*v[1],'Magic','Defense',*v[2],'EXP',*v[3],'TP',*v[4],'G',*v[5]])
            w=[]
            for label,a in (('Treasure',4),('Charm',6)):
                c=g[a]|g[a+1]<<8
                if c:w+=[label,*item(c)]
            el=[]
            for word,f in (('Weak',lambda x:0<x<4),('Absorbs',lambda x:x>127),('Immune',lambda x:x==0)):
                q=[n for n,x in zip(('Light','Shadow','Water','Fire'),r[16:20]) if f(x)]
                if q:el+=[word,*(['All'] if len(q)==4 else q)]
            if e==231:el=['?']*3
            if el:w+=['Elements',*el]
            m=T('ex_montec',i);first=re.split(r' */ |\n',text.msgs('ex_montec')[i].strip())[0].strip();w+=['Locales',*T('ex_monspot',i),*([] if first.endswith(':') else ['Techs']),*m]
            t=' '.join(p.row(y)[1:31].strip() for y in range(12,25));s.same(0x1140+k,tokens(re.sub(r'(Treasure|Charm|Elements): ---','',t)),w)
    def techs(s):
        cost=lambda n:str(A[0x60ef4+(n&0x7f)])
        for t in range(1,117):
            if t<57:L=[((t-1)//8,t,cost(t))]
            else:r=A[0x61420+15*t:0x6142f+15*t];q=A[0x60f3c+3*(r[0]&0x7f):0x60f3f+3*(r[0]&0x7f)];L=sorted((h,r[11+j],cost(r[5+j])) for j,h in enumerate(q) if h<7)
            p=s.get(0x134c+t);s.same(0x134c+t,words(p,17,25),T('tech',t)+T('tec_mes',t)+[w for h,n,m in L for w in (H[h],*T('tech',n),'MP',m)])
            s.same(0x134c+t,words(p,1,2),['Dojo',('Single','Dual','Triple')[len(L)-1],'Techs',str(t),'116'])
    def lists(s):
        """films and songs: seven lines, the chosen one lit"""
        film=[T('ex_illust',30+v) for v in O.w(0x21410ac,10)];song=[tokens(t) for t in text.msgs('bgm')]
        for first,L in ((0x110a,film),(0x13cf,song)):
            for k in range(len(L)):
                p=s.get(first+k);lines=[];lit=None                                       # a long title takes two lines, one below the other; titles stand three rows apart
                for y in range(3,26):
                    t=p.row(y)[1:31]
                    if not t.strip():continue
                    x=next(i for i,c in enumerate(t) if c!=' ')+1
                    if lines and y-lines[-1][0]==1:lines[-1][1].extend(tokens(t));lines[-1][0]=y
                    else:
                        if p.high[32*y+x]&0x1c==0:lit=len(lines)
                        lines.append([y,tokens(t)])
                at=k-(lit or 0);s.same(first+k,[lit is not None]+[w for _,l in lines for w in [*l,'/']],[True]+[w for l in L[at:at+len(lines)] for w in [*l,'/']])
        for k in range(30):s.same(0x1114+k,words(s.get(0x1114+k),0,28,0),[f'{k+1:02d}',*T('ex_illust',k)])
    def endings(s):
        for k in range(13):s.same(0x1133+k,words(s.get(0x1133+k),4,25),T('ex_ending',26+k)+T('ex_ending',k)+T('ex_ending',13+k))
    def atlas(s):
        """the pictures' treasures from the DS's list (2141BB4), place by place: the same names as often as there"""
        p=0x2141bb4;N=523;room=[]
        for k in range(N):
            n=O.h(p+10)[0];p+=12;L=[O.h(p+8*j,4) for j in range(n)];p+=8*n;ways=[]
            for _ in range(2):n=O.h(p)[0];p+=2;ways+=[O.h(p+12*j+2)[0] for j in range(n)];p+=12*n
            out=[]
            for kind,v,_,_ in L:
                if kind==3:out.append(tokens('100,000 G' if v>9999 else f'{10*v} G'))
                elif k<=0x17f:out.append(T('ex_item',v))
                else:out.append(T('ex_item',{0x4021:0xf8,0x4022:0xf9}[v]) if v in(0x4021,0x4022) else item(v))
            room.append((out,ways))
        own={};G=[]
        for era,w in enumerate((0,1,4,5,6,7,8,9)):
            q,n=O.w(0x2148454+8*w,2)
            for j in range(n):name,first=O.h(q+4*j,2);G.append((T('map',name),collections.Counter()));own.setdefault(first,len(G)-1)
        todo=collections.deque(own)
        while todo:
            k=todo.popleft();G[own[k]][1].update(' '.join(t) for t in room[k][0])
            for w in room[k][1]:
                if 0<w<N and w not in own:own[w]=own[k];todo.append(w)
        page=0x1414;total=0
        for name,want in G:
            got=collections.Counter();n=of=None
            while page<0x1414+518:
                p=s.get(page);t=p.row(1)[1:31].split();a,b=map(int,t[-1].split('/'))
                if n is not None and a!=n+1:break
                title=tokens(' '.join(t[:-1]));short=name[1:] if name[0] in('Lost','Dimensional') else name      # their first word finds no room beside the number
                if title!=short:s.same(page,title,short)
                n=a;line=' '.join(p.row(y)[1:31].strip() for y in range(17,25)).strip()
                if line:
                    assert line.startswith('Treasure: '),line
                    for q in line[10:].split(', '):m=re.fullmatch(r'(.*?)(?: x(\d+))?',q);got[' '.join(tokens(m[1]))]+=int(m[2] or 1)
                page+=1
                if a==b:break
            total+=sum(got.values());s.n+=1
            if got!=want:s.bad.append((' '.join(name),'only on our pages',dict(got-want),'only on the DS',dict(want-got)))
        s.same(page,[page,total],[0x1414+518,493])
    def personal(s):s.same(0x134c,words(s.get(0x134c),1,25),T('extra',1)+T('extra',2)+T('extra',3)+['%']+T('extra',4)+['%']+T('extra',5)+['%']+T('extra',6))
if __name__=='__main__':
    rom=(R/(ARG[0] if ARG else 'build/rooms.sfc')).read_bytes();c=Check(lambda n:Page(rom,n))
    for b in c.bad[:40]:print('  ',*b)
    print('PASS' if not c.bad else 'FAIL',c.n,'comparisons with the DS game\'s texts and records, different',len(c.bad));sys.exit(bool(c.bad))
