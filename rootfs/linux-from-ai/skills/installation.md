# Direct installation

No VM, emulator, chroot smoke test, test operating system or spare test installation. Build/configuration probes and static inspection of staged files are allowed. This reduces first-boot confidence; tell the user. ISO/live media are optional only when requested.

## Plan and approve

Identify the target explicitly, including local disk identity, partition layout, mounts, filesystems, existing OS/EFI entries, firmware mode and security state. Clarify persistent vs live/removable, filesystem (Btrfs/ext4/other), root layout, compression, swap, encryption, bootloader, initramfs, Secure Boot/TPM, authentication and recovery. Keep secrets and identifying disk IDs local.

Use a dedicated staging workspace and explicit TARGET_ROOT, never host /. Check its canonical path, mount boundaries and symlinks before writing. Resolve all boot-critical blockers and the non-booting integrity gate. Show exact intended operations, physical target, impact, existing data to preserve, space requirements, backup and recovery plan. Ask for explicit approval for partitioning, formatting, overwrites, mounts affecting existing data, boot entry or security changes and other consequential actions. Do not take a profile or checkpoint as authorization.

## Deploy

Recheck the approved disk identity and current mounts immediately before changes. Stop on ambiguity, changed identity or scope. Install to the approved filesystem; preserve existing OS/EFI entries unless explicitly approved otherwise. Create selected root layout, metadata, init services, users, mounts, modules/firmware, bootloader config and boot artifacts. Maintain correct permissions and file ownership. Verify root/boot parameters, matching modules and trusted signing chain without booting. Keep secrets protected; never silently disable Secure Boot, TPM, encryption or auth. Backups are distinct from snapshots.

Log every consequential operation, result and artifact. On a failure, inspect partial state; never replay arbitrary destructive commands. Follow [checkpoints](checkpoints.md) and [recovery](recovery.md). Do not reboot automatically. Hand off user-controlled first boot and post-install observations, clearly separating installed from verified.
