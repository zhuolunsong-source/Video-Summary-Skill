"""Prepare an application-local Windows Python ZIP; no system installation."""
import argparse,hashlib,json,os,urllib.request,zipfile
from pathlib import Path
def main():
 p=argparse.ArgumentParser();p.add_argument('--root',required=True,type=Path);a=p.parse_args();root=a.root.resolve()
 if not (root/'SKILL.md').is_file():raise SystemExit('Root must be a skill folder.')
 for name in ['WINDIR','ProgramFiles','ProgramFiles(x86)']:
  if os.environ.get(name) and root.is_relative_to(Path(os.environ[name]).resolve()):raise SystemExit('Protected directory forbidden')
 runtime=root/'runtime/python';cache=root/'state/downloads';runtime.mkdir(parents=True,exist_ok=True);cache.mkdir(parents=True,exist_ok=True)
 def fetch(url,target):
  with urllib.request.urlopen(url,timeout=60) as r:target.write_bytes(r.read())
 def extract(archive,destination):
  with zipfile.ZipFile(archive) as z:
   for n in z.namelist():
    if not (destination/n).resolve().is_relative_to(destination.resolve()):raise ValueError('Unsafe archive path')
   z.extractall(destination)
 archive=cache/'python-3.12.10-embed-amd64.zip';fetch('https://www.python.org/ftp/python/3.12.10/python-3.12.10-embed-amd64.zip',archive);extract(archive,runtime)
 with urllib.request.urlopen('https://pypi.org/pypi/pip/25.0.1/json',timeout=60) as r:meta=json.load(r)
 wheel=next(x for x in meta['urls'] if x['filename']=='pip-25.0.1-py3-none-any.whl');path=cache/wheel['filename'];fetch(wheel['url'],path)
 if hashlib.sha256(path.read_bytes()).hexdigest()!=wheel['digests']['sha256']:raise ValueError('pip SHA256 mismatch')
 site=runtime/'Lib/site-packages';site.mkdir(parents=True,exist_ok=True);extract(path,site)
 (runtime/'python312._pth').write_text('python312.zip\n.\nLib/site-packages\n../../scripts\nimport site\n',encoding='ascii')
 print(runtime/'python.exe',flush=True)
if __name__=='__main__':main()
