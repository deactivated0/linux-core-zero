# Architecture builds

| Target | Boot path | Output |
| --- | --- | --- |
| Full default | x86_64 UEFI | Hybrid ISO |
| `bios-x86_64` | x86 BIOS, 64-bit CPU | Hybrid ISO |
| `bios-i686` | 32-bit x86 BIOS | Hybrid ISO |
| `uefi-arm64` | ARM64 UEFI | Hybrid ISO |
| `uboot-armv7` | Board-specific U-Boot | zImage and DTBs in a tarball |

Release builds cover these targets. The original netboot loader is x86_64 UEFI and still downloads its older signed payload. It is not an updated image for the other architectures.

## Build

Use a Debian x86_64 host with GCC, G++, make, binutils, bc, bison, flex, Python 3.11 or newer, curl, GnuPG, xz, tar, dpkg-dev, apt, debian-archive-keyring, OpenSSL and the OpenSSL and ELF development headers. ISO packaging needs xorriso, mtools, grub-common and grub-pc-bin. ARM builds also need the respective Debian cross compilers and binutils.

~~~sh
LCZ_FULL_ONLY=1 bash build.sh
bash build.sh --target bios-x86_64
bash build.sh --target bios-i686
bash build.sh --target uefi-arm64
bash build.sh --target uboot-armv7
~~~

Portable builds require a fresh build directory. Set `LCZ_PORTABLE_DIR` to override it. Set `JOBS` to limit parallelism. BIOS x86_64 reuses the default x86_64 build in `LCZ_BUILD_DIR`.

Portable builds resolve Debian packages using isolated, signed APT metadata. i686 uses bookworm and ARM targets use trixie. The host package database is untouched. The build records package hashes and signed metadata hashes in `runtime-manifest.json`. Set `LCZ_PORTABLE_SOURCES=1` to download corresponding Debian sources too. Release builds include source archives and kernel configurations.

## Hardware limits

* UEFI images need matching firmware bitness. Secure Boot requires a separately trusted signature.
* ARMv7 needs the matching board DTB, firmware and U-Boot commands. The archive includes selected virtual and Raspberry Pi platform support. Other boards may need additional configuration. Load the zImage and matching DTB at board-appropriate addresses, then use `bootz KERNEL_ADDRESS - DTB_ADDRESS` with the board's console arguments.
* Portable images include selected wired drivers. Wi-Fi support and firmware are in the full x86_64 UEFI and BIOS images.
* Native agent availability depends on the vendor and CPU. The bundled LFA text works on every build target.
* CI builds and statically checks images. Physical hardware, firmware and agent login remain unverified.
