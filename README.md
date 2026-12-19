# Linux Core Zero

A small, RAM-only Linux console for running AI coding tools and using [Linux From AI](https://github.com/deactivated0/linux-from-ai) to plan and build a Linux system.

[Download releases](https://github.com/deactivated0/linux-core-zero/releases) · [Architecture guide](docs/ARCHITECTURES.md) · [AI tools](docs/CLI-AGENTS.md) · [Display guide](docs/DISPLAY.md)

## Start here

1. Download the image for your CPU and firmware from Releases.
2. Verify its matching SHA-256 checksum and write the ISO to a dedicated USB drive. This erases the selected USB.
3. Boot it and type `ai` to choose an agent, or `lfa` to get the Linux From AI prompt.

The console starts as root on TTY1. Ctrl+Alt+F2 opens the optional unprivileged seed account. Launchers run as the current user. No physical disk is mounted or changed automatically.

## Boot targets

| Target | Image | Requirements |
| --- | --- | --- |
| x86_64 UEFI | Full ISO | 64-bit x86 UEFI |
| x86_64 BIOS | Hybrid ISO | Legacy BIOS and a 64-bit CPU |
| i686 BIOS | Hybrid ISO | 32-bit x86 compatible CPU and BIOS |
| ARM64 UEFI | ISO | 64-bit ARM UEFI |
| ARMv7 U-Boot | Kernel and DTBs in a tarball | Supported board, matching DTB and U-Boot |

The ARMv7 archive is board-specific. Older netboot releases still load their original x86_64 UEFI payload. This release does not update that signed payload.

## Console commands

| Command | What it does |
| --- | --- |
| `ai` | Choose, install and launch an AI terminal |
| `lfa` | Print a starter prompt for Linux From AI |
| `lfa --resolve` | Locate the latest skill, with a bundled fallback |
| `display` | Inspect console and reported display modes |
| `wifi` | Connect supported wireless adapters on the full x86_64 image |
| `hw` | Inspect hardware IDs and drivers |
| `doctor` | Check networking and runtime prerequisites |
| `fetch` | Show a built-in system summary |
| `fastfetch` | Install and run the optional Fastfetch binary on x86_64 |
| `persist` | Explicitly save or restore supported session files |
| `tools` | Download selected optional, checksum-pinned utilities on x86_64 |

## Agent access

LCZ does not isolate agents in a sandbox. The current user determines their access. LCZ launches Codex with full access and Claude Code with Bash sandboxing disabled. Vendor approval prompts and managed policies can still apply.

Root agents can change the real machine and any mounted disks. Review installers before executing them and confirm the target before modifying storage. Some vendors may refuse root execution or require a browser or API key.

## Display

UEFI builds request the largest graphics mode offered by firmware. This often improves console resolution, but the monitor's native mode is only available if firmware exposes it. Run `display` for current information and see the [display guide](docs/DISPLAY.md) for limitations.

## Build from source

Build on Debian x86_64. See [architecture builds](docs/ARCHITECTURES.md) for dependencies and individual targets.

~~~sh
LCZ_FULL_ONLY=1 bash build.sh
bash build.sh --target bios-x86_64
bash build.sh --target bios-i686
bash build.sh --target uefi-arm64
bash build.sh --target uboot-armv7
~~~

The default build also rebuilds the older pinned netboot launcher. Portable builds use a fresh directory per target. Use `JOBS=2` to limit build parallelism. See [source provenance](SOURCES.md) for licensing and verification.

## Project links

[Linux From AI](https://github.com/deactivated0/linux-from-ai) provides the installation skill. [AI Menu](https://github.com/deactivated0/ai-menu) inspired the tool picker. Project-authored code is MIT licensed. Bundled components retain their own licenses.

## Verification limits

CI checks builds, configuration, packaging and offline launcher tests. Physical boot, monitor mode selection, Wi-Fi and third-party agent login require testing on real hardware. Secure Boot requires an independently trusted signature.
