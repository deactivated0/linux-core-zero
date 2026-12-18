#!/usr/bin/env python3
"""Verify the ARM64 EFI executable and ISO boot metadata without executing it."""
import hashlib,pathlib,struct,subprocess,sys,tempfile,uuid
iso=pathlib.Path(sys.argv[1]); image=pathlib.Path(sys.argv[2])
with iso.open('rb') as f:
 f.seek(16*2048+1)
 if f.read(5)!=b'CD001': raise SystemExit('Missing ISO9660')
 f.seek(512); h=f.read(512)
 if h[:8]!=b'EFI PART': raise SystemExit('Missing GPT')
 start,count,size=struct.unpack_from('<QII',h,72); f.seek(start*512); esp=None
 for _ in range(count):
  e=f.read(size)
  if e[:16]==uuid.UUID('c12a7328-f81f-11d2-ba4b-00a0c93ec93b').bytes_le:
   esp=struct.unpack_from('<QQ',e,32);break
 if not esp: raise SystemExit('Missing EFI system partition')
with tempfile.TemporaryDirectory() as tmp:
 out=pathlib.Path(tmp)/'BOOTAA64.EFI'
 subprocess.run(['mcopy','-i',str(iso)+'@@'+str(esp[0]*512),'::/EFI/BOOT/BOOTAA64.EFI',str(out)],check=True)
 if hashlib.sha256(out.read_bytes()).digest()!=hashlib.sha256(image.read_bytes()).digest():
  raise SystemExit('EFI payload differs')
 b=out.read_bytes()
 if len(b)<64 or b[:2]!=b'MZ': raise SystemExit('Missing PE header')
 off=struct.unpack_from('<I',b,60)[0]
 if b[off:off+4]!=b'PE\0\0' or struct.unpack_from('<H',b,off+4)[0]!=0xaa64:
  raise SystemExit('Expected ARM64 EFI executable')
report=subprocess.check_output(['xorriso','-indev',str(iso),'-report_el_torito','plain'],stderr=subprocess.STDOUT,text=True)
if 'UEFI' not in report: raise SystemExit('Missing UEFI El Torito entry')
print('ARM64 EFI payload, GPT and UEFI El Torito verified')
