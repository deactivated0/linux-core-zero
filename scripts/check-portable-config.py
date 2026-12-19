#!/usr/bin/env python3
import pathlib,sys
profile=sys.argv[1]; lines=set(pathlib.Path(sys.argv[2]).read_text().splitlines())
required='BINFMT_ELF BINFMT_SCRIPT MULTIUSER FILE_LOCKING FUTEX EPOLL PROC_FS SYSFS DEVTMPFS BLK_DEV_INITRD TTY UNIX98_PTYS NET UNIX INET PACKET SMP'.split()
required+= {'i686':['X86_32','VGA_CONSOLE'], 'arm64':['ARM64','EFI','EFI_STUB','SERIAL_AMBA_PL011_CONSOLE'],
            'armhf':['ARCH_VIRT','ARCH_BCM2835','AEABI','VFP','SERIAL_AMBA_PL011_CONSOLE']}[profile]
missing=[s for s in required if 'CONFIG_'+s+'=y' not in lines]
if missing: raise SystemExit('Required features dropped by Kconfig: '+', '.join(missing))
print('Required portable kernel features verified:',len(required))
