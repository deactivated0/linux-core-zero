# Built-in commands

The full and netboot images boot to the same Linux Core Zero live system (netboot first downloads its signed EFI payload). TTY1 is local root recovery. TTY2 (Ctrl+Alt+F2) is the seed account. Launchers run as the current user. Codex launches with full access and Claude Code with Bash sandboxing disabled. Vendor approval modes still apply.

## Wireless

From TTY1 run wifi. Choose a discovered interface, provide your actual regulatory country code (or leave the kernel default), and enter the WPA2-Personal SSID and passphrase. The passphrase is read silently and only the derived PSK is saved under /run. The helper uses wpa_supplicant, wpa_cli and DHCP; this does not cover WPA3-only, enterprise, open/captive-portal or all unusual SSIDs. No physical adapter test was run.

Firmware coverage is selected rather than universal: common Intel legacy/AC/AX200/AX210 families, Realtek RTL8xxxU and RTW88 PCI/USB devices, MediaTek MT76x0/x2 and MT7920/21/22/25 series, and firmware-free PCI Atheros ATH9K. A driver may recognize a device whose required firmware is not available in the pinned Debian package. Wi-Fi 7 Intel API 100 and newer firmware, Realtek RTW89, Qualcomm ath10k/ath11k/ath12k, and Broadcom are intentionally not bundled.

## LFA

Run lfa for a starter prompt or lfa --resolve to fetch the current upstream text skill. A timeout and offline fallback avoid requiring a clone on every boot when no network is available. Project/user instruction files expose this convention to OpenCode, Codex and Claude Code. Other agents may need to be told the path explicitly, and not all auto-discovery mechanisms are guaranteed.

## Persistence

No disks are automatically mounted. From TTY1, use persist mount /dev/PARTITION only after checking hw and identifying an existing Linux filesystem. This mounts it read-write and creates a private linux-core-zero directory if needed; it does not format anything. Inspect the exact device before typing it as confirmation. From TTY2 run persist save. It explicitly includes the seed home (credentials, files, binaries and configuration), so use a trusted encrypted filesystem. The helper does not encrypt or manage storage itself. Restore with persist restore session-YYYYMMDDTHHMMSSZ, using only a trusted snapshot; existing files are not overwritten. Unmount from the root console when finished, with no running save process.

## Optional tools and diagnostics

tools prompts before downloading a selected, hash-pinned native binary. Fastfetch is an on-demand wrapper; fetch is always built in. doctor reports current network and tries an HTTPS request to GitHub. hw prints numeric hardware IDs and drivers from sysfs without a heavyweight device database. bench displays elapsed kernel uptime and a short CPU sample, not a boot-time or performance guarantee. clean only clears known seed download cache paths after confirmation.

All functionality has static verification only; no live agent runtime, Wi-Fi connection, physical disk mount, benchmark, or hardware boot was performed.

Fastfetch's archive also contains a shell completion named `fastfetch`. The installer selects only `usr/bin/fastfetch`, verifies the pinned checksum and checks that the binary runs before installation. If it fails, the command reports the reason. Run `fastfetch` to download and launch it, or `fetch` for the built-in summary without downloading.
