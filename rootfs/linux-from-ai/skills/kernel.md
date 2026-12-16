# Kernel selection and configuration

Offer upstream stable, longterm, mainline release candidates, a development branch, user patches, or a verified external/prebuilt kernel such as CachyOS if available for the selected platform. Ask what "latest" means; resolve the exact release at build time from trusted project sources. Explain that an RC or development revision has different stability expectations. Never substitute a different kernel silently.

## Source builds

Pin release/tag/commit and patches, compiler/binutils, architecture and config baseline. Support tinyconfig, defconfig, a supplied .config or pruned configuration. Tinyconfig is a starting point, not a bootable base. Resolve Kconfig dependencies with the pinned tree, including root storage/FS, initramfs if required, ELF execution, proc/sysfs/devtmpfs, console, networking, security and selected userspace. Select built-ins vs modules deliberately. Preserve recovery and requested portability. Record final .config hash and actual build flags, patch order, config normalization and kernel/module artifacts. Do not use a generic flag or scheduler without checking support and workload trade-offs.

## Prebuilt kernels

Verify official package/artifact origin, exact architecture, ABI, config, module release, required firmware, initramfs, filesystem/storage support, signing and external module prerequisites. Extract only what is compatible; do not assume a distribution-specific package works independently. An existing binary kernel is not hardware-pruned by excluding module files. Preserve version-matched modules and do not edit signed images. If a requirement cannot be fulfilled, ask the user to choose an alternative.

Use [drivers](drivers.md), [firmware](firmware.md), [compatibility](compatibility.md) and [reproducibility](reproducibility.md). Check configuration and built artifact metadata without booting the assembled OS.
