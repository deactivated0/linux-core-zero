# Architecture and boot targets

The default `bash build.sh` continues to produce the original x86_64 UEFI full and netboot images. Additional targets use `bash build.sh --target TARGET`.

| Target | Boot path | Output |
| :--- | :--- | :--- |
| `bios-x86_64` | Legacy x86 BIOS, GRUB i386-pc | Hybrid ISO using the original x86_64 kernel |
| `bios-i686` | Legacy x86 BIOS, GRUB i386-pc | 32-bit x86 hybrid ISO |
| `uefi-arm64` | AArch64 UEFI EFI stub | ARM64 UEFI hybrid ISO |
| `uboot-armv7` | Board U-Boot with matching device tree | ARMv7 zImage and DTB archive |

## Build

Use a Debian x86_64 build host. The original build prerequisites still apply for `bios-x86_64`. For BIOS install `grub-pc-bin` and `xorriso` on the host. For portable targets install `apt`, `debian-archive-keyring`, `dpkg-dev`, `gcc`, `g++`, `make`, `bc`, `bison`, `flex`, `libssl-dev`, `libelf-dev`, `curl`, `gpg`, `xz-utils`, `python3` (3.11+), and binutils. ARM64 also requires `gcc-aarch64-linux-gnu` and `binutils-aarch64-linux-gnu`. ARMv7 requires `gcc-arm-linux-gnueabihf` and `binutils-arm-linux-gnueabihf`. EFI packaging also needs `mtools` and `xorriso`.

~~~sh
bash build.sh --target bios-x86_64
bash build.sh --target bios-i686
bash build.sh --target uefi-arm64
bash build.sh --target uboot-armv7
~~~

Use a fresh build directory for each portable build. Set `LCZ_PORTABLE_DIR` to override its location and `JOBS` to limit parallel compilation. The x86_64 BIOS target reuses the original build under `LCZ_BUILD_DIR` (default `rebuild`), building it if absent. Existing output ISOs are never overwritten by the BIOS packager.

The portable builds download Debian userland packages with an isolated APT state and signed repository metadata. The host package database is untouched. i686 uses Debian 12 bookworm because Debian 13 has no full i386 kernel/installer support. ARM targets use Debian 13 trixie. APT resolves current packages at build time, so portable builds are not byte-reproducible or fully pinned. The resulting `apt/runtime-manifest.json` records package hashes and signed metadata hashes. The upstream kernel source is pinned and signature checked as in the original build. Retain the downloaded packages and metadata for auditing.

## Hardware and limitations

* BIOS ISO uses GRUB for optical and hybrid disk boot. A 64-bit CPU is required for `bios-x86_64`. The i686 build targets 32-bit x86 with the Debian bookworm userland and a compatible CPU.
* ARM64 requires 64-bit UEFI firmware and a compatible EFI stub. The ISO contains `BOOTAA64.EFI`. Secure Boot requires a separately trusted signature.
* ARMv7 requires U-Boot and a board-specific device tree, memory map and supported drivers. The supplied kernel includes ARM virtual-platform and Broadcom BCM2835 family support for Raspberry Pi 2/3/4, with matching built DTBs where available. Other boards may require additional drivers and DTBs. Firmware and U-Boot must support the exact board. Load the zImage and appropriate DTB using the board's documented U-Boot procedure and preserve its console arguments. No universal ARMv7 ISO is produced.
* Portable kernels include selected wired network drivers. Wi-Fi, additional board drivers and firmware require separate integration. The original x86_64 UEFI build retains its existing Wi-Fi support.
* The portable images include the shell, networking, Git, cURL and bundled LFA. ARM64 can try vendor-native installers where available. Node-based agent installers and on-demand tools currently use x86_64 binaries. i686 and ARMv7 can use the LFA skill manually. Vendor support and successful agent execution remain unverified.
* Netboot remains x86_64 UEFI only. Additional BIOS and ARM netboot images would require matching loaders, signed payloads and published release assets.
* Kernel configuration and packaging checks are static. Physical boot, firmware, networking and agent compatibility still require testing on the intended hardware. No disk is mounted automatically.

## Verification

Representative i686, ARM64 and ARMv7 kernels were compiled with their respective Debian userland initramfs. The final i686 configuration also passed Kconfig checks. BIOS x86_64, BIOS i686 and UEFI ARM64 ISO packaging passed static checks. The ARMv7 build produced DTBs for the enabled platforms. These checks do not establish physical boot or AI-agent compatibility.

For a supported U-Boot board, load the matching `zImage` and DTB into board-appropriate addresses, set the board's console arguments, then use `bootz KERNEL_ADDRESS - DTB_ADDRESS`. The initramfs is embedded. Use the board's firmware and DTB fixups where required. Raspberry Pi models also need their normal boot firmware and U-Boot setup.
