"""Fail on prohibited Chinese forms; list English glossary terms for human review."""
import argparse,csv,json,re,zipfile,xml.etree.ElementTree as E
from pathlib import Path
from runtime_support import configure
configure()
ROOT=Path(__file__).resolve().parents[1]
def main():
 p=argparse.ArgumentParser();p.add_argument('file');a=p.parse_args();path=Path(a.file)
 if path.suffix.lower()=='.docx':
  with zipfile.ZipFile(path) as z:
   chunks=[]
   for n in z.namelist():
    if n.startswith('word/') and n.endswith('.xml'):
     root=E.fromstring(z.read(n));chunks.extend(''.join(t.text or '' for t in para.iter('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}t')) for para in root.iter('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}p'))
   text='\n'.join(chunks)
 else:text=path.read_text(encoding='utf-8-sig')
 terms=list(csv.DictReader((ROOT/'references/terminology.tsv').open(encoding='utf-8-sig'),delimiter='\t'))
 errors=[{'term':'预防治疗','required':'预防性治疗','count':text.count('预防治疗')}] if '预防治疗' in text else []
 review=[{'english':r['English'],'required':r['中文']} for r in terms if re.search(r'(?<![A-Za-z])'+re.escape(r['English'])+r'(?![A-Za-z])',text,re.I)]
 print(json.dumps({'errors':errors,'english_terms_to_review':review,'note':'English original titles/references are allowed; inspect context. Chinese translations require manual glossary review.'},ensure_ascii=False,indent=2));raise SystemExit(1 if errors else 0)
if __name__=='__main__':main()
