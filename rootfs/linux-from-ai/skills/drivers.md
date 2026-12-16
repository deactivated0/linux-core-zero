# Hardware-aware driver resolution

For every required device, map PCI/USB/platform IDs and modaliases to supported drivers in the exact selected kernel. Consult the pinned tree's device tables, Kconfig and Kbuild, generated module aliases, upstream documentation and current binding evidence. Current bindings help but are not proof that another release includes support. Keep evidence and confidence for each mapping.

1. Identify direct driver candidates, bus/platform infrastructure, hardware variants and feature requirements.
2. Expand Kconfig selections and dependencies recursively, including shared subsystems, helper modules, firmware loaders, filesystems, crypto and storage layers. Review normalized configuration for symbols that were dropped or changed.
3. Ensure boot-critical controller, partition, root filesystem, encryption and early input support are built in or available in the selected initramfs. Include module dependencies and loading rules where needed.
4. Include coldplug/hotplug, recovery console/keyboard, required USB, networking, power and thermal features, and any explicitly requested future hardware. Avoid relying solely on localmodconfig or lsmod.
5. Classify the result as required, optional, excluded or unresolved. Explain impact of exclusions and get agreement on portability policy.

For prebuilt kernels inspect shipped config and matching modules (including built-ins), module dependencies and aliases; do not claim custom configuration changes. Resolve firmware through [firmware](firmware.md). Record component, device evidence, driver, Kconfig symbol(s), dependency list, firmware paths, availability and unresolved risk in the hardware report. Unknown boot-critical support blocks deployment; no pre-install boot test.
