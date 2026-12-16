# v0.2.0 build report

| Property | Observed result |
| :--- | :--- |
| ISO size | 20,334,592 bytes (19.39 MiB) |
| Architecture/boot | x86_64 UEFI, direct Linux EFI stub; hybrid ISO9660/GPT/El Torito |
| Kernel | 7.3.9-lcz, compiled from verified upstream source |
| Initramfs | 43,298,828 uncompressed bytes, 693 entries |
| SHA-256 | fe189d6ec70d4ed5147a806bd9b6364cfbaa50968333ff7561618e0267b1601a |

The updated ISO is byte-for-byte the same length as v0.1.0, because the embedded skill and installer menu fit within the existing FAT image size. Its contents and SHA-256 have changed.

## Completed checks

- Debian signed InRelease and binary/source index SHA-256 verified against the archive keyring.
- Kernel detached source signature verified with Greg Kroah-Hartman's published stable release fingerprint.
- Locked .deb payload hashes and recursive ELF DT_NEEDED dependency copying completed without missing shared libraries.
- Final kernel build completed successfully; 39 required kernel features passed config inspection.
- All eleven installer command selections and aliases passed host-side dry-run checks, without downloading or executing any remote installer.
- Bundled Linux From AI text snapshot, 13 modules, root path and user-skill links verified in the final initramfs.
- Static initramfs archive integrity, mandatory executables, account ownership, CA bundle, UTF-8 locale and Realtek Ethernet firmware verified.
- ISO9660 and GPT EFI System Partition verified. UEFI El Torito boot record present.
- Exact x86-64 PE kernel recovered from the appended FAT EFI partition and matched to the compiled kernel.
- The 117 Debian corresponding-source files and two kernel source/signature files were fetched and hash verified.

## Not verified

No assembled OS boot test, physical hardware or AI terminal execution was performed. The image is an experimental prerelease; the static checks do not establish boot success, active networking, actual boot time, memory usage, sandbox operation or agent compatibility. Kernel image is unsigned for Secure Boot. The ISO is UEFI-only and does not supply legacy BIOS boot or Wi-Fi support. The BusyBox binary retains its upstream applets, but standalone package managers/data and unwanted applet links are omitted. The FAT EFI image is shared with the GPT partition rather than duplicated inside the ISO9660 file tree; use raw image-writing tools, not tools that merely extract ISO files to USB.
