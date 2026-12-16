# v0.3.0 build report

| Artifact | Observed size | SHA-256 |
| --- | --- | --- |
| Full ISO | 37,722,112 bytes (35.97 MiB) | `86a98923b9f7cf9fc1545a9619f30478ebd451446a55bb3cd51a72ab83eb5776` |
| Netboot ISO | 628,736 bytes (614 KiB) | `691fc1ccbd85d100ce3b2b7b86b126b799e94fe046cb1f6710b9fb7a19b96556` |
| Shared EFI payload | 37,450,752 bytes (35.72 MiB) | `3a9bde30b8d9e9d2dab0219ec4426672a79dc4b0dafe2d7020c1379c9a157c1f` |

Netboot artifact is 98.33% smaller on disk than the full ISO. It still downloads the full shared EFI payload during boot. The full edition is larger than v0.2.0 primarily because it contains a broader Wi-Fi driver set, selected offline firmware and supplicant libraries.

Architecture: x86_64 UEFI. Kernel: Linux 7.3.9-lcz, built from the existing signature-verified upstream source; 51 required kernel features verified. Initramfs: 100,314,372 uncompressed bytes, 878 entries. Netboot: a pinned Debian-source iPXE SNP EFI loader with IPv4 HTTPS, mandatory image verification, embedded certificate roots and compact single-copy FAT partition.

## Completed checks

- All package and corresponding-source hashes checked against the locked signed Debian metadata. 147 corresponding source inputs, plus the upstream Linux source and signature, verified.
- Two x86-64 EFI-hybrid ISO9660/GPT/El Torito images compiled and packaged. The appended FAT partitions each contain exactly the expected EFI executable, verified by SHA-256.
- Netboot script, fixed versioned payload URL, trust requirement and expected signer embedded in the iPXE binary.
- Detached CMS signature for the same full EFI executable verified using the release CA. Private key material is not part of the repository, source archive or release.
- Final rootfs static archive verified for executable paths, account ownership, full LFA text modules, AI menu and aliases, requested utility commands, CA roots, locale, regulatory database and selected firmware.
- Bash syntax checks and all eleven agent selector dry runs completed without downloading or executing third-party installers. The actual AI agents, Node, and optional Fastfetch and tools are not bundled.
- FAT partition uses a small 64 KiB rounding increment and shared single-copy GPT/El Torito layout, not duplicated kernel images.

## Not verified

No assembled ISO was booted, no physical hardware or virtual machine test was run, and no Wi-Fi association, live iPXE HTTPS handshake, login, persistence operation, or agent execution was tested. Netboot requires working wired UEFI SNP, DHCP, IPv4 DNS/HTTPS and correct time. The full ISO supplies selected Wi-Fi firmware with limited coverage and a WPA2-Personal helper. No guarantee of universal Wi-Fi, USB, display or agent compatibility. Neither EFI executable is UEFI Secure Boot signed; the separate CMS signature for network integrity does not satisfy Secure Boot. Use raw image writing and the actual measured release checksum.

The smallest absolute ISO is not claimed; the measured sizes reflect the chosen compatibility and security constraints.
