#!/usr/bin/env python3
"""Resolve the curated runtime's shared-library package set (not a general apt solver)."""
import lzma,re,sys
d={}
for par in lzma.open(sys.argv[1],'rt').read().split('\n\n'):
 v=dict(l.split(': ',1) for l in par.splitlines() if ': ' in l and not l[0].isspace())
 if v.get('Package'): d[v['Package']]=v
names=set()
def visit(n):
 if n in names:return
 if n not in d: raise SystemExit('missing package: '+n)
 names.add(n)
 for dep in d[n].get('Depends','').split(','):
  for option in dep.split('|'):
   m=re.match(r'\s*(lib[a-z0-9+.-]+)',option)
   if m and m.group(1) in d and not m.group(1).endswith('-perl'):
    visit(m.group(1));break
for n in ['busybox-static','bash','curl','git','ca-certificates','libc6','libgcc-s1','libstdc++6','ncurses-base','libtinfo6','libncursesw6','openssl','libexpat1','libpcre2-8-0','zlib1g']:
 visit(n)
print(' '.join(sorted(names)))
