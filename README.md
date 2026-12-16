# Linux Core Zero

**Boot straight into Linux. Download only what you need.**

A minimal x86_64 UEFI live bootstrap environment for launching terminal-based tools such as OpenCode, Claude Code and Codex, or building an independent Linux system using [Linux From AI](https://github.com/deactivated0/linux-from-ai).

[Releases](https://github.com/deactivated0/linux-core-zero/releases) · [Build](#build-from-source) · [Runtime](#what-is-in-the-image) · [Source provenance](SOURCES.md)

## First build

**19.39 MiB** (20,334,592 bytes) for the initial x86_64 ISO. See the [v0.1.0 build report](BUILD-REPORT.md) for the observed artifact size, SHA-256, and limitations. The build passed non-booting static checks; physical boot and agent runtime compatibility remain unverified.

## Design

LCZ is not an installer or a conventional package-managed distribution. It starts a writable RAM-only root filesystem with a Linux kernel, BusyBox init and Bash. It does not mount, partition or write to physical disks automatically. Wired DHCP runs in the background.

~~~text
UEFI firmware
  └── EFI/BOOT/BOOTX64.EFI (Linux EFI stub)
        └── embedded XZ-compressed initramfs
              └── BusyBox init → Bash TTY
~~~

No GRUB, Limine, systemd, desktop, standalone package manager or package database, AI agent, compiler, Node.js, or Python is bundled. The verified BusyBox binary retains its upstream multicall applets, but package-management and unnecessary server applet links are omitted. The ISO contains one EFI image shared by UEFI El Torito and the appended GPT EFI partition for USB boot, avoiding a duplicate kernel copy.

## What is in the image?

| Component | Purpose |
| :--- | :--- |
| Linux 7.3.9 | Custom upstream stable kernel, tinyconfig baseline with explicit boot/runtime support |
| BusyBox static + init | PID 1, core shell utilities, DHCP and archive helpers |
| Bash, glibc, GCC runtime, ncurses | Shell and broad native executable/terminal compatibility |
| curl, OpenSSL, CA roots | Secure downloads, certificate validation |
| Git and HTTPS transport | Clone repositories and AI skills |
| Selected kernel drivers | EFI framebuffer, keyboard/USB, common wired Intel/Realtek NICs, NVMe/AHCI, USB storage, ext4/Btrfs/VFAT |
| Realtek rtl_nic firmware | Selected wired Ethernet firmware, excluding Wi-Fi blobs |
| User namespaces, seccomp, Landlock, PTYs, inotify | Native CLI and sandbox-related prerequisites |

Application compatibility is a design target, not a guarantee. Agent releases and requirements can change. The Linux console has fewer terminal capabilities than a graphical terminal emulator.

## Start from the live image

The ISO is intended for modern x86_64 UEFI machines, not legacy BIOS. An unsigned custom kernel requires an appropriate trust path when Secure Boot is enabled. Do not disable security merely to boot LCZ; sign with a key already trusted by the intended firmware where appropriate. The project does not ship private signing keys.

Use the release checksum to verify the ISO, then write it to a dedicated USB with an image-writing tool you trust. Writing an ISO overwrites the selected USB: identify it and back up needed data first. The entire live system lives in RAM, and changes are lost on shutdown. Avoid storing credentials on untrusted machines. No disks are mounted or modified automatically.

TTY1 opens an intentionally privileged recovery shell on the local console. Press Ctrl+Alt+F2 for the unprivileged **seed** shell, recommended for downloading or running AI agents. Use the root console only for explicitly authorized disk and system operations. Physical access is trusted in this live-only environment; it is not a multi-user security boundary.

Check the network:

~~~sh
ip addr
ip route
curl -I https://github.com
~~~

DHCP works on supported wired interfaces if the driver initializes successfully and a DHCP server is available. No Wi-Fi supplicant is bundled. If TLS fails, check the clock and CA certificates rather than disabling verification; consult your network settings.

### Bring your own AI terminal

Download only your preferred agent in the unprivileged shell. Verify official sources and release signatures or published digests where provided before running any software. Do not execute a downloaded script as root.

| Agent | Start here |
| :--- | :--- |
| OpenCode | [Official installation guide](https://opencode.ai/docs/) |
| Claude Code | [Official setup guide](https://code.claude.com/docs/en/setup) |
| Codex | [Official prebuilt Linux releases](https://github.com/openai/codex/releases) |
| Freebuff | [Official installation guide](https://docs.freebuff.page/install/) |

Use native Linux x86_64 release archives when available. For software that needs Node.js or an additional library, download a compatible verified runtime on demand. Review scripts before executing, and follow the agent's headless login instructions; no browser is included. Leave sufficient physical RAM for the unpacked root, agent binaries and build workspace. Large Linux builds require separate approved storage.

To use Linux From AI with OpenCode:

~~~sh
mkdir -p ~/lfa/.opencode/skills
cd ~/lfa
git clone https://github.com/deactivated0/linux-from-ai.git .opencode/skills/linux-from-ai
opencode
~~~

Ask the agent to load @linux-from-ai. The skill is not included in the ISO, so the environment stays provider-neutral.

## Build from source

On a clean Debian 13 x86_64 build host, provide GCC/G++, make, binutils, pkg-config, libssl-dev, zlib1g-dev, libzstd-dev, Python 3, curl, dpkg-deb, xz, tar and GnuPG. The build is rootless; host-only tools are extracted from pinned Debian packages. No compiler or package manager is copied into the final ISO.

~~~sh
git clone https://github.com/deactivated0/linux-core-zero.git
cd linux-core-zero
bash build.sh
~~~

Outputs are placed in rebuild/dist/. The build uses SHA-256-pinned Debian package artifacts and validates the kernel signature against the pinned release-key fingerprint. If a pinned package is retired from the live Debian pool, retrieve that same filename and hash from the Debian snapshot archive, rather than silently using a newer binary. See [SOURCES.md](SOURCES.md).

The kernel fragment is [config/kernel.fragment](config/kernel.fragment). It starts from tinyconfig, rather than defconfig, and retains functionality needed for real applications. The image generator statically verifies ISO9660, GPT, UEFI El Torito, the EFI partition, and the x86-64 PE-wrapped kernel. Toolchain differences and packaging timestamps may prevent byte-identical rebuilds; exact input pinning does not by itself prove identical output.

## Scope and limitations

- Minimal x86_64 UEFI only; BIOS, 32-bit, ARM and unsupported NICs are outside this release's scope.
- Wired Ethernet only. Realtek and Intel device support depends on the exact ID and firmware.
- No claim of universal physical compatibility or guaranteed AI-agent support. The ISO is a bootstrap candidate, not a complete distribution.
- Direct disk installation of another OS is a separate, user-approved action; this project does not perform it.
- The build does not create a test OS or mount user disks.

## License

Project-authored build scripts and documentation: MIT. Linux, BusyBox, Bash, Git, libraries, CA roots and firmware remain subject to their original licenses. The image includes applicable Debian package copyright notices. See [source provenance and reconstruction](SOURCES.md).
