"""Keep caches and temporary files inside the skill, without persistent OS changes."""
import os,sys,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def configure():
 for name in ('WINDIR','ProgramFiles','ProgramFiles(x86)'):
  base=os.environ.get(name)
  if base and ROOT.resolve().is_relative_to(Path(base).resolve()):raise SystemExit('Use an IT-approved writable workspace, outside protected system directories.')
 state=ROOT/'state'
 paths={'TEMP':state/'tmp','TMP':state/'tmp','TMPDIR':state/'tmp','PIP_CACHE_DIR':state/'pip-cache','HF_HOME':state/'huggingface','XDG_CACHE_HOME':state/'cache','PYTHONPYCACHEPREFIX':state/'pycache'}
 for name,path in paths.items():path.mkdir(parents=True,exist_ok=True);os.environ[name]=str(path)
 os.environ['PYTHONNOUSERSITE']='1';os.environ['PIP_CONFIG_FILE']=os.devnull
 tempfile.tempdir=str(state/'tmp');sys.pycache_prefix=str(state/'pycache')
