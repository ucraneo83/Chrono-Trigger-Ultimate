"""Every test on the one ROM in build/rooms.sfc: run_all.py [--jobs N] [--slow F] [--story FIRST LAST] [--only name ...] [--skip name ...]

Works on Windows and on Linux. --jobs runs that many tests side by side (leave it at 1 on a busy machine), --slow stretches the time limits.
Summary in work/regress.txt, full output of each test in work/regress/<name>.log. The exit code is 0 only when every test passed.
A test is good when it ends with exit code 0 and prints no line that begins with FAIL; one that prints SKIP is counted by itself. The ROM must be the same at the end as at the start."""
import argparse,hashlib,os,shutil,subprocess,sys,time
from pathlib import Path
R=Path(__file__).resolve().parents[1];OUT=R/'work'/'regress';WIN=sys.platform=='win32'
ROM=R/'build'/'rooms.sfc';ENEMIES=R/'build'/'enemies.sfc';FILMS=R/'build'/'msu'/'Chrono Trigger - Ultimate.sfc'
NOFIGHT={540,541,545,551,552,558,559,560,561,562,564,566,568,572,629,576}          # rooms without a fight of their own: not for t_foes
SMALL='lying worlds title eot columns hall hall2 ngplus ending save battle exit items names misc places chests shops gear pitmoves pitrules pittrain pitprize pitsounds zpack'.split()

class Job:
    def __init__(s,name,args,minutes=5,locks=(),after=()):
        s.name=name;s.args=[str(a) for a in args];s.minutes=minutes;s.locks=set(locks);s.after=set(after);s.p=None;s.good=None;s.left=False

def jobs(story):
    rooms=sorted({int(a.split(':')[0]) for a in (R/'work'/'entall.txt').read_text().split()});T=lambda n:f'tests/t_{n}.py'
    J=[Job(n,[T(n)]) for n in ('doors','scripts','commands','camera','borrowed','texts','copies','tiles','marks','walkfights','prison','whirls','figures','final','shades','titlepics','savecount','gearfx','oldsave','pages','closed','table','usable','condensed','effects','songs')]
    J+=[Job('menus',['tests/tour.py','equip','lists','duals','triples','desc'],10)]               # lists that scroll, descriptions; its pictures are for looking at
    J+=[Job('encyclo',[T('encyclo')],10),Job('files',[T('files')],10)]                          # the Extras' pages; first start without a save, the three files
    J+=[Job('live',[T('live')],10)]                                                    # needs the recording of the DS game (work/nds/live), says SKIP without it
    J+=[Job('walk',[T('walk')],15),Job('mapscenes',[T('mapscenes')],25)]
    J+=[Job(n,[T(n)],10) for n in SMALL]
    J+=[Job('lists',[T('lists')],10,['control']),Job('original',[T('original'),'build/rooms.sfc',1,12,40,200,240,80,97,127,169,244,246],15,['control']),Job('shields',[T('shields')],25,['control'])]      # these write work/control.sfc
    J+=[Job('extras',[T('extras'),'compare','build/rooms.sfc',3,16]),Job('all',[T('all')],10),Job('pieces',[T('pieces')],10),Job('truth',[T('truth')],10),Job('layers',[T('layers')],10),Job('mapmenu',[T('mapmenu')],10,after=['story']),Job('classic',[T('classic')])]
    if (R/'toolchain'/'asar').exists():J+=[Job('enemies',['src/dsport/build_rooms.py','build/tree/Native36.sfc','build/enemies.sfc','--arena'],10)]
    J+=[Job('arena',[T('arena'),0,80],15,after=['enemies'])]
    J+=[Job('foes',[T('foes'),*[r for r in rooms if r>531 and r not in NOFIGHT]],25)]
    J+=[Job(f'rooms{i+1}',[T('rooms'),166*i,166*i+166],10) for i in range(3)]                   # all rooms up to 1EF
    J+=[Job('films',[T('films')],10,['msu']),Job('filmsync',[T('filmsync')],5,['msu'],['films']),Job('old',[T('old')],3),Job('story',['tests/story.py',*(story or ['all'])],240,['msu'],['films'])]                                # both use build/msu
    J+=[Job('endings',['tests/endings.py'],150,['msu'],['story'])]                    # from the states the story chain has left: twelve endings, two of them in both forms
    J+=[Job('quests',['tests/story.py',*quests()],300,['msu'],['story'])]              # the optional content: Black Omen, side quests, Lost Sanctum, Vortex, Fair, ending 13
    J+=[Job('fightbook',[T('fightbook')],2,after=['quests'])]                         # a list: which rooms' fights were fought in all this
    J+=[Job('scenes',[T('scenes')],100)]
    return J

def quests():
    """first and last step after the story in tests/chapters.py"""
    import re;n=re.findall(r'^@(?:step|quest\([^)]*\))\ndef (\w+)',(R/'tests'/'chapters.py').read_text(encoding='utf-8'),re.M);return n[n.index('revive')+1],n[-1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()[:16]
def judge(j,code):
    t=(OUT/f'{j.name}.log').read_text(encoding='utf-8',errors='replace').splitlines();fail=sum(l.lstrip().startswith('FAIL') for l in t);n=lambda w:sum(l.startswith(w) for l in t)
    j.good=code==0 and not fail;j.left=j.good and any(l.startswith('SKIP') for l in t);more=f'FAIL lines {fail}, PASS lines {sum("PASS" in l for l in t)}'
    if j.name=='story':more=f'{n("ok ")} steps, '+(next((l[:150] for l in t if l.startswith('STUCK')),'none stuck'))
    if j.name=='quests':more=f'{n("ok ")} steps, '+(next((l[:150] for l in t if l.startswith('STUCK')),'none stuck'))
    if j.name=='endings':more=f'complete {sum("mark: all there" in l for l in t)}, '+(next((l[:200] for l in t if l.startswith(('PASS','FAIL'))),'no result'))
    seen=sum(any(k in l for k in('PICTURE:','BAG:','GEAR:')) for l in t)
    if j.name in('story','quests','endings') and seen:j.good=False;more+=f', a line PICTURE, BAG or GEAR {seen} times'
    if j.name=='scenes':more=f'ok {n("ok")}, stuck {n("STUCK")}, not reached {n("none")}'
    return f'{"SKIPPED" if j.left else "ok" if j.good else "BAD"} {j.name} exit {code}, {more}, {time.time()-j.t0:.0f} s'

def main():
    a=argparse.ArgumentParser();a.add_argument('--jobs',type=int,default=1);a.add_argument('--slow',type=float,default=1)
    a.add_argument('--story',nargs=2,default=['title','revive']);a.add_argument('--only',nargs='*');a.add_argument('--skip',nargs='*',default=[]);a=a.parse_args()
    J=[j for j in jobs(a.story) if (not a.only or j.name in a.only) and j.name not in a.skip];names={j.name for j in J}
    unknown=set((a.only or [])+a.skip)-{j.name for j in jobs(a.story)};assert not unknown,f'no such test: {unknown}'
    for d in (OUT,R/'work'/'shots',R/'work'/'play',R/'work'/'emu'):d.mkdir(parents=True,exist_ok=True)
    if 'enemies' in names:ENEMIES.unlink(missing_ok=True)
    if 'arena' in names and 'enemies' not in names:assert ENEMIES.exists(),'build/enemies.sfc is missing and there is no assembler to make it'
    if a.jobs>1:J.sort(key=lambda j:-j.minutes)                                    # the long ones first
    start=sha(ROM);log=open(R/'work'/'regress.txt','w',encoding='utf-8',newline='\n')
    def say(t):print(t,flush=True);log.write(t+'\n');log.flush()
    say(f'ROM {start} start {time.strftime("%H:%M")}, {len(J)} tests, {a.jobs} side by side');wait=list(J);run=[];ready=set()
    while wait or run:
        busy=set().union(*(j.locks for j in run)) if run else set()
        for j in list(wait):
            if len(run)>=a.jobs:break
            if j.locks&busy or (j.after&names)-ready:continue
            if j.name=='story':shutil.copyfile(ROM,FILMS)
            j.f=open(OUT/f'{j.name}.log','wb');j.t0=time.time();j.p=subprocess.Popen([sys.executable,'-u','-I','-X','utf8',*j.args],cwd=R,stdout=j.f,stderr=subprocess.STDOUT);run.append(j);wait.remove(j);busy|=j.locks
        time.sleep(.5)
        for j in list(run):
            code=j.p.poll()
            if code is None and time.time()-j.t0>60*j.minutes*a.slow:j.p.kill();j.p.wait();code='stopped, too long'
            if code is not None:j.f.close();run.remove(j);ready.add(j.name);say(judge(j,code))
    end=sha(ROM);bad=[j.name for j in J if not j.good];say(f'ROM {end} end {time.strftime("%H:%M")}'+('' if end==start else ' BAD: the ROM changed during the run'))
    left=[j.name for j in J if j.left];say(f'{len(J)-len(bad)-len(left)} of {len(J)} passed'+(', skipped (something they need is not here): '+' '.join(left) if left else '')+(', BAD: '+' '.join(bad) if bad else ''));log.close();return 1 if bad or end!=start else 0
if __name__=='__main__':sys.exit(main())
