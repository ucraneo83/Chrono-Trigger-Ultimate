from pathlib import Path
import struct,sys
def u(n):return struct.pack('<H',n)
def ptr(n):return n.to_bytes(3,'little')
def build():
 from notes09 import music
 # DS SSEQ, voice priority list (source track, instrument, gain, relative pitch).
 arrangements={
  93:[(0,0,69,0),(2,1,63,0),(1,2,54,0),(3,3,61,-12),(6,2,37,0),(9,3,32,-12)],
  94:[(1,1,61,-12),(4,3,71,-12),(7,2,68,-12),(3,1,44,0),(6,0,65,0),(5,2,39,0),(0,2,57,0)],
  95:[(0,0,74,0),(1,3,67,-12),(2,2,64,-12),(3,2,49,0),(6,1,52,0),(4,1,45,0),(7,1,39,-12)],
  92:[(0,1,72,-12),(1,3,64,-12),(2,2,56,-12),(3,2,51,-12),(6,1,46,0),(5,1,48,-12),(4,0,58,0)]}
 lengths=[192,96,64,72,48,32,36,24,16,12,8,6,4,3]
 def play(n,dt):
  a=[]
  while dt:
   dur=max(i for i in lengths if i<=dt and dt-i not in (1,2,5))
   a.append(n*14+lengths.index(dur))
   if n!=13:n=12
   dt-=dur
  return a
 for j,voices in arrangements.items():
  tempos,tracks=music(j);tempo=tempos[0]
  if j==93:
   tempo/=2
   tracks=[(n//2,[(s//2,p,d//2,q,v) for s,p,d,q,v in seq]) for n,seq in tracks]
  end=max(x[0]for x in tracks)
  for precision in [6,12,24]:
   if j==95 and precision<12:continue
   chans=[]
   for v,(ch,inst,gain,transpose) in enumerate(voices):
    out=[]
    if not v:out+=[240,round(tempo*1.075),242,10,247,0,40,248,0,0,253,100]
    out+=[212,220,32+inst,196,gain,198,[64,65,40,83,55,78,48][v]]
    step=precision if v>1 else min(precision,12)
    if j==95 and ch in (6,7):step=precision*2
    last=round(end/step)*step;events={}
    for start,pitch,duration,prog,volume in tracks[ch][1]:
     tick=round(start/step)*step
     if tick>=last or volume<10:continue
     if tick not in events or events[tick][0]<volume:events[tick]=(volume,pitch+transpose,max(step,round(duration/step)*step))
    when=sorted(events);clock=0;octave=None
    for t,nxt in zip(when,when[1:]+[last]):
     if clock<t:out+=play(13,t-clock)
     _,p,length=events[t]
     a,b=divmod(p,12)
     if octave!=a:
      if octave==a-1:out.append(215)
      elif octave==a+1:out.append(216)
      else:out+=[214,a]
      octave=a
     size=min(nxt-t,length)
     if nxt-t-size<=step and nxt-t<=4*step:size=nxt-t
     out+=play(b,size);clock=t+size
    if last>clock:out+=play(13,last-clock)
    out+=[235];chans.append(bytes(out))
   if sum(map(len,chans))<4650:break
  while sum(map(len,chans))>=4650:chans.pop()
  print('Score',j,precision,len(chans),sum(map(len,chans)))
  size=sum(map(len,chans))+38
  offsets=[];p=0x2000+38
  for c in chans:offsets.append(u(p));p+=len(c)
  offsets+=[u(p)]*(8-len(chans))
  track=u(size-2)+u(0x2026)+u(p)+b''.join(offsets)*2+b''.join(chans)
  assert len(track)==size
  Path('track09_%d.bin'%j).write_bytes(track)
def install(r):
 # Keep the 83 original instrument sets, sequences and percussion intact.
 def poke(off,d):r[off:off+len(d)]=d
 ptrs=bytearray(r[0x70d18:0x70e11])
 inst=bytearray(r[0x70e11:0x71871])
 drums=bytearray(r[0x71871:0x71871+83*36])
 base=0x41a000
 for n in (93,94,95,92):
  song=Path('track09_%d.bin'%n).read_bytes()
  ptrs+=ptr(base)
  inst+=bytes.fromhex('13 00 21 00 2c 00 17 00')+bytes(24)
  drums+=bytes(36)
  poke(base,song);base+=len(song)+4
 assert base<0x420000
 poke(0x418000,ptrs);poke(0x418200,inst);poke(0x418e00,drums)
 assert r[0x70ae9]==83
 r[0x70ae9]=87
 for p0,new in [(0x701ea,0x418200),(0x7050f,0x418000),(0x70515,0x418001),(0x7051b,0x418002)]:
  assert r[p0]==0xbf;poke(p0+1,ptr(new))
 r[0x705b3]=0;r[0x705b7]=0x8e;r[0x705bb]=0x41
if __name__=='__main__':build()


