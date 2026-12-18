#!/usr/bin/env python3
"""Resolve and download a target runtime using isolated, signed Debian APT state."""
import argparse, hashlib, json, os, pathlib, subprocess
p=argparse.ArgumentParser();p.add_argument('arch',choices=['i386','arm64','armhf']);p.add_argument('work',type=pathlib.Path);a=p.parse_args()
work=a.work.resolve()/'apt'
for d in ('lists/partial','archives/partial','etc/empty'): (work/d).mkdir(parents=True,exist_ok=True)
key=pathlib.Path('/usr/share/keyrings/debian-archive-keyring.gpg')
if not key.is_file(): raise SystemExit('Install debian-archive-keyring on the build host')
# Debian 13 has only partial i386 support; bookworm supplies the full userland.
suite='bookworm' if a.arch=='i386' else 'trixie'
(work/'status').write_text('')
(work/'etc/sources.list').write_text(f'deb [arch={a.arch} signed-by={key}] https://deb.debian.org/debian {suite} main\n')
# APT_CONFIG is read before the host's apt.conf and disables host hooks.
config=f'''
Dir::Etc::main "/dev/null";
Dir::Etc::parts "{work}/etc/empty";
Dir::Etc::sourcelist "{work}/etc/sources.list";
Dir::Etc::sourceparts "{work}/etc/empty";
Dir::Etc::preferences "/dev/null";
Dir::Etc::preferencesparts "{work}/etc/empty";
Dir::State::status "{work}/status";
Dir::State::extended_states "{work}/extended_states";
Dir::State::lists "{work}/lists";
Dir::Cache::archives "{work}/archives";
Dir::Cache::pkgcache "";
Dir::Cache::srcpkgcache "";
APT::Architecture "{a.arch}";
#clear APT::Architectures;
APT::Architectures {{ "{a.arch}"; }};
APT::Sandbox::User "{__import__('pwd').getpwuid(os.getuid()).pw_name}";
Acquire::AllowInsecureRepositories "false";
Acquire::AllowDowngradeToInsecureRepositories "false";
APT::Get::AllowUnauthenticated "false";
'''
(work/'apt.conf').write_text(config)
env=os.environ|{'APT_CONFIG':str(work/'apt.conf')}
subprocess.run(['apt-get','update'],env=env,check=True)
subprocess.run(['apt-get','--download-only','--no-install-recommends','-y','install',
                'busybox-static','bash','curl','git','ca-certificates','openssl'],env=env,check=True)
records=[]
for f in sorted((work/'archives').glob('*.deb')):
 fields=subprocess.check_output(['dpkg-deb','-f',str(f),'Package','Version','Architecture'],text=True)
 with f.open('rb') as stream: digest=hashlib.file_digest(stream,'sha256').hexdigest()
 records.append({'file':f.name,'sha256':digest,'metadata':fields.strip()})
if not records: raise SystemExit('No packages downloaded')
metadata={}
for f in sorted((work/'lists').glob('*InRelease')):
 with f.open('rb') as stream: metadata[f.name]=hashlib.file_digest(stream,'sha256').hexdigest()
if not metadata: raise SystemExit('No signed InRelease metadata found')
(work/'runtime-manifest.json').write_text(json.dumps({'architecture':a.arch,'suite':suite,'inrelease_sha256':metadata,'packages':records},indent=2)+'\n')
