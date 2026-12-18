"""Create isolated runtime, install dependencies, and prefetch a local ASR model."""
import argparse,json,os,subprocess,sys,shutil
from pathlib import Path
from runtime_support import configure
configure()
ROOT=Path(__file__).resolve().parents[1]
def main():
 p=argparse.ArgumentParser();p.add_argument('--device',choices=['auto','cpu','cuda'],default='auto');p.add_argument('--model',default='large-v3');p.add_argument('--index-url',default='https://pypi.org/simple');p.add_argument('--portable',action='store_true');a=p.parse_args()
 if sys.version_info<(3,10):raise SystemExit('Python 3.10+ required; use install.ps1 on Windows.')
 env=ROOT/'.venv';py=Path(sys.executable) if a.portable else env/('Scripts/python.exe' if os.name=='nt' else 'bin/python')
 if a.portable:
  if not Path(sys.executable).resolve().is_relative_to((ROOT/'runtime').resolve()):raise SystemExit('--portable requires the Python runtime inside this skill/runtime folder')
 elif not py.exists():
  import venv
  venv.EnvBuilder(with_pip=True).create(env)
 def run(*args):subprocess.run([str(py),*args],check=True)
 run('-m','pip','install','--index-url',a.index_url,'--timeout','30','--retries','2','-r',str(ROOT/'requirements.txt'))
 # NVIDIA wheel packages supply local CUDA libraries without a system toolkit.
 gpu=a.device=='cuda' or (a.device=='auto' and shutil.which('nvidia-smi') is not None)
 if gpu:
  try:run('-m','pip','install','--index-url',a.index_url,'--timeout','30','--retries','2','nvidia-cublas-cu12>=12,<13','nvidia-cudnn-cu12>=9,<10')
  except subprocess.CalledProcessError:
   if a.device=='cuda':raise
   print('GPU dependency install failed; selecting CPU.',flush=True);gpu=False
 code="from faster_whisper.utils import download_model; download_model(%r, output_dir=%r)"%(a.model,str(ROOT/'models'/a.model))
 run('-c',code)
 run(str(ROOT/'scripts/transcribe.py'),'--self-check')
 (ROOT/'runtime.json').write_text(json.dumps({'python':str(py),'model':a.model,'device':'auto' if gpu else 'cpu'},indent=2),encoding='utf-8')
 print('Ready. Model downloaded. GPU usability is checked during actual inference.')
if __name__=='__main__':main()
