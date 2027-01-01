"""One build command:  python build.py
Copies src/ to build/tree, assembles, packs and checks the ROM. Nothing is written into src/ or originals/.
The byte-identical rebuild of v0.36 is the git tag v036-baseline."""
import hashlib,os,shutil,subprocess,sys,time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
R=Path(__file__).resolve().parent;tree=R/'build'/'tree'
CLEAN='06d1c2b06b716052c5596aaa0c2e5632a027fee1a9a28439e509f813c30829a9'
LOW=getattr(subprocess,'BELOW_NORMAL_PRIORITY_CLASS',0)      # workspace rule: builds run below normal; asar and Node inherit it
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
rom=R/'originals'/'Chrono Trigger (USA).sfc';assert sha(rom)==CLEAN,'originals/Chrono Trigger (USA).sfc is not the clean USA ROM'
if tree.exists():shutil.rmtree(tree)
tree.mkdir(parents=True);(tree/'asar').mkdir();(R/'build'/'cache').mkdir(exist_ok=True)
for p in (R/'src').iterdir():
    if p.is_file():shutil.copy2(p,tree/p.name)
subprocess.run([sys.executable,'-X','utf8',str(R/'src'/'dsport'/'inputs.py'),'write',str(tree)],check=True,creationflags=LOW)      # the cuts from the two games
pages=R/'build'/'pages.pickle';made=R/'src'/'dsport'/'galleries.py'
if not pages.exists() or pages.stat().st_mtime<(R/'src'/'dsport'/'classic.py').stat().st_mtime:                                          # the pages of the Extras: once, they need Pillow and numpy
    if subprocess.run([sys.executable,'-X','utf8',str(made),'write',str(pages)],creationflags=LOW).returncode:sys.exit(f'The pages of the Extras are missing. With a Python that has Pillow and numpy: python {made.relative_to(R)} write build/pages.pickle')
shutil.copy2(pages,tree/'pages.pickle')
shutil.copy2(rom,tree/rom.name);shutil.copy2(R/'toolchain'/'asar'/'asar.exe',tree/'asar'/'asar.exe')
env=dict(os.environ,PYTHONIOENCODING='utf-8',CT_CACHE=str(R/'build'/'cache'));env['PATH']=str(R/'toolchain'/'node')+os.pathsep+env['PATH'];env['CT_NODE']=str(R/'toolchain'/'node'/'node.exe')
env={k:v for k,v in env.items() if k.upper()!='NODEFAULTCURRENTDIRECTORYINEXEPATH'}      # with it set, Windows does not find asar/asar.exe
def run(s):
    t=time.time();p=subprocess.run([sys.executable,'-X','utf8',s],cwd=tree,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,creationflags=LOW,text=True,encoding='utf-8',errors='replace')
    (R/'build'/(s+'.log')).write_text(p.stdout,encoding='utf-8');return s,p.returncode,time.time()-t,(p.stdout.strip().splitlines() or [''])[-1]
def report(x):print(f'{"ok  " if x[1]==0 else "FAIL"} {x[0]:18}{x[2]:6.1f}s  {x[3][:90]}',flush=True);return x[1]==0
for s in ('actors36.py','extend36.py'):
    if not report(run(s)):sys.exit(f'stopped, see build/{s}.log')
with ThreadPoolExecutor(3) as e:good=all([report(x) for x in e.map(run,('verifygrid36.py','audit36.py'))])
out=R/'build'/'Chrono Trigger - Ultimate.sfc';shutil.copy2(tree/'Native36.sfc',out);h=sha(out);print(out.name,out.stat().st_size,h)
sys.exit(0 if good else 1)
