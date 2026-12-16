# v0.1.0 build report

| Property | Observed result |
| :--- | :--- |
| ISO size | 20,334,592 bytes (19.39 MiB) |
| Architecture/boot | x86_64 UEFI, direct Linux EFI stub; hybrid ISO9660/GPT/El Torito |
| Kernel | 7.3.9-lcz, compiled from verified upstream source |
| Initramfs | 43,200,412 uncompressed bytes, 625 entries |
| SHA-256 | ca333ffd5277dd34be5fbcc05c61aa64728d7bfb036ab8954ea5245ad0545793 |

## Completed checks

- Debian signed InRelease and binary/source index SHA-256 verified against the archive keyring.
- Kernel detached source signature verified with Greg Kroah-Hartman's published stable release fingerprint.
- Locked .deb payload hashes and recursive ELF DT_NEEDED dependency copying completed without missing shared libraries.
- Final kernel build completed successfully; 39 required kernel features passed config inspection.
- Static initramfs archive integrity, mandatory executables, account ownership, CA bundle, UTF-8 locale and Realtek Ethernet firmware verified.
- ISO9660 and GPT EFI System Partition verified. UEFI El Torito boot record present.
- Exact x86-64 PE kernel recovered from the appended FAT EFI partition and matched to the compiled kernel.
- The 117 Debian corresponding-source files and two kernel source/signature files were fetched and hash verified.

## Not verified

No assembled OS boot test, physical hardware or AI terminal execution was performed. The image is an experimental prerelease; the static checks do not establish boot success, active networking, actual boot time, memory usage, sandbox operation or agent compatibility. Kernel image is unsigned for Secure Boot. The ISO is UEFI-only and does not supply legacy BIOS boot or Wi-Fi support. The BusyBox binary retains its upstream applets, but standalone package managers/data and unwanted applet links are omitted. The FAT EFI image is shared with the GPT partition rather than duplicated inside the ISO9660 file tree; use raw image-writing tools, not tools that merely extract ISO files to USB.
