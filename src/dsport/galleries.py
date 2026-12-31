"""The pages of the Extras as v0.36 had them (texts, pictures, colours), made from the DS's files in the player's own copy; encyclopages.py and atlas.py then lay out their texts anew.
galleries.py check: compares with v0.36's files (src/ or work/old_inputs/: main11, monsters11, other11, plans11, front11.romdata). galleries.py write <file>: a pickle {page: (six bytes and 2304 of layout, picture)}, both unpacked.
Needs Pillow and numpy (the reduction to 16 colours is Pillow's). A layout: 8 rows of 16 colours, then 32 x 32 places (letter + 1024 * row of colours); a picture lies at the cell in the six bytes."""
import sys,struct,re,pickle,textwrap
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import numpy as np
from PIL import Image
from roms import *
from chips import overlay,lz10
from text import msgs
NIGHT=np.array((22,22,26))                                              # behind the pictures; colour 0
def un(n):z=ds(n);return lz10(z) if z[0]==16 else z
def rgb(z):return (((np.frombuffer(z,'<u2')[:,None]>>np.array([0,5,10]))&31)*255//31).astype(np.uint8)
def snes(c):return (((np.asarray(c,np.uint16).reshape(-1,3)*31+127)//255)@np.array([1,32,1024],'<u2')).astype('<u2').tobytes()
def tiles(z):
    h,w=z.shape;t=z.reshape(h//8,8,w//8,8).transpose(0,2,1,3).reshape(-1,8,8);o=np.zeros((len(t),32),np.uint8)
    for b in range(4):o[:,(b&1)+16*(b>>1):16*(b>>1)+16:2]=np.packbits(t>>b&1,axis=2)[:,:,0]
    return o.tobytes()
def picture(a,limit=(256,192),n=16):
    """(width and height in cells, tiles, 16 colours); a larger one is made smaller"""
    a=a.convert('RGB')
    if a.width>limit[0] or a.height>limit[1]:a.thumbnail(limit,Image.Resampling.LANCZOS)
    w=(a.width+7)//8;h=(a.height+7)//8;b=Image.new('RGB',(8*w,8*h),tuple(int(v) for v in NIGHT));b.paste(a,((8*w-a.width)//2,(8*h-a.height)//2));b=b.quantize(n,method=0,dither=Image.Dither.NONE)
    c=b.getpalette()[:48];c=np.array(c+[0]*(48-len(c))).reshape(-1,3);i=np.argmin(((c[:n]-NIGHT)**2).sum(axis=1));z=np.array(b);z=np.where(z==i,0,np.where(z==0,i,z)).astype(np.uint8);c[[0,i]]=c[[i,0]];return w,h,tiles(z),snes(c)
# ---- the page around it
class Layout:
    def __init__(s):s.c=np.zeros((32,32),'<u2')
    def put(s,y,t,row=0,x=None):
        x=(32-len(t))//2 if x is None else x;assert 0<=x and x+len(t)<=32,t;s.c[y,x:x+len(t)]=np.frombuffer(t.encode('ascii'),np.uint8).astype('<u2')+1024*row
def head(size=0,cell=0,w=0,h=0):return struct.pack('<HHBB',size,cell,w,h)
def ink():
    """the four rows of the letters and the row of the background"""
    g=bytes.fromhex('00002108410c621083108314a418c51ce620082949318b35ee4193523867de7b');return b''.join((bytes(4)+bytes.fromhex(v)).ljust(32,b'\0') for v in('ac3dff7f','ac3dff7f','ac3dff7f','ac3d396b')),g
def page(l,colours=bytes(32),h=None):a,g=ink();return (h or head())+a+colours+bytes(64)+g+l.c.tobytes()
def clean(t):
    for i,n in enumerate(('Crono','Marle','Lucca','Robo','Frog','Ayla','Magus')):t=t.replace('{c5}{%02x}'%(183+i),n)
    for k,v in(('53','Fire'),('5d','Light'),('5e','Water'),('58','Shadow')):t=t.replace('{'+k+'}','('+v+')')
    t=' '.join(re.sub(r'\{..\}','',t).split()).replace(': / ',': ').replace(' / - ',' - ').replace(' / / ',' / ').strip(' -');return t.translate(str.maketrans('áéíóúñÁÉÍÓÚÑü’…–','aeiounAEIOUNu\'.-')).encode('ascii','replace').decode()
def art(n,w=256,screen=False):
    """a picture of the DS's menus: tiles of 256 colours in rows of w dots, or placed by a screen file"""
    g=np.frombuffer(un(n+'_ncg.bin')[8:],np.uint8).reshape(-1,8,8);t=g[np.frombuffer(un(n+'_nsc.bin')[12:],np.uint8)[:1024].reshape(32,32).astype(int)] if screen else g.reshape(-1,w//8,8,8)
    return Image.fromarray(rgb(un(n+'_ncl.bin')[8:])[t.transpose(0,2,1,3).reshape(-1,8*t.shape[1])])
class Text(Layout):
    """a page with a title, a number and a line of keys"""
    def wrap(s,y,t,row=0,x=1,n=30):
        if t=='Dummy':return y
        for q in textwrap.wrap(clean(t),n):s.put(y,q,row,x);y+=1
        return y
    def title(s,t,j,n,keys='< > Select   L R 10   B Back'):v=f'{j+1}/{n}';s.put(1,t,1,1);s.put(1,v,3,31-len(v));s.c[(2,25),1:31]=3073;s.put(26,keys,3);return s
    def with_(s,pic,at,left=None):w,h,g,c=pic;return page(s,c,head(len(g),(32-w)//2 if left is None else left,w,h)[:2]+struct.pack('<H',32*at+((32-w)//2 if left is None else left))+bytes((w,h))),g
def listed(name,L,j,keys):
    """seven names of a list, the chosen one with the hand"""
    l=Text();v=f'{j+1}/{len(L)}';l.put(1,name,0,2);l.put(1,v,0,30-len(v));a=min(max(j-3,0),len(L)-7)
    for q in range(a,a+7):
        y=5+3*(q-a)
        for k,t in enumerate(textwrap.wrap(L[q],25)):l.put(y+k,t,0 if q==j else 3,5)
        if q==j:l.c[y,2:4]=2,3
    l.put(26,keys);return page(l),b''
def ending(j):
    E=msgs('ex_ending');l=Text().title('Endings   ',j,13);t=clean(E[j+26] if j<12 else "Dream's Epilogue")[:30];l.put(4,t,2);a=E[j]+'  '+E[j+13] if j<12 else 'Clear all three Dimensional Vortex routes. Speak to a guide, follow Magus and defeat the Dream Devourer.'
    n=min(10,17-len(textwrap.wrap(clean(a),30)));l.wrap(max(6,n+7),a);return l.with_(picture(art(f'menu/Extra/ending/{j:03d}_NEW'),(104,8*n)),6) if n>2 else (page(l),b'')
# ---- illustrations: 1114-1132
def illustration(j):
    w,h,g,c=picture(art(f'menu/Extra/illust/{j:03d}'));l=Layout()
    l.put(25,f'{j+1:02}  '+clean(msgs('ex_illust')[j]));return page(l,c,head(len(g),0,w,h)),g
# ---- enemies: 161A-170F
def records():
    """number of the text -> (figure, frame, colours, hit points), in the DS's order"""
    o=bytes(overlay(9));a=arm9();out={}
    for i,t in enumerate(msgs('ex_mon')):
        if t:n,k=struct.unpack_from('<HH',o,126328+20*i if i<158 else 124568+20*(i-160));out[i]=(n,k,struct.unpack_from('<H',a,0x58d4a+12*n)[0],struct.unpack_from('<H',a,403560+24*n)[0])
    return out
REC=records()
SIZE=(((8,8),(16,16),(32,32),(64,64)),((16,8),(32,8),(32,16),(64,32)),((8,16),(8,32),(16,32),(32,64)))
def frame(n,k,whole=False):
    b=f'Chara/Chara_{n:04d}.';d=un(b+'NCER');t=un(b+'NCGR')[48:];many,kind=struct.unpack_from('<HH',d,24);step=16 if kind else 8;off=24+struct.unpack_from('<I',d,28)[0];count,_,at=struct.unpack_from('<HHI',d,off+k*step);z=np.zeros((256,256),np.uint8)
    for i in reversed(range(count)):
        a,b,c=struct.unpack_from('<HHH',d,off+many*step+at+6*i);x=(b+128&511)-128;y=(a+128&255)-128;w,h=SIZE[a>>14][b>>14];p=(c&1023)*(32<<d[32]);q=np.frombuffer(t[p:p+w*h//2],np.uint8)
        q=np.stack((q&15,q>>4),axis=-1).reshape(h//8,w//8,8,8).transpose(0,2,1,3).reshape(h,w)
        if b&4096:q=q[:,::-1]
        if b&8192:q=q[::-1]
        r=z[y+128:y+128+h,x+128:x+128+w];r[q>0]=q[q>0]
    if whole:return z                                                     # the figure stands at 128, 128
    a,b=np.nonzero(z);return z[a.min():a.max()+1,b.min():b.max()+1]
def piece(i,k=None):n,f,p,_=REC[i];z=frame(n+263,f if k is None else k);return Image.fromarray(np.dstack([rgb(un(f'Chara/ObjPlt_{p:04d}.NCLR')[40:72])[z],(z>0).astype(np.uint8)*255]))
def group(*parts):
    """enemies that stand together: (number, x, y, frame), the ones behind first"""
    q=[(piece(i,*k),x,y) for i,x,y,*k in parts];o=Image.new('RGBA',(max(x+t.width for t,x,y in q),max(y+t.height for t,x,y in q)))
    for t,x,y in q:o.alpha_composite(t,(x,y))
    return o
def figure(i):
    if i in(170,171):return group((171,0,32),(170,0,0))
    if i in(197,198,220,221):m=197 if i<220 else 220;return group((m+1,0,0),(m,66,51,int(i==m)))
    if i in(199,200,201):return group((200,0,32),(201,13,33),(199,0,0))
    if i in(208,209):return group((209,0,20),(209,102,20),(209,51,0),(208,43,24))
    if i in(210,211):return group(*[(211,x,y) for x,y in((39,0),(3,25),(75,25),(15,62),(63,62))],(210,33,34))
    if 214<=i<=219:v=i&~1;return group((v+1,24,40),(v,0,0))
    if 224<=i<=226:return group((224,38,0),(225,0,33,1),(226,112,33,11))
    if 232<=i<=234:return group((232,0,0),(233,45,11),(234,112,0))
    return piece(i)
# Large ones that are partly drawn into the room: numbers of the texts -> (room, figures with their places as in the DS's scripts of the rooms, part of the room in pixels, how many times as large).
# v0.36 took them from screenshots of the fights
SCENE={(114,):(0x136,(),(112,96,144,128),4),(161,162,163):(0x1c,((163,136,160),(161,136,160),(162,136,160)),(64,72,208,176),1),(164,165):(0xdb,((164,128,168),(165,56,192),(165,200,192)),(24,76,232,228),1),
 (184,):(0x12d,((184,128,128),),(24,36,232,188),1),(189,190,191):(0x1cb,((189,128,88),(190,192,136),(191,64,136)),(24,24,232,176),1),(193,227,228):(0x1d3,((193,127,143),),(24,8,232,160),1),(212,):(0xc5,((212,128,639),),(24,541,232,693),1),
 (223,):(0x1a6,(),(64,8,192,128),1),(229,230,231):(0x1db,((230,178,109),(231,78,109)),(24,8,232,160),1)}
SCENES={i:v for k,v in SCENE.items() for i in k}
def scene(room,figures,box,times):
    import dsdraw
    x0,y0,x1,y1=box;a=Image.frombytes('RGB',(x1-x0,y1-y0),b''.join(dsdraw.draw(room,x0,y0,x1-x0,y1-y0))).convert('RGBA')
    for i,x,y in figures:
        n,k,p,_=REC[i];z=frame(n+263,k,True);t=Image.fromarray(np.dstack([rgb(un(f'Chara/ObjPlt_{p:04d}.NCLR')[40:72])[z],(z>0).astype(np.uint8)*255]));f=Image.new('RGBA',a.size);f.paste(t,(x-x0-128,y-y0-128));a.alpha_composite(f)
    return a.resize((times*a.width,times*a.height),Image.Resampling.NEAREST).convert('RGB')
def devourer():
    """the Dream Devourer as in the fight: the DS's room 592, Schala (figure 263 + 259) and the core. v0.36 had a red Lavos of its own here"""
    import dsdraw
    a=Image.frombytes('RGB',(208,144),b''.join(dsdraw.draw(592,24,16,208,144))).convert('RGBA');z=frame(263+259,0);c=rgb(un('Chara/ObjPlt_%04d.NCLR'%struct.unpack_from('<H',arm9(),0x58d4a+12*259)[0])[40:72])
    for t,x,y in((Image.fromarray(np.dstack([c[z],(z>0).astype(np.uint8)*255])),104,48),(piece(247),104,108)):a.alpha_composite(t,(x-t.width//2,y-t.height//2))
    return a
def enemy(j,i):
    a=figure(i);s=min(204/a.width,148/a.height,6);s=int(s) if s>=2 else s;z=round(s*a.width),round(s*a.height);b=a.resize(z,Image.Resampling.NEAREST);d=Image.new('RGB',(208,152),tuple(int(v) for v in NIGHT));d.paste(b,(104-z[0]//2,76-z[1]//2),b)
    return framed(j,i,d.crop(Image.fromarray((np.asarray(d)!=NIGHT).any(axis=2)).getbbox()))
def framed(j,i,d):
    w,h,g,c=picture(d);l=Layout();l.put(1,clean(msgs('ex_mon')[i])[:31],2);l.put(4,f'{REC[i][3]} HP',1);l.put(26,f'{j+1}/246   < > Select   B Info',3)
    return page(l,c,head(len(g),(32-w)//2+32*(5+(19-(d.height+7)//8)//2),w,h)),g
def last(j,i=247,own=(9,5,16,12)):
    """the Dream Devourer's page: a picture with two rows of colours, the second one for the cells around Schala (own: from and to, in cells). Here the places of the tiles stand in the layout itself, as in the first menu"""
    d=devourer().convert('RGB');W,H=d.width//8,d.height//8;x0,y0,x1,y1=own;part=d.crop((8*x0,8*y0,8*x1,8*y1));w,h,g2,c2=picture(part);rest=d.copy();rest.paste(rest.getpixel((8,60)),(8*x0,8*y0,8*x1,8*y1));_,_,g1,c1=picture(rest)
    G=[g1[32*k:32*k+32] for k in range(W*H)];row={}
    for y in range(h):
        for x in range(w):k=(y0+y)*W+x0+x;G[k]=g2[32*(y*w+x):32*(y*w+x)+32];row[k]=5
    l=Layout();l.put(1,clean(msgs('ex_mon')[i])[:31],2);l.put(4,f'{REC[i][3]} HP',1);l.put(26,f'{j+1}/246   < > Select   B Info',3);T={}
    for k,t in enumerate(G):l.c[6+k//W,(32-W)//2+k%W]=128+T.setdefault(t,len(T))+1024*row.get(k,4)
    a,g=ink();return head(32*len(T))+a+c1+c2+bytes(32)+g+l.c.tobytes(),b''.join(T)
def small(j,i):
    """an enemy's page: its picture, name, hit points, places and what it does"""
    d=Image.new('RGB',(80,80),(18,34,58));a=scene(*SCENES[i]) if i in SCENES else devourer().convert('RGB') if i==247 else figure(i);s=min(78/a.width,78/a.height,3)
    if a.mode=='RGB':b=a.resize((round(s*a.width),round(s*a.height)),Image.Resampling.LANCZOS);d.paste(b,(40-b.width//2,40-b.height//2))
    else:s=int(s) if s>=1 else s;b=a.resize((round(s*a.width),round(s*a.height)),Image.Resampling.NEAREST);d.paste(b,(40-b.width//2,40-b.height//2),b)
    w,h,g,c=picture(d,(240,160));q=np.flatnonzero(np.frombuffer(c,'<u2')==0x1c82)
    if len(q):                                                                     # the colour behind the figure: nothing
        t=np.frombuffer(g,np.uint8).reshape(-1,2,8,2).copy();m=np.full((len(t),8),255,np.uint8)
        for k in range(4):z=t[:,k//2,:,k%2];m&=z if int(q[0])>>k&1 else ~z
        t&=~m[:,None,:,None];g=t.tobytes()
    l=Text().title('Bestiary',j,246,'A Zoom   L R 10   B Back');y=l.wrap(4,msgs('ex_mon')[i],2,12,19);l.put(y+1,f'{REC[i][3]} HP',1,12);y=l.wrap(y+3,msgs('ex_monspot')[i],0,12,19);v=msgs('ex_montec')[i] or '???'
    if i==247:v='Attack the core under Schala. Its attacks change at 16000 HP. Win to receive Dreamseeker.'
    l.put(max(15,y),'Actions' if i!=247 else 'Battle',1,1);l.wrap(max(17,y+1),v);return l.with_((w,h,g,c),4,1)
# ---- things, techs, songs, maps
def things():
    """1236-1341: name, description and place of each thing; behind them eleven copies of the first page"""
    T=[(i,t) for i,t in enumerate(msgs('item')) if t.startswith('{3e}') and clean(t)];D,W=msgs('item_mes2'),msgs('ex_itemget');out=[]
    for j,(i,t) in enumerate(T):
        l=Text().title('Items            ',j,len(T));y=l.wrap(4,t,2);y=l.wrap(y+1,D[i])+1;s=W[i-10 if i>=303 else i]
        if s and s!='Dummy':l.put(y,'Locations         ',1,1);y=l.wrap(y+1,s)
        l.put(23,'File    In bag',1,1);out.append((page(l),b''))
    return out+[out[0]]*(279-len(out))
def tech(j,n):
    l=Text().title('Tech',j,116);l.put(17,clean(msgs('tech')[j+1])[:31],2);l.wrap(19,msgs('tec_mes')[j+1]);return l.with_(picture(art(n,144),(112,96)),4)
ERAS=(('genshi','Prehistory'),('genshi_mura','Prehistory - Village'),('genshi_thiran','Prehistory - Tyranno'),('kodai','Antiquity'),('kodai_tenjou','Antiquity - Zeal'),('kodai-rakka','Antiquity - Fall'),('kodai_houkai','Antiquity - Ruins'),('tyusei','Middle Ages'),
 ('tyusei_magan','Middle Ages - Magus'),('tyusei_Hashi','Middle Ages - Bridge'),('tyusei_Fiona','Middle Ages - Fiona'),('gendai','Present'),('gendai_fiona','Present - Fiona'),('mirai','Future'))
def era(j):n,t=ERAS[j];l=Text().title('Maps          ',j,14,'A Maps   < > Select   B Back');l.put(22,t,2);return l.with_(picture(art('minimap/bg/'+n,screen=True).crop((0,16,256,172)),(232,136)),4)
def room(n):
    """a treasure map; its width does not stand in the file: the one is taken with which the tiles fit together best"""
    g=np.frombuffer(un(n+'_ncg.bin')[8:],np.uint8).reshape(-1,8,8);c=rgb(un(n.split('_')[0]+'_ncl.bin')[8:]).astype('int16');g=g[:len(g)//2*2];m=len(g);e=c[g[:,[0,7],:]]
    fit=lambda w:np.minimum(170,np.abs(e[w:,0]-e[:-w,1]).sum(axis=2)).mean()+.15*abs(np.log(m/(w*w)));W=[w for w in range(8,129) if m%w==0 and 8<=m//w<=128];w=min([w for w in W if w%8==0 and m//w%8==0] or W,key=fit)
    return Image.fromarray(c[g.reshape(-1,w,8,8).transpose(0,2,1,3).reshape(-1,8*w)].astype(np.uint8))
def plan(j,n):
    a=room(n);a.thumbnail((240,172),Image.Resampling.LANCZOS);a.thumbnail((104,104),Image.Resampling.LANCZOS);return Text().title('Map  '+n.split('/')[-1].replace('_','-'),j,518).with_(picture(a,(104,104),8),14-(a.height+7)//16)
# ---- notes
NOTES={0x180e:('Movies require MSU-1.','Check the .msu and .pcm','files in the game folder.'),0x1818:('Cannot load this file.','No changes were saved.'),0x1819:('Inventory full.','No changes were saved.'),0x1817:('Game saved.',)}
def note(n):
    l=Layout()
    if n in NOTES:
        for i,t in enumerate(NOTES[n]):l.put(11+2*i,t)
        l.put(18,'A  OK')
    else:l.put(13,'Save changes to this file?');l.put(16,'Yes',x=10);l.put(16,'No',x=21);l.c[16,(18,7)[n-0x1815]:][:2]=2,3      # the hand
    return page(l),b''
# ---- the first menu: 1805-180C. Here the layout names its tiles itself; encyclopages.menu() draws the finished nine pictures from these
PAPER={2:(189,180,164),3:(189,180,164),4:(164,156,148),5:(164,156,148),6:(123,123,123)}
def paper():
    """the paper of the original's file screen: four tiles of three bits a dot at 3FE424"""
    o=np.zeros((16,16),np.uint8)
    for k in range(4):
        t=np.frombuffer(SNES[0x3fe424+24*k:0x3fe43c+24*k],np.uint8);z=np.unpackbits(t[0:16:2][:,None],axis=1)+2*np.unpackbits(t[1:16:2][:,None],axis=1)+4*np.unpackbits(t[16:][:,None],axis=1);o[k//2*8:k//2*8+8,k%2*8:k%2*8+8]=z
    return o
def first(j):
    import inputs
    z=paper();c=np.zeros((16,16,3),np.uint8)
    for k,q in PAPER.items():c[z==k]=q
    a=np.tile(c,(14,16,1));G=np.array(inputs.GREY,np.uint8);F=np.frombuffer(inputs.font11(),np.uint8).reshape(-1,2,8,2)
    for y,h in((8,24),(32,152),(184,32)):a[y:y+h,48:208]=G[np.array(inputs.window(160,h))]
    def write(x,y,t):
        for i,q in enumerate(t):
            g=np.unpackbits(F[ord(q),0,:,0][:,None],axis=1)+2*np.unpackbits(F[ord(q),0,:,1][:,None],axis=1);s=a[y:y+8,x+8*i:x+8*i+8];s[g>0]=np.array(((0,0,0),(0,0,0),(111,119,132),(255,255,255)),np.uint8)[g[g>0]]
    write(104,16,'Extras');write(64,196,'A Select  B Back')
    for i,t in enumerate(('Movies','Art Gallery','Music','Techs','Bestiary','Items','Endings','Maps')):write(88,48+16*i,t)
    write(66,48+16*j,'\2\3');m=Image.fromarray(a).quantize(15,method=0,dither=Image.Dither.NONE);c=np.array([0,0,0]+(m.getpalette()[:45]+[0]*45)[:45]).reshape(-1,3);g=tiles(np.asarray(m).astype(np.uint8)+1);T={};l=Layout()
    for k in range(896):l.c[k//32,k%32]=0x1080+T.setdefault(g[32*k:32*k+32],len(T))
    return page(l,snes(c),head(32*len(T))),b''.join(T)
def files(d):return [k[:-8] for k in sorted(FILES) if k.startswith(d) and 'ncg' in k]
FILMS=('Reflections','Robo','Ayla','The Masamune','Magus','Dactyl Riders','The Epoch','Crono','Wedding Ceremony','Fall of Guardia')
def make(quick=False):
    out={0x1100+j:(page(Layout()),b'') for j in range(10)};out.update({0x1805+j:first(j) for j in range(8)});out.update({0x110a+j:listed('Movies',FILMS,j,'A Play  START Skip  B Back') for j in range(10)});out.update({0x1114+j:illustration(j) for j in range(31)});out.update({0x1133+j:ending(j) for j in range(13)})
    out.update({0x1140+j:small(j,i) for j,i in enumerate(REC)});out.update({0x161a+j:last(j) if i==247 else framed(j,i,scene(*SCENES[i])) if i in SCENES else enemy(j,i) for j,i in enumerate(REC)})
    out.update({0x1236+j:v for j,v in enumerate(things())});out.update({0x134d+j:tech(j,n) for j,n in enumerate(files('menu/Extra/skill/'))});out.update({0x13c1+j:era(j) for j in range(14)});S=[clean(t).strip() for t in msgs('bgm')[:69]]
    out.update({0x13cf+j:listed('Music',S,j,'A Play   L R 10   B Back') for j in range(69)});out.update({0x1414+j:plan(j,n) for j,n in enumerate(files('menu/Extra/treasure/')) if not quick});out.update({n:note(n) for n in(0x180e,0x1815,0x1816,0x1817,0x1818,0x1819)});return out
if __name__=='__main__':
    P=make('quick' in sys.argv)                                                 # quick: without the 518 treasure maps, which take most of the time
    if sys.argv[1:2]==['write']:Path(sys.argv[2]).write_bytes(pickle.dumps(P));print(len(P),'pages');sys.exit()
    sys.path.insert(0,str(ROOT/'src'));from lz09 import decode
    import collections
    old={}
    for n in('main','monsters','other','plans','front'):old.update(pickle.loads(next(q for q in(ROOT/'src'/f'{n}11.romdata',ROOT/'work'/'old_inputs'/f'{n}11.romdata') if q.exists()).read_bytes()))
    new={a+j for j,i in enumerate(REC) if i in SCENES or i==247 for a in(0x1140,0x161a)}|set(range(0x1805,0x180d));C=collections.Counter();bad=[]
    for n,(a,g) in sorted(P.items()):
        x,y=old[n];x=x[:6]+decode(x[6:]);y=y if 0x1805<=n<0x180d else decode(y);r=(a[:6]==x[:6],a[6:262]==x[6:262],a[262:]==x[262:],g==y);k='drawn anew' if n in new else 'the same' if all(r) else 'other picture only' if r[0] and r[2] else 'OTHER LAYOUT';C[k]+=1
        if k=='OTHER LAYOUT':bad.append((hex(n),r))
    print(len(P),'pages:',dict(C),'| not made:',[hex(n) for n in sorted(old) if n not in P]);print(bad[:12],len(bad));sys.exit(bool(bad))
