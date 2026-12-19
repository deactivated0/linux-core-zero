#!/usr/bin/env python3
"""Static newc archive and runtime file checks. Does not boot or run the root."""
import pathlib,stat,sys
data=pathlib.Path(sys.argv[1]).read_bytes(); n=0; entries={}
while n<len(data):
 assert data[n:n+6]==b'070701',f'Bad newc header at {n}'
 fields=[int(data[n+6+i*8:n+14+i*8],16) for i in range(13)]
 mode,uid,gid=fields[1:4]; filesize,namesize=fields[6],fields[11]
 n+=110
 name=data[n:n+namesize-1].decode()
 assert data[n+namesize-1]==0
 n=(n+namesize+3)&~3
 payload=data[n:n+filesize];n=(n+filesize+3)&~3
 if name=='TRAILER!!!':break
 assert name not in entries and not name.startswith('/') and '..' not in pathlib.PurePosixPath(name).parts
 entries[name]=(mode,uid,gid,payload)
else:raise AssertionError('No newc trailer')
def resolve(name,depth=0):
 if depth>16:raise AssertionError('Too many symlinks')
 parts=pathlib.PurePosixPath(name).parts
 for i in range(len(parts)):
  parent='/'.join(parts[:i+1])
  if parent in entries and stat.S_ISLNK(entries[parent][0]):
   import posixpath
   target=entries[parent][3].decode()
   prefix=target.lstrip('/') if target.startswith('/') else posixpath.normpath(posixpath.join(posixpath.dirname(parent),target))
   return resolve(posixpath.normpath(posixpath.join(prefix,*parts[i+1:])),depth+1)
 return name
for name in ('init','usr/bin/bash','usr/bin/curl','usr/bin/git','usr/bin/busybox','usr/bin/tar','usr/bin/unzip','usr/sbin/udhcpc','usr/sbin/ip','usr/bin/sha256sum','usr/bin/su','etc/rcS','usr/sbin/lcz-dhcp','lib64/ld-linux-x86-64.so.2'):
 final=resolve(name)
 assert final in entries and stat.S_ISREG(entries[final][0]) and entries[final][0]&0o111, f'Missing executable: {name} -> {final}'
assert stat.S_ISCHR(entries['dev/console'][0])
assert entries['home/seed'][1:3]==(1000,1000)
assert len(entries['etc/ssl/certs/ca-certificates.crt'][3])>100000
assert any(x.startswith('usr/lib/firmware/rtl_nic/') for x in entries)
assert 'usr/lib/locale/C.utf8/LC_CTYPE' in entries
for prog in ('apt','apk','pacman','dpkg','dpkg-deb','node','npm','opencode','claude','codex','freebuff','gcc','python','python3'):
 assert f'usr/bin/{prog}' not in entries,f'Unexpected bundled program: {prog}'
print(f'Initramfs verified: {len(entries)} entries, {len(data):,} bytes; mandatory executables and runtime assets present.')
for alias in ('install-antigravity','install-opencode','install-kiro','install-copilot','install-freebuff','install-cline','install-kilo','install-codex','install-claude-code','install-claude','install-qoder','install-letta'):
 assert resolve('usr/bin/'+alias)=='usr/bin/lcz-install', f'Missing installer alias: {alias}'
assert resolve('usr/bin/ai')==resolve('usr/bin/agents')=='usr/bin/ai-menu'
for name in ('usr/bin/lcz-install','usr/bin/lcz-opencode','usr/bin/ai-menu','usr/bin/lfa','usr/bin/wifi','usr/bin/hw','usr/bin/doctor','usr/bin/persist','usr/bin/tools','usr/bin/bench','usr/bin/clean','usr/bin/fetch','usr/bin/fastfetch','usr/bin/wpa_passphrase','usr/sbin/wpa_supplicant','usr/sbin/wpa_cli'):
 assert stat.S_ISREG(entries[name][0]) and entries[name][0]&0o111
for name in ('linux-from-ai/SKILL.md','lfa/SKILL.md','home/seed/.agents/skills/linux-from-ai/SKILL.md','home/seed/.claude/skills/linux-from-ai/SKILL.md','home/seed/.config/opencode/skills/linux-from-ai/SKILL.md'):
 assert resolve(name)=='linux-from-ai/SKILL.md' and len(entries[resolve(name)][3])>0
assert len([name for name in entries if name.startswith('linux-from-ai/skills/') and name.endswith('.md')])==13
assert entries['linux-from-ai/SKILL.md'][1:3]==(0,0)
assert not any(name.startswith('home/seed/.local/share/lcz/node/') for name in entries)
assert 'usr/lib/firmware/regulatory.db' in entries
assert any(name.startswith('usr/lib/firmware/iwlwifi-') for name in entries)
assert any(name.startswith('usr/lib/firmware/rtw88/') for name in entries)
assert any(name.startswith('usr/lib/firmware/mediatek/') for name in entries)
assert 'home/seed/AGENTS.md' in entries
print('LFA, AI Menu, requested helper commands, Wi-Fi userspace and curated firmware verified; agents and Node.js not bundled.')
