"""Local ASR: JSON, timestamped TXT and SRT; no external transcription service."""
import argparse,json,os,sys,hashlib
from pathlib import Path
from runtime_support import configure
configure()
ROOT=Path(__file__).resolve().parents[1];DLL_HANDLES=[]
def libraries():
 import site
 for folder in site.getsitepackages():
  base=Path(folder)/'nvidia'
  if os.name=='nt' and base.exists():
   for d in sorted({p.parent for p in base.rglob('*.dll')}):
    os.environ['PATH']=str(d)+os.pathsep+os.environ.get('PATH','');DLL_HANDLES.append(os.add_dll_directory(str(d)))
 # Linux dynamic loader paths must be set before importing the native backend.
 if sys.platform.startswith('linux') and not os.environ.get('VIDEO_READING_LIBS_READY'):
  dirs=[str(d) for f in site.getsitepackages() for d in (Path(f)/'nvidia').glob('*/lib')]
  if dirs:
   os.environ['LD_LIBRARY_PATH']=os.pathsep.join(dirs+[os.environ.get('LD_LIBRARY_PATH','')]);os.environ['VIDEO_READING_LIBS_READY']='1';os.execv(sys.executable,[sys.executable,*sys.argv])
def stamp(s,srt=False):
 ms=round(s*1000);h,ms=divmod(ms,3600000);m,ms=divmod(ms,60000);sec,ms=divmod(ms,1000)
 return f'{h:02}:{m:02}:{sec:02}'+(f',{ms:03}' if srt else '')
def main():
 p=argparse.ArgumentParser();p.add_argument('video',nargs='?');p.add_argument('--out');p.add_argument('--model');p.add_argument('--language');p.add_argument('--device',choices=['auto','cpu','cuda']);p.add_argument('--self-check',action='store_true');p.add_argument('--replace',action='store_true');a=p.parse_args();libraries()
 import ctranslate2
 from faster_whisper import WhisperModel
 if a.self_check:
  import av,docx,PIL,imageio_ffmpeg
  print(json.dumps({'cuda_devices':ctranslate2.get_cuda_device_count(),'ffmpeg':imageio_ffmpeg.get_ffmpeg_exe()}));return
 if not a.video or not a.out:p.error('video and --out required')
 video=Path(a.video).resolve();assert video.is_file(),video
 out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
 if (out/'transcript.json').exists() and not a.replace:raise SystemExit('Output exists. Use another folder or --replace.')
 config=json.loads((ROOT/'runtime.json').read_text()) if (ROOT/'runtime.json').exists() else {}
 model=a.model or str(ROOT/'models'/config.get('model','large-v3'));device=a.device or config.get('device','auto')
 chosen='cuda' if device!='cpu' and ctranslate2.get_cuda_device_count()>0 else 'cpu'
 if device=='cuda' and chosen!='cuda':raise SystemExit('CUDA requested but unavailable.')
 def recognize(dev):
  engine=WhisperModel(model,device=dev,compute_type='int8_float16' if dev=='cuda' else 'int8')
  segments,info=engine.transcribe(str(video),language=a.language,beam_size=5,vad_filter=True,word_timestamps=True)
  rows=[]
  for s in segments:
   rows.append({'start':s.start,'end':s.end,'text':s.text,'avg_logprob':s.avg_logprob,'no_speech_prob':s.no_speech_prob,'words':[{'start':w.start,'end':w.end,'word':w.word,'probability':w.probability} for w in s.words or []]})
   (out/'transcript.partial.json').write_text(json.dumps(rows,ensure_ascii=False),encoding='utf-8');print(stamp(s.end),flush=True)
  return rows,info
 try:rows,info=recognize(chosen)
 except RuntimeError as exc:
  if device=='cuda' or chosen=='cpu':raise
  print(f'GPU failed ({exc}); restarting on CPU.',flush=True);chosen='cpu';rows,info=recognize(chosen)
 result={'video':str(video),'bytes':video.stat().st_size,'mtime_ns':video.stat().st_mtime_ns,'model':model,'device':chosen,'language':info.language,'duration':info.duration,'segments':rows}
 (out/'transcript.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
 (out/'transcript.txt').write_text('\n'.join(f'[{stamp(s["start"])} - {stamp(s["end"])}] {s["text"].strip()}' for s in rows),encoding='utf-8')
 (out/'transcript.srt').write_text('\n\n'.join(f'{i}\n{stamp(s["start"],True)} --> {stamp(s["end"],True)}\n{s["text"].strip()}' for i,s in enumerate(rows,1)),encoding='utf-8')
 print('DONE',chosen,flush=True)
if __name__=='__main__':main()
