#!/usr/bin/env python3
"""Download individually hash-verified Debian packages from a verified Packages.xz."""
import argparse, concurrent.futures, hashlib, json, lzma, pathlib, subprocess
p=argparse.ArgumentParser();p.add_argument('index',type=pathlib.Path);p.add_argument('dest',type=pathlib.Path);p.add_argument('packages',nargs='+');p.add_argument('--base',default='https://deb.debian.org/debian');a=p.parse_args()
a.dest.mkdir(parents=True,exist_ok=True)
data={}
for para in lzma.open(a.index,'rt',encoding='utf-8').read().split('\n\n'):
    v={line.split(': ',1)[0]:line.split(': ',1)[1] for line in para.splitlines() if ': ' in line and not line[0].isspace()}
    if v.get('Architecture') in ('amd64','all') and 'Filename' in v: data[v['Package']]=v
def fetch(name):
    v=data[name]; dest=a.dest/pathlib.Path(v['Filename']).name
    if not dest.exists() or hashlib.sha256(dest.read_bytes()).hexdigest()!=v['SHA256']:
        temp=dest.with_suffix('.partial')
        subprocess.run(['curl','-fsSL','--retry','2','--max-time','150','-o',str(temp),a.base+'/'+v['Filename']],check=True)
        if hashlib.sha256(temp.read_bytes()).hexdigest()!=v['SHA256']: raise SystemExit('Checksum mismatch: '+name)
        temp.replace(dest)
    print(name, v['Version'], flush=True)
    return {k:v[k] for k in ['Package','Version','Architecture','Filename','SHA256','Size'] if k in v}|{'Source':v.get('Source',name)}
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool: out=list(pool.map(fetch,a.packages))
(a.dest/'packages.json').write_text(json.dumps(out,indent=2)+'\n')
