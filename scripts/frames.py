"""Extract animation comparison candidates at actual recorded timestamps."""
import argparse,json,subprocess
from pathlib import Path
from runtime_support import configure
configure()
def main():
 p=argparse.ArgumentParser();p.add_argument('video');p.add_argument('--at',type=float,required=True);p.add_argument('--offsets',type=float,nargs='+',default=[0,12,25]);p.add_argument('--out',required=True);a=p.parse_args()
 import imageio_ffmpeg
 out=Path(a.out);out.mkdir(parents=True,exist_ok=True);rows=[]
 for offset in a.offsets:
  t=a.at+offset
  if t<0:raise SystemExit('Timestamp must be nonnegative')
  path=out/f'frame-{t:010.3f}.png'
  if path.exists():raise SystemExit(f'Frame exists: {path}')
  subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-nostdin','-v','error','-i',str(Path(a.video).resolve()),'-ss',str(t),'-frames:v','1',str(path)],check=True)
  if not path.exists() or not path.stat().st_size:raise SystemExit(f'No frame at {t}; check duration')
  rows.append({'video':str(Path(a.video).resolve()),'seconds':t,'image':path.name,'reviewed':False})
 (out/f'frames-{a.at:010.3f}.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
 print('Candidates extracted; inspect animations before selecting.')
if __name__=='__main__':main()
