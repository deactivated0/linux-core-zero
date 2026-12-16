# Hardware discovery

Use read-only inspection on the actual target, or ask for a sanitized inventory from it. Record the source of every observation and distinguish observed, inferred and unknown. Never confuse a build host or VM with the requested physical machine.

## Inventory

Collect only relevant commands available on that host:

```sh
uname -m
lscpu
lspci -nnk
lsusb
lsmod
lsblk -o NAME,TYPE,SIZE,FSTYPE,MOUNTPOINTS
findmnt
ip -brief link
```

Inspect the relevant sysfs modaliases and driver bindings, firmware mode (/sys/firmware/efi), kernel config, boot parameters, Secure Boot state and storage layers where supported. Redact secrets, serials, MAC addresses, personal paths and identifying partition IDs before sharing. Keep exact local disk identification private for deployment.

Inventory CPU/vendor/features, platform and chipset, GPU/display, audio, storage/controller, root filesystem and encryption/RAID/LVM layers, wired/wireless network and Bluetooth, USB, HID, thermal/power, TPM and necessary peripherals. Ask about removable devices, fallback console and future upgrades.

## Hardware report

Use [hardware-report schema](../schemas/hardware-report.schema.json). Classify components as required, optional, excluded or unresolved with rationale. Include architecture, boot mode, evidence source and the selected kernel revision once known. Do not equate a presently loaded module with complete future hardware support. When a target cannot be inspected, identify missing evidence and limit work to planning or a clearly portable staged build. Send device IDs, aliases and dependency decisions to [drivers](drivers.md) and [firmware](firmware.md).
