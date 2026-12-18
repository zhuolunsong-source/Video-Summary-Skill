"""Install all skill resources and configure an isolated runtime (Python 3.10+)."""
import argparse,os,shutil,subprocess,sys
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--destination',type=Path);p.add_argument('--device',choices=['auto','cpu','cuda'],default='auto');p.add_argument('--model',default='large-v3');p.add_argument('--index-url',default='https://pypi.org/simple');p.add_argument('--portable-python',action='store_true');a=p.parse_args()
root=Path(__file__).resolve().parent;dest=a.destination or root.parent/'video-reading-configured'
dest=dest.resolve()
for name in ('WINDIR','ProgramFiles','ProgramFiles(x86)'):
 if os.environ.get(name) and dest.is_relative_to(Path(os.environ[name]).resolve()):raise SystemExit('Choose an approved workspace outside protected system directories.')
if dest.exists():raise SystemExit(f'Destination exists: {dest}. Review before updating.')
shutil.copytree(root,dest,ignore=shutil.ignore_patterns('.venv','models','__pycache__','runtime.json','.git','runtime','state'))
runner=sys.executable;extra=[]
if a.portable_python:
 if os.name!='nt':raise SystemExit('Bundled portable ZIP preparation currently supports Windows x64 only.')
 subprocess.run([sys.executable,str(dest/'scripts/portable_python.py'),'--root',str(dest)],check=True)
 runner=str(dest/'runtime/python/python.exe');extra=['--portable']
subprocess.run([runner,str(dest/'scripts/bootstrap.py'),*extra,'--device',a.device,'--model',a.model,'--index-url',a.index_url],check=True)
print(f'Installed: {dest}. Reload skills or open a new chat.')
