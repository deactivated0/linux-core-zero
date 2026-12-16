#!/usr/bin/env python3
"""Curate offline Wi-Fi firmware; avoid redundant API versions and unrelated blobs."""
import pathlib,shutil,sys,re
x,r,w=map(pathlib.Path,sys.argv[1:])
f=x/'usr/lib/firmware'; r=r/'usr/lib/firmware'; w=w/'usr/lib/firmware'
def copy(src,rel):
 dst=f/rel
 dst.parent.mkdir(parents=True,exist_ok=True)
 shutil.copyfile(src,dst)
# Keep common Realtek 802.11n/ac USB and PCI firmware, not Wi-Fi 6 rtw89 or Bluetooth.
for family in ('rtl_nic','rtlwifi','rtw88'):
 for p in (r/family).iterdir():
  if p.is_file():copy(p, f'{family}/{p.name}')
# Intel: one highest API per supported existing 11n/ac/AX200/AX210 family.
# Wi-Fi 7 firmware is excluded: this dated Debian package lacks newer kernel API 100.
chosen={}
for p in w.glob('iwlwifi-*.ucode'):
 m=re.fullmatch(r'(iwlwifi-.*)-(\d+)\.ucode',p.name)
 if not m:continue
 family,api=m.group(1),int(m.group(2))
 if family.startswith(('iwlwifi-bz','iwlwifi-gl','iwlwifi-sc','iwlwifi-dr')) or family in ('iwlwifi-3945','iwlwifi-4965'):continue
 if family not in chosen or api>chosen[family][0]:chosen[family]=(api,p)
for family,(api,p) in sorted(chosen.items()):
 copy(p,p.name)
 pnvm=w/(family+'.pnvm')
 if pnvm.is_file():copy(pnvm,pnvm.name)
# MediaTek Wi-Fi 5/6/6E/7 (MT76x0/x2, MT7920/21/22/25). Omit Bluetooth and AP/SoC blobs.
for pattern in ('mt7610*.bin','mt7650*.bin','mt7662*.bin','WIFI*MT7961*.bin','WIFI*MT7922*.bin','mt7925/WIFI*.bin'):
 for p in (w/'mediatek').glob(pattern):
  if p.is_file():copy(p,p.relative_to(w))
for name in ('mt7662.bin','mt7662_rom_patch.bin'):
 if (w/name).is_file():copy(w/name,name)
# Use the upstream signed regulatory database; preserve both signature and database.
for name in ('regulatory.db','regulatory.db.p7s'):
 upstream=f/(name+'-upstream')
 if upstream.is_file():copy(upstream,name)
print('Curated firmware:',sum(p.stat().st_size for p in f.rglob('*') if p.is_file()),'bytes')
