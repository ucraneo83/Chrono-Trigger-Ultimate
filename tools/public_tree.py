"""The tree for the public repository: public_tree.py <empty folder or checkout of the public repository> [commit]
Takes the tracked files of a commit without those in PRIVATE and stops when anything looks personal, internal or like game data. The words to look for that are personal themselves stand in
work/private_words.txt (one a line, not in git); without that file it stops, too. Nothing is committed or uploaded here."""
import re,subprocess,sys
from pathlib import Path
R=Path(__file__).resolve().parents[1]
PRIVATE={'CLAUDE.md','tools/cloud_kit.py'}                                              # how the work is organised here
INTERNAL=[r'[A-Z]:[/\\](?:Users|ClaudeCode)',r'%USERPROFILE%',r'OneDrive',r'[\w.]+@gmail',r'\bsession_[0-9A-Za-z]{10,}',r'\blocal_[0-9a-f]{8}-',r'BEGIN [A-Z ]*PRIVATE KEY',r'gh[pousr]_[0-9A-Za-z]{20,}']
def git(*a):return subprocess.run(['git',*a],cwd=R,capture_output=True,check=True).stdout
def main():
    out=Path(sys.argv[1]);commit=sys.argv[2] if len(sys.argv)>2 else 'HEAD';words=[w.strip() for w in (R/'work'/'private_words.txt').read_text(encoding='utf8').splitlines() if w.strip()];bad=[]
    files=[f for f in git('ls-tree','-r','--name-only','-z',commit).decode().split('\0') if f and f not in PRIVATE];put={}
    look=re.compile('|'.join(INTERNAL+[r'(?<![A-Za-z])'+re.escape(w)+r'(?![A-Za-z])' for w in words]),re.I)
    for f in files:
        b=git('show',f'{commit}:{f}');put[f]=b
        if b'\0' in b[:8000]:bad.append(f'{f}: binary');continue
        if len(b)>400_000:bad.append(f'{f}: {len(b)} bytes, too long for a source')
        for n,l in enumerate(b.decode('utf8','replace').splitlines(),1):
            m=look.search(l)
            if m and f!='LICENSE' and f!='tools/public_tree.py':bad.append(f'{f}:{n}: {m[0]!r}')
    if bad:print('\n'.join(bad[:60]));sys.exit(f'{len(bad)} places to clean first; nothing written')
    old=[p for p in out.rglob('*') if p.is_file() and '.git' not in p.relative_to(out).parts] if out.exists() else []
    gone=[p for p in old if p.relative_to(out).as_posix() not in put]
    for f,b in put.items():p=out/f;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
    for p in gone:p.unlink()                                                            # until build 7 they were only named, and stayed
    print(len(put),'files written to',out,'| removed, because they are not in the tree any more:',[p.relative_to(out).as_posix() for p in gone])
main()
