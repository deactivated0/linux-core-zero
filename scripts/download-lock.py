#!/usr/bin/env python3
"""Fetch pinned binary and corresponding source inputs; reject SHA-256 mismatches."""
import argparse, concurrent.futures, hashlib, json, pathlib, subprocess
p=argparse.ArgumentParser(); p.add_argument('lock',type=pathlib.Path);p.add_argument('dest',type=pathlib.Path);p.add_argument('--sources',action='store_true');p.add_argument('--source-package');a=p.parse_args()
lock=json.loads(a.lock.read_text());a.dest.mkdir(parents=True,exist_ok=True);base=lock['debian']['base_url'];jobs=[]
def add(url,sha,out):
 jobs.append((url,sha,out))
k=lock['kernel']
add(k['url'],k['sha256'],a.dest/pathlib.PurePosixPath(k['url']).name)
add(k['signature_url'],k['signature_sha256'],a.dest/pathlib.PurePosixPath(k['signature_url']).name)
if a.sources:
 for pkg in lock['runtime_sources']:
  if a.source_package and pkg['package']!=a.source_package:continue
  for f in pkg['files']:
   add(base+'/'+pkg['directory']+'/'+f['name'], f['sha256'], a.dest/'corresponding-source'/pkg['package']/f['name'])
else:
 for group,packages in lock['packages'].items():
  for pkg in packages:
   add(base+'/'+pkg['Filename'],pkg['SHA256'],a.dest/group/pathlib.PurePosixPath(pkg['Filename']).name)
def verify(path,sha):
 if not path.is_file(): return False
 with path.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()==sha
def fetch(job):
 url,sha,dest=job
 dest.parent.mkdir(parents=True,exist_ok=True)
 if not verify(dest,sha):
  tmp=dest.with_suffix(dest.suffix+'.part')
  subprocess.run(['curl','-fL','--retry','2','--max-time','600','-o',str(tmp),url],check=True)
  if not verify(tmp,sha): raise RuntimeError(f'Checksum mismatch: {url}')
  tmp.replace(dest)
 print('Verified:',dest.name,flush=True)
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:list(pool.map(fetch,jobs))
