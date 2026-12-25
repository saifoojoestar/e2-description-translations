"""Build content-addressed translations from the public storefront only."""
import hashlib, json, os, re, subprocess, time, urllib.request
from pathlib import Path
IMAGE='libretranslate/libretranslate@sha256:c8c79a3cb672ca300b0b34f2091c3ccf8027676305abd0f2a357d595e7e78bba'
CODES='ar fr de es it pt tr ur hi bn fa ru id ms vi th zh-Hans ja ko nl pl uk tl sw he el sv ro'.split()
def request(url,body=None):
    req=urllib.request.Request(url,data=json.dumps(body).encode() if body else None,headers={'User-Agent':'E2-Translation-Batch/1.0 (+https://github.com/saifoojoestar/e2-description-translations)','Content-Type':'application/json'})
    with urllib.request.urlopen(req,timeout=90) as r:
        return json.load(r)

def descriptions():
    products=request('https://e2srv.com/api/catalog')['products']
    if not products: raise RuntimeError('No products returned')
    result={}
    for p in products:
        for details in [False,True]:
            raw=p['desc_en']+('\n'+p['long_desc_en'] if details else '')
            text=re.sub(r'\n+', '\n',re.sub('<[^>]*>', '\n',raw)).strip()
            if text: result[hashlib.sha256(text.encode()).hexdigest()]=text
    return result

def translate(lang,items):
    path=Path('data',lang+'.json')
    old=json.loads(path.read_text()) if path.exists() else {}
    data={k:old[k] for k in items if k in old}
    missing=[k for k in items if k not in data]
    print(lang,len(missing),'new descriptions')
    if missing:
        docker('run','-d','--name','lt','-p','127.0.0.1:5000:5000','-e','LT_LOAD_ONLY=en,'+lang,IMAGE)
        try:
            for attempt in range(80):
                try:
                    codes=[l['code'] for l in request('http://127.0.0.1:5000/languages')]
                    if lang in codes: break
                except OSError: pass
                time.sleep(3)
            else:
                docker('logs','--tail','20','lt')
                raise RuntimeError('Model not ready')
            for k in missing:
                out=request('http://127.0.0.1:5000/translate',dict(source='en',target=lang,q=items[k],format='text'))['translatedText']
                if not isinstance(out,str) or not out.strip(): raise ValueError('empty result')
                data[k]=out
        finally:
            docker('rm','-f','lt')
    if data!=old:
        path.write_text(json.dumps(data,ensure_ascii=False,sort_keys=True,indent=2)+'\n')

def docker(*args):
    subprocess.run(['docker',*args],check=True)
if __name__=='__main__':
    targets=os.environ.get('TARGETS','ar')
    items=descriptions()
    print(len(items),'unique source texts')
    Path('data').mkdir(exist_ok=True)
    failed=[]
    for code in CODES if targets=='all' else targets.split():
        if code not in CODES: raise ValueError('Unknown target')
        try: translate(code,items)
        except Exception as error:
            print(code,error)
            failed.append(code)
            if len(failed)>=3: break
    available=[code for code in CODES if Path('data',code+'.json').exists()]
    Path('data/languages.json').write_text(json.dumps(available)+'\n')
    if failed: raise SystemExit('Failed: '+','.join(failed))
