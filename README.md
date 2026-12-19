# Linux Core Zero

**Boot straight into Linux. Download only what you need.**

A minimal x86_64 UEFI live bootstrap environment for launching terminal-based tools such as OpenCode, Claude Code and Codex, or building an independent Linux system using the bundled [Linux From AI](https://github.com/deactivated0/linux-from-ai) skill.

[Releases](https://github.com/deactivated0/linux-core-zero/releases) · [Build](#build-from-source) · [Runtime](#what-is-in-the-image) · [Linux From AI](https://github.com/deactivated0/linux-from-ai) · [Source provenance](SOURCES.md)

## Current release

**Published experimental v0.3.0: full 35.97 MiB, netboot 614 KiB.** Source builds include OpenCode file-locking support, a compact launcher and the Fastfetch archive selection fix. The published images do not include this fix. See the [build report](BUILD-REPORT.md) for the measured ISO size, SHA-256, and limitations. The build passed non-booting static checks; physical boot and agent runtime compatibility remain unverified.

## Additional architecture and BIOS targets

Build a legacy BIOS x86_64 or i686 ISO, an ARM64 UEFI ISO, or an ARMv7 U-Boot kernel and device-tree archive using `bash build.sh --target TARGET`. These targets use separate build paths. The original full and netboot releases remain x86_64 UEFI.

See [architecture builds](docs/ARCHITECTURES.md) for commands, prerequisites, hardware constraints and verification status.

## Choose your boot image

| Edition | Use it when |
| :--- | :--- |
| Full ISO (35.97 MiB) | You need the complete RAM-only Linux environment immediately, including selected wired and Wi-Fi adapter support. |
| Netboot ISO (614 KiB) | You want the smallest possible boot medium and have wired DHCP through a UEFI Simple Network Protocol interface. |

The netboot edition is a compact iPXE UEFI loader. It obtains a network address, downloads the exact signed-release EFI-wrapped Linux kernel and embedded rootfs used by the full ISO from the pinned v0.3.0 GitHub release, verifies its CMS signature, then boots it. It intentionally does not download the redundant ISO/FAT container. IPv4 wired firmware networking is required; Wi-Fi works only after the full system has been loaded (if the adapter is supported). See [netboot](docs/NETBOOT.md).

## Design

LCZ is not an installer or a conventional package-managed distribution. It starts a writable RAM-only root filesystem with a Linux kernel, BusyBox init and Bash. It does not mount, partition or write to physical disks automatically. Wired DHCP runs in the background.

~~~text
UEFI firmware
  └── EFI/BOOT/BOOTX64.EFI (Linux EFI stub)
        └── embedded XZ-compressed initramfs
              └── BusyBox init → Bash TTY
~~~

No GRUB, Limine, systemd init, desktop, standalone package manager or package database, AI agent, compiler, Node.js, or Python is bundled. A shared library from systemd is present only because the Debian Wi-Fi supplicant links it; it is not an init system or service. The verified BusyBox binary retains its upstream multicall applets, but package-management and unnecessary server applet links are omitted. The ISO contains one EFI image shared by UEFI El Torito and the appended GPT EFI partition for USB boot, avoiding a duplicate kernel copy.

## What is in the image?

| Component | Purpose |
| :--- | :--- |
| Linux 7.3.9 | Custom upstream stable kernel, tinyconfig baseline with explicit boot/runtime support |
| BusyBox static + init | PID 1, core shell utilities, DHCP and archive helpers |
| Bash, glibc, GCC runtime, ncurses | Shell and broad native executable/terminal compatibility |
| curl, OpenSSL, CA roots | Secure downloads, certificate validation |
| Git and HTTPS transport | Clone repositories and AI skills |
| Linux From AI | Complete text skill, modules, profiles and schemas at /linux-from-ai |
| AI Menu | Adapted from [ai-menu](https://github.com/deactivated0/ai-menu), eleven on-demand installer/launcher choices, no bundled agent |
| Selected kernel drivers | EFI framebuffer, keyboard/USB, common wired Intel/Realtek NICs, NVMe/AHCI, USB storage, ext4/Btrfs/VFAT |
| Wi-Fi | cfg80211/mac80211, WPA2-Personal helper, selected Intel, Realtek, MediaTek and Atheros drivers and firmware |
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

DHCP works on supported wired interfaces if the driver initializes successfully and a DHCP server is available. Use `wifi` on TTY1 for supported WPA2-Personal adapters. The helper scans networks, asks for the actual regulatory country and accepts a hidden passphrase. Wi-Fi 7 Intel and unsupported firmware-dependent devices are not guaranteed. If TLS fails, check the clock and CA certificates rather than disabling verification; consult your network settings.

### Choose your AI terminal

Run `ai` in either TTY to open the numbered menu. The LCZ adaptation keeps permission/sandbox defaults and does not auto-install every agent:

| # | Agent | Install command | Launch |
| :--- | :--- | :--- | :--- |
| 1 | Antigravity | `install-antigravity` | `agy` |
| 2 | OpenCode | `install-opencode` | `opencode` |
| 3 | Kiro | `install-kiro` | `kiro-cli` |
| 4 | Copilot | `install-copilot` | `copilot` |
| 5 | Freebuff | `install-freebuff` | `freebuff` |
| 6 | Cline | `install-cline` | `cline` |
| 7 | Kilo | `install-kilo` | `kilo` |
| 8 | Codex | `install-codex` | `codex` |
| 9 | Claude Code | `install-claude-code` | `claude` |
| 10 | Qoder | `install-qoder` | `qoder` |
| 11 | Letta | `install-letta` | `letta` |

The menu and aliases automatically switch to the unprivileged seed account when invoked from root. They download only the selected tool. Freebuff, Cline and Letta share a pinned Node.js runtime downloaded on first use. Native installers are downloaded over HTTPS and can be reviewed before execution. Agent dependencies and official install scripts may change, and successful execution on LCZ has not yet been verified.

The `ai` menu uses a compact layout on wider consoles. Kernel messages remain in `dmesg` without interrupting the menu. OpenCode launches as the seed user even when invoked from the root login shell. If startup fails, run `opencode --lcz-diagnose` for checks or `opencode --lcz-log` to inspect the private launch log. Review logs for secrets before sharing. Use `opencode --lcz-raw` to preserve all terminal streams if the interface needs them. The kernel enables POSIX file locking for SQLite.

For example:

~~~sh
lcz-install --dry-run codex
install-codex
codex login --device-auth
codex
~~~

The agent may require a separate browser or API key. LCZ does not include a browser, and not every vendor supports phone-based sign-in. See [CLI agents](docs/CLI-AGENTS.md) for sources and compatibility limits.

### Linux From AI included

[**Linux From AI (LFA)**](https://github.com/deactivated0/linux-from-ai) is the companion project. LCZ supplies the minimal boot environment and AI terminal; LFA guides the agent through hardware-specific kernel and driver selection, optional performance tuning, userspace and init choices, reproducible builds and explicitly approved installation. The skill can also be used without LCZ.

[Explore the LFA project](https://github.com/deactivated0/linux-from-ai) · [Read the latest skill](https://github.com/deactivated0/linux-from-ai/blob/main/SKILL.md)

The entire text skill is available at `/linux-from-ai/SKILL.md` (also `/lfa/SKILL.md`), with all thirteen modules, schemas, profiles and supporting documents. No cloning is required. It is also linked into the seed user's Codex, Claude Code and OpenCode skill directories; agents that do not discover it can read the absolute path explicitly.

~~~sh
lfa
lfa --path
lfa --show
~~~

Agent instruction files tell supported coding agents to recognize natural requests such as **Execute LFA** or **Install LFA**. They should call `lfa --resolve`, which obtains the latest official repository snapshot using Git, returns its absolute SKILL.md path and falls back to the bundled snapshot if offline. Launch from the seed home for project instruction discovery. This is also available manually with `lfa` and `lfa --path`. LFA is guidance, not an automatic root installer; individual agent discovery behavior remains untested.

Leave RAM for unpacked agents and toolchains. System builds require an appropriate, explicitly approved build workspace and storage. All changes inside LCZ disappear when it powers off unless you explicitly save a session using `persist`.

## Built-in commands

| Command | Purpose |
| :--- | :--- |
| `ai` | Open AI Menu; download only the chosen agent |
| `lfa` | Start using Linux From AI; `lfa --resolve` refreshes the skill |
| `wifi` | Connect to WPA2-Personal Wi-Fi, from root TTY1 |
| `doctor` | Inspect network, clock, TLS and dependencies |
| `hw` | Inspect CPU, RAM, PCI, USB, storage, NICs via kernel interfaces |
| `persist` | Explicitly mount existing storage and save/restore selected seed-home snapshots |
| `tools` | Download hash-pinned Fastfetch, jq, ripgrep or fzf on demand |
| `bench` | Observe uptime, memory and CPU usage (not firmware-to-TTY benchmarks) |
| `clean` | Confirm before deleting selected download caches |
| `fetch` | Built-in tiny system summary |
| `fastfetch` | Download and launch official Fastfetch on demand |

See [usage and support](docs/COMMANDS.md). No GUI, automatic disk mounting, bundled package manager or unattended root agent.

## Build from source

On a clean Debian 13 x86_64 build host, provide GCC/G++, make, binutils, pkg-config, libssl-dev, zlib1g-dev, libzstd-dev, Python 3, curl, dpkg-deb, dpkg-source, OpenSSL, xz, tar, cpio and GnuPG. The build is rootless; host-only tools are extracted from pinned Debian packages. No compiler or package manager is copied into the final ISO.

~~~sh
git clone https://github.com/deactivated0/linux-core-zero.git
cd linux-core-zero
LCZ_FULL_ONLY=1 bash build.sh
~~~

The full ISO is placed in rebuild/dist/. Set LCZ_FULL_ONLY=1 to skip building the netboot launcher. Without it, the netboot launcher still points to the signed v0.3.0 payload, which does not include the new fixes. A new netboot payload requires release signing. The network launcher is pinned to the published v0.3.0 signed payload; rebuilding it does not sign a new payload or change the download URL. The build uses SHA-256-pinned Debian package artifacts and validates the kernel signature against the pinned release-key fingerprint. If a pinned package is retired from the live Debian pool, retrieve that same filename and hash from the Debian snapshot archive, rather than silently using a newer binary. See [SOURCES.md](SOURCES.md).

The kernel fragment is [config/kernel.fragment](config/kernel.fragment). It starts from tinyconfig, rather than defconfig, and retains functionality needed for real applications. The image generator statically verifies ISO9660, GPT, UEFI El Torito, the EFI partition, and the x86-64 PE-wrapped kernel. Toolchain differences and packaging timestamps may prevent byte-identical rebuilds; exact input pinning does not by itself prove identical output.

## Scope and limitations

- The published v0.3.0 images are x86_64 UEFI only. Additional source build targets for BIOS, i686 and ARM are documented in [architecture builds](docs/ARCHITECTURES.md). Their hardware and runtime support differs by target.
- Netboot requires wired IPv4 UEFI networking. The full ISO supports selected wired and Wi-Fi hardware; no universal firmware coverage. Wi-Fi helper supports WPA2-Personal, not every enterprise/captive portal/WPA3-only network.
- No claim of universal physical compatibility or guaranteed AI-agent support. The ISO is a bootstrap candidate, not a complete distribution.
- Direct disk installation of another OS is a separate, user-approved action; this project does not perform it.
- The build does not create a test OS or mount user disks.

## License

Project-authored build scripts and documentation: MIT. Linux, BusyBox, Bash, Git, libraries, CA roots and firmware remain subject to their original licenses. The image includes applicable Debian package copyright notices. See [source provenance and reconstruction](SOURCES.md).
