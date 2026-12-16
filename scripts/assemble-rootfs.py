#!/usr/bin/env python3
"""Assemble a curated usr-merged runtime and rootless deterministic newc archive."""
import argparse, os, pathlib, re, shutil, stat, subprocess
p=argparse.ArgumentParser(); p.add_argument('extracted',type=pathlib.Path); p.add_argument('overlay',type=pathlib.Path); p.add_argument('root',type=pathlib.Path); p.add_argument('cpio',type=pathlib.Path); a=p.parse_args()
src=a.extracted.resolve(); root=a.root.resolve()
if root.exists(): raise SystemExit(f'Refusing to overwrite {root}')
root.mkdir(parents=True)
for d in ('usr/bin','usr/sbin','usr/lib/x86_64-linux-gnu','usr/lib64','usr/local/bin','usr/lib/git-core','usr/share','etc/ssl/certs','dev','proc','sys','run','tmp','root','home/seed','mnt','var/log','libexec'):
 (root/d).mkdir(parents=True,exist_ok=True)
for n,target in [('bin','usr/bin'),('sbin','usr/sbin'),('lib','usr/lib'),('lib64','usr/lib64')]: (root/n).symlink_to(target)
def copy(rel):
 f=src/rel; out=root/rel
 if out.exists() or out.is_symlink(): return
 out.parent.mkdir(parents=True,exist_ok=True)
 if f.is_symlink():
  out.symlink_to(os.readlink(f))
  target=f.resolve()
  if not target.is_relative_to(src): raise RuntimeError(f'External symlink: {f}')
  copy(target.relative_to(src))
 elif f.is_dir(): shutil.copytree(f,out,symlinks=True)
 else: shutil.copy2(f,out)
for n in ('busybox','bash','curl','git','openssl','wpa_passphrase'):
 copy(pathlib.Path('usr/bin')/n)
for n in ('wpa_supplicant','wpa_cli'): copy(pathlib.Path('usr/sbin')/n)
copy(pathlib.Path('usr/lib64/ld-linux-x86-64.so.2'))
for n in ('git-remote-http','git-remote-https'):
 copy(pathlib.Path('usr/lib/git-core')/n)
(root/'usr/lib/git-core/git').symlink_to('../../bin/git')
for path in ('usr/share/terminfo','usr/share/git-core/templates','usr/lib/x86_64-linux-gnu/ossl-modules','usr/lib/firmware'):
 if (src/path).exists():copy(pathlib.Path(path))
# Carry the normal glibc runtime and libstdc++ even if no bundled executable needs them yet.
libs=src/'usr/lib/x86_64-linux-gnu'
for pat in ('libc.so.6','libm.so.6','libmvec.so.1','libpthread.so.0','libdl.so.2','librt.so.1','libresolv.so.2','libnss_files.so.2','libnss_dns.so.2','libutil.so.1','libgcc_s.so.1','libstdc++.so.6','libtinfo.so.6','libncursesw.so.6'):
 for q in libs.glob(pat): copy(q.relative_to(src))
# Recursively follow ELF DT_NEEDED entries without executing staged binaries.
seen=set()
while True:
 files=[q for q in root.rglob('*') if q.is_file() and not q.is_symlink() and q not in seen]
 if not files:break
 for q in files:
  seen.add(q)
  with q.open('rb') as f:
   if f.read(4)!=b'\x7fELF': continue
  output=subprocess.run(['readelf','-d',str(q)],capture_output=True,text=True,check=True).stdout
  for lib in re.findall(r'\(NEEDED\).*?\[(.*?)\]',output):
   if not (libs/lib).exists(): raise RuntimeError(f'Missing library {lib} required by {q}')
   copy((libs/lib).relative_to(src))
# BusyBox's --list-full is a host-side query of the verified static upstream binary,
# not an assembled OS execution or test.
apps=subprocess.check_output([str(src/'usr/bin/busybox'),'--list-full'],text=True).splitlines()
for app in apps:
 if pathlib.PurePosixPath(app).name in {'dpkg','dpkg-deb','rpm','rpm2cpio','telnetd','ftpd','httpd'}: continue
 if app.startswith(('bin/','sbin/')): app='usr/'+app
 if not app.startswith(('usr/bin/','usr/sbin/')):continue
 q=root/app
 if not q.exists() and not q.is_symlink():
  q.symlink_to('/usr/bin/busybox')
(root/'init').symlink_to('/usr/bin/busybox')
# The kernel executes /init under argv[0] init.
shutil.copytree(a.overlay,root,dirs_exist_ok=True,symlinks=True)
(root/'tmp').chmod(0o1777); (root/'root').chmod(0o700); (root/'home/seed').chmod(0o700)
ca_dir=src/'usr/share/ca-certificates'
with (root/'etc/ssl/certs/ca-certificates.crt').open('wb') as f:
 for q in sorted(ca_dir.rglob('*.crt')): f.write(q.read_bytes().rstrip()+b'\n')
# Include Debian copyright notices for the selected packages.
for q in sorted((src/'usr/share/doc').glob('*/copyright')):
 dest=root/'usr/share/doc'/q.parent.name/'copyright'; dest.parent.mkdir(parents=True,exist_ok=True)
 shutil.copyfile(q,dest)
# UTF-8 locale from matching distro package, if present.
for path in ('usr/lib/locale/C.utf8','usr/lib/locale/C.UTF-8'):
 if (src/path).exists():copy(pathlib.Path(path))
# newc archive, stable ordering/timestamps, with device nodes without host mknod.
archive=a.cpio; archive.parent.mkdir(parents=True,exist_ok=True); ino=0
with archive.open('wb') as f:
 def pad(n): f.write(b'\0'*((-n)%4))
 def add(name,mode,data=b'',uid=0,gid=0,rmajor=0,rminor=0):
  global ino
  ino+=1; n=name.encode()+b'\0'
  fields=[ino,mode,uid,gid,2 if stat.S_ISDIR(mode) else 1,0,len(data),0,0,rmajor,rminor,len(n),0]
  header=b'070701'+b''.join(f'{x:08x}'.encode() for x in fields)+n
  f.write(header);pad(len(header));f.write(data);pad(len(data))
 for q in sorted(root.rglob('*'),key=lambda q:str(q.relative_to(root))):
  rel=str(q.relative_to(root)); st=q.lstat(); uid=gid=1000 if rel=='home/seed' or rel.startswith('home/seed/') else 0
  data=os.readlink(q).encode() if q.is_symlink() else q.read_bytes() if q.is_file() else b''
  add(rel,st.st_mode,data,uid,gid)
 add('dev/console',stat.S_IFCHR|0o600,rmajor=5,rminor=1)
 add('dev/null',stat.S_IFCHR|0o666,rmajor=1,rminor=3)
 add('TRAILER!!!',0)
print(f'{archive}: {archive.stat().st_size:,} bytes')
