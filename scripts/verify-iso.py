#!/usr/bin/env python3
"""Static verification of ISO9660, UEFI El Torito and GPT EFI boot image."""
import hashlib,pathlib,struct,subprocess,sys,tempfile,uuid
iso=pathlib.Path(sys.argv[1]); kernel=pathlib.Path(sys.argv[2])
with iso.open('rb') as f:
 f.seek(16*2048+1); assert f.read(5)==b'CD001','Not ISO9660'
 f.seek(512); gpt=f.read(512);assert gpt[:8]==b'EFI PART','No GPT'
 start,count,size=struct.unpack_from('<QII',gpt,72)
 esp=None
 f.seek(start*512)
 for _ in range(count):
  e=f.read(size)
  if e[:16]==uuid.UUID('c12a7328-f81f-11d2-ba4b-00a0c93ec93b').bytes_le:
   esp=struct.unpack_from('<QQ',e,32);break
 assert esp,'No EFI System Partition'
with tempfile.TemporaryDirectory() as td:
 p=pathlib.Path(td)/'BOOTX64.EFI'
 subprocess.run(['mcopy','-i',str(iso)+'@@'+str(esp[0]*512),'::/EFI/BOOT/BOOTX64.EFI',str(p)],check=True)
 assert hashlib.sha256(p.read_bytes()).digest()==hashlib.sha256(kernel.read_bytes()).digest(),'Wrong ESP executable'
 b=p.read_bytes();assert b[:2]==b'MZ','No EFI PE header'
 off=struct.unpack_from('<I',b,60)[0];assert b[off:off+4]==b'PE\0\0','No PE signature'
 assert struct.unpack_from('<H',b,off+4)[0]==0x8664,'Not x86-64 EFI'
report=subprocess.check_output(['xorriso','-indev',str(iso),'-report_el_torito','plain'],stderr=subprocess.STDOUT,text=True)
assert 'UEFI' in report,'No UEFI El Torito boot entry'
print(f'ISO9660, GPT ESP, UEFI El Torito and exact PE x86-64 executable verified: {iso.stat().st_size:,} bytes')
