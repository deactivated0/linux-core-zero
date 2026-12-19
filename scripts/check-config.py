#!/usr/bin/env python3
import sys,pathlib
text=pathlib.Path(sys.argv[1]).read_text().splitlines()
required='X86_64 EFI_STUB BLK_DEV_INITRD INITRAMFS_COMPRESSION_XZ TTY VT VT_CONSOLE FB_EFI FRAMEBUFFER_CONSOLE UNIX98_PTYS DEVTMPFS TMPFS PROC_FS SYSFS BINFMT_ELF BINFMT_SCRIPT NET INET UNIX PACKET USB USB_HID R8169 E1000E SCSI BLK_DEV_SD SATA_AHCI BLK_DEV_NVME EXT4_FS VFAT_FS BTRFS_FS FUTEX FILE_LOCKING EPOLL INOTIFY_USER USER_NS PID_NS NET_NS SECCOMP_FILTER SECURITY_LANDLOCK CFG80211 MAC80211 RFKILL IWLWIFI IWLMVM IWLDVM RTW88 RTW88_8822BE RTL8XXXU ATH9K MT7921E MT7925E'.split()
missing=[s for s in required if f'CONFIG_{s}=y' not in text]
if missing:raise SystemExit('Missing mandatory kernel features: '+', '.join(missing))
if 'CONFIG_CMDLINE_BOOL=y' not in text or 'CONFIG_CMDLINE="video=efifb:auto"' not in text or 'CONFIG_FB_VESA=y' not in text:
 raise SystemExit('Missing automatic EFI display mode or BIOS framebuffer support')
print('Required kernel configuration symbols:',len(required))
