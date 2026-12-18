#!/usr/bin/env python3
"""Assemble a cross-architecture initramfs without executing target programs."""
import argparse, os, pathlib, posixpath, re, shutil, stat, subprocess
p=argparse.ArgumentParser()
p.add_argument('source',type=pathlib.Path); p.add_argument('overlay',type=pathlib.Path)
p.add_argument('root',type=pathlib.Path); p.add_argument('archive',type=pathlib.Path)
p.add_argument('--triplet',required=True); a=p.parse_args()
src=a.source.resolve(); root=a.root.resolve()
if root.exists(): raise SystemExit('Root already exists')
root.mkdir(parents=True)
for d in ('usr/bin','usr/sbin','usr/lib','usr/lib64','usr/local/bin','etc/ssl/certs','dev','proc','sys','run','tmp','root','home/seed','mnt','var/log'):
 (root/d).mkdir(parents=True,exist_ok=True)
for n in ('bin','sbin','lib','lib64'): (root/n).symlink_to('usr/'+n)
def canon(path):
 s=posixpath.normpath('/'+str(path).lstrip('/')).lstrip('/')
 first,_,rest=s.partition('/')
 return 'usr/'+s if first in ('bin','sbin','lib','lib64') else s
def locate(rel):
 rel=canon(rel)
 candidates=[src/rel]
 if rel.startswith(('usr/bin/','usr/sbin/','usr/lib/','usr/lib64/')):
  candidates.append(src/rel[4:])
 for f in candidates:
  if f.is_symlink() or f.exists(): return f
 raise RuntimeError('Missing target file: '+rel)
def copy(rel,chain=()):
 rel=canon(rel)
 if rel in chain: raise RuntimeError('Symlink cycle: '+rel)
 out=root/rel
 if out.is_symlink() or out.exists(): return
 f=locate(rel); out.parent.mkdir(parents=True,exist_ok=True)
 if f.is_symlink():
  target=os.readlink(f)
  dest=target if target.startswith('/') else posixpath.join(posixpath.dirname(rel),target)
  copy(dest,chain+(rel,))
  out.symlink_to(target)
 elif f.is_file(): shutil.copy2(f,out)
 else: raise RuntimeError('Expected file: '+str(f))
for name in ('busybox','bash','curl','git','openssl'):
 copy('usr/bin/'+name)
for name in ('git-remote-http','git-remote-https'):
 copy('usr/lib/git-core/'+name)
(root/'usr/lib/git-core/git').symlink_to('../../bin/git')
# Add only portable BusyBox applets used by the shell and helpers.
applets='[ [[ ash awk base64 basename bash cat chmod chown chroot clear cp cut date dd df dirname dmesg du echo env expr find grep gunzip gzip head hostname id ip kill ln ls mkdir mktemp mount mv ping printf ps pwd readlink reboot rm rmdir route sed sh sha256sum sleep sort stat su sync tail tar tee test timeout touch tr true umount uname uniq unzip uptime wc wget xargs xz zcat'.split()
for name in applets:
 out=root/'usr/bin'/name
 if name not in ('bash','busybox') and not out.exists() and not out.is_symlink():
  out.symlink_to('busybox')
for name in ('init','udhcpc','poweroff','halt'):
 out=root/('init' if name=='init' else 'usr/sbin/'+name)
 if not out.exists() and not out.is_symlink(): out.symlink_to('/usr/bin/busybox')
# Discover the ELF interpreter and all transitive DT_NEEDED libraries statically.
libdirs=['usr/lib/'+a.triplet,'lib/'+a.triplet,'usr/lib','lib','usr/lib64','lib64']
def findlib(name):
 for d in libdirs:
  try: locate(d+'/'+name); return d+'/'+name
  except RuntimeError: pass
 raise RuntimeError('Missing shared library '+name)
seen=set()
while True:
 todo=[q for q in root.rglob('*') if q.is_file() and not q.is_symlink() and q not in seen]
 if not todo: break
 for q in todo:
  seen.add(q)
  with q.open('rb') as f: magic=f.read(4)
  if magic!=b'\x7fELF': continue
  data=subprocess.check_output(['readelf','-l','-d',str(q)],text=True)
  interp=re.search(r'Requesting program interpreter:\s*([^\]]+)',data)
  if interp: copy(interp.group(1))
  for lib in re.findall(r'\(NEEDED\).*?\[(.*?)\]',data): copy(findlib(lib))
# Copy trust roots and license notices from the downloaded packages.
for q in sorted(src.rglob('*.crt')):
 if 'ca-certificates' in str(q) and q.is_file():
  dest=root/'etc/ssl/certs/ca-certificates.crt'
  with dest.open('ab') as f: f.write(q.read_bytes().rstrip()+b'\n')
if not (root/'etc/ssl/certs/ca-certificates.crt').stat().st_size: raise RuntimeError('Empty CA bundle')
for q in src.glob('usr/share/doc/*/copyright'):
 if q.is_file():
  out=root/q.relative_to(src); out.parent.mkdir(parents=True,exist_ok=True); shutil.copyfile(q,out)
# Reuse shell, DHCP, LFA and agent instructions. Disable x86-only downloads on other CPUs.
shutil.copytree(a.overlay,root,dirs_exist_ok=True,symlinks=True)
(root/'tmp').chmod(0o1777); (root/'root').chmod(0o700); (root/'home/seed').chmod(0o700)
for name in ('wifi','fastfetch','tools'):
 f=root/'usr/bin'/name
 if f.exists() or f.is_symlink(): f.unlink()
# The existing installer pins x86_64 runtime downloads. Prevent incompatible execution.
f=root/'usr/bin/lcz-install'
if f.is_file():
 s=f.read_text()
 s=s.replace('set -euo pipefail', 'set -euo pipefail\nif [[ $(uname -m) != x86_64 && $(uname -m) != aarch64 ]]; then echo "Agent installers require x86_64 or a supported ARM64 native release." >&2; exit 1; fi',1)
 s=s.replace('choose "$selection"\n','choose "$selection"\nif [[ $(uname -m) == aarch64 && -n $pkg ]]; then echo "This agent requires the x86_64-pinned Node runtime; select a native ARM64 installer." >&2; exit 1; fi\n',1)
 f.write_text(s)
f=root/'usr/bin/ai-menu'
if f.is_file():
 s=f.read_text().replace('set -u','set -u\nif [[ $(uname -m) != x86_64 && $(uname -m) != aarch64 ]]; then echo "Agent installers require x86_64 or ARM64. Use lfa for the bundled skill."; exit 1; fi',1)
 f.write_text(s)
# The portable builds include wired networking only.
f=root/'etc/rcS'
s=f.read_text().replace('wifi for wireless, ','').replace('wifi for wireless, ','')
f.write_text(s)
# ARM boards often expose a PL011 serial console. Keep tty1 and tty2 as well.
if a.triplet in ('aarch64-linux-gnu','arm-linux-gnueabihf'):
 with (root/'etc/inittab').open('a') as f: f.write('ttyAMA0::respawn:/bin/bash --login\n')
# Encode newc with deterministic ordering and ownership.
a.archive.parent.mkdir(parents=True,exist_ok=True); ino=0
with a.archive.open('wb') as f:
 def pad(n): f.write(b'\0'*((-n)%4))
 def add(name,mode,data=b'',uid=0,gid=0,major=0,minor=0):
  global ino
  ino+=1; n=name.encode()+b'\0'
  fields=[ino,mode,uid,gid,2 if stat.S_ISDIR(mode) else 1,0,len(data),0,0,major,minor,len(n),0]
  h=b'070701'+b''.join(f'{v:08x}'.encode() for v in fields)+n
  f.write(h); pad(len(h)); f.write(data); pad(len(data))
 for q in sorted(root.rglob('*'),key=lambda q:str(q.relative_to(root))):
  rel=str(q.relative_to(root)); st=q.lstat(); uid=1000 if rel=='home/seed' or rel.startswith('home/seed/') else 0
  data=os.readlink(q).encode() if q.is_symlink() else q.read_bytes() if q.is_file() else b''
  add(rel,st.st_mode,data,uid,uid)
 add('dev/console',stat.S_IFCHR|0o600,major=5,minor=1)
 add('dev/null',stat.S_IFCHR|0o666,major=1,minor=3)
 add('TRAILER!!!',0)
print('Created',a.archive)
