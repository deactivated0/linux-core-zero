#!/usr/bin/env python3
"""Generate a source and binary lock from already verified Debian metadata."""
import hashlib,json,lzma,pathlib,re
d=pathlib.Path('build/downloads')
def paragraphs(path):
 for block in lzma.open(path,'rt').read().split('\n\n'):
  v={}; current=None
  for line in block.splitlines():
   if line.startswith((' ','\t')) and current:v[current]+='\n'+line.strip()
   elif ': ' in line: current,val=line.split(': ',1);v[current]=val
   elif line.endswith(':'):current=line[:-1];v[current]=''
  yield v
sources={(p['Package'],p['Version']):p for path in (d/'debian-Sources.xz',d/'debian-firmware-Sources.xz') for p in paragraphs(path) if 'Package' in p and 'Version' in p}
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
groups={name:json.loads((d/name/'packages.json').read_text()) for name in ('runtime','extra-runtime','firmware','tools','extra-tools')}
srcs={}
for name in ('runtime','extra-runtime','firmware'):
 for pkg in groups[name]:
  source=pkg['Source']; m=re.fullmatch(r'([^ ]+)(?: \((.+)\))?',source)
  n=m[1]; v=m[2] or pkg['Version']
  if (n,v) not in sources:
   raise SystemExit(f'Missing source metadata for {n} {v}')
  s=sources[(n,v)]
  srcs[(n,v)]={'package':n,'version':v,'directory':s['Directory'],'files':[{'sha256':line.split()[0],'size':int(line.split()[1]),'name':line.split()[2]} for line in s['Checksums-Sha256'].splitlines() if line.strip()]}
lock={'format':1,'kernel':{'version':'7.3.9','url':'https://cdn.kernel.org/pub/linux/kernel/v7.x/linux-7.3.9.tar.xz','sha256':digest(d/'linux-7.3.9.tar.xz'),'signature_url':'https://cdn.kernel.org/pub/linux/kernel/v7.x/linux-7.3.9.tar.sign','signature_sha256':digest(d/'linux-7.3.9.tar.sign'),'signer_fingerprint':'647F28654894E3BD457199BE38DBBDC86092693E'},'debian':{'suite':'trixie','base_url':'https://deb.debian.org/debian','release_date':'2026-11-21','inrelease_sha256':digest(d/'debian-InRelease'),'package_index_sha256':digest(d/'debian-Packages.xz'),'firmware_index_sha256':digest(d/'debian-firmware-Packages.xz'),'sources_index_sha256':digest(d/'debian-Sources.xz'),'firmware_sources_index_sha256':digest(d/'debian-firmware-Sources.xz')},'packages':groups,'runtime_sources':list(srcs.values())}
pathlib.Path('sources.lock.json').write_text(json.dumps(lock,indent=2)+'\n')
print('Sources:',len(srcs),'Locked binary packages:',sum(map(len,groups.values())))
