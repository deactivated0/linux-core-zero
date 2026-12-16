# Compatibility resolution

Classify every issue as a hard blocker, an explicit trade-off or unknown. Record the actual version/architecture evidence, not broad assurances. User choices are open-ended; the examples below are checks, not a fixed supported matrix.

| Combination | Resolve before proceeding |
| :--- | :--- |
| CPU architecture/tuning and binary | ELF architecture, instruction requirements and target features |
| Kernel and boot root | Matching storage, filesystem, crypto, initramfs and module version |
| Custom tinyconfig and userspace | Required syscalls, dev/proc/sysfs, namespaces and platform features |
| External kernel and independent userspace | Module ABI, package scripts, firmware, signing, boot prerequisites |
| glibc/musl/BusyBox/GNU and applications | Dynamic loader, libc ABI, NSS and expected utility options |
| Package repositories and target | Repository provenance, ABI and ownership; no unsupported mixed base |
| Init and graphical session | Service units, device/seat management, logging, session interfaces |
| GPU and desktop/gaming | Driver/firmware and compatible userspace APIs; multilib where required |
| Secure Boot and bootloader/kernel/modules | Actual trusted key chain and policy; no silent disabling |
| Encrypted/RAID/LVM root and boot | Early unlock/assembly tooling, kernel support, recovery credentials |
| Filesystem/snapshot/bootloader | Features supported by boot path and chosen snapshot/rollback layout |

For conflicts, explain what cannot coexist and offer viable changes while keeping user preference authoritative. Unknown boot-critical or security compatibility blocks deployment until resolved. Noncritical uncertainties may be accepted explicitly with limitations. Record evidence, class, resolution and remaining risk. Static consistency is not runtime verification.
