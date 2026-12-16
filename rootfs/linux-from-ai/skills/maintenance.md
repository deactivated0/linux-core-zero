# Maintenance and updates

Support the selected package manager, source build or tracked native-binary model. Ask whether the user wants an update report or execution. Audit the installed inventory, version/ABI dependencies, ownership, available disk, security advisories and current trusted sources. Respect pinned versions and approved update channels; do not switch kernels, init, libc or repositories silently.

1. Prepare a lockfile diff with versions, provenance, file changes, dependency closure, expected downtime, security impact and compatibility. Keep the last known-good lock and artifacts.
2. Stage new artifacts separately. Verify hashes/signatures, runtime/loader/architecture, conflicts and available storage. Use only static checks before installation; no alternative test boot.
3. Plan rollback and backup first. Preserve working kernel/initramfs/boot entry and security chain when updating boot-critical components. Btrfs snapshots can complement an independent backup.
4. Ask for approval of consequential operations. Use the selected package manager's supported transactions or carefully tracked file deployment. For native binaries, enforce ownership, reject collisions, preserve config and permissions, and atomically replace individual files where feasible; multi-file updates are not automatically atomic.
5. Record actual outcome, file manifest and updated lock only after successful application. Do not reboot automatically. Post-install observations are separate from staging checks.

An AI terminal can assist on demand or report available updates by user choice. No unrestricted root daemon, secret leakage or unattended destructive update. Use [recovery](recovery.md) and [checkpoints](checkpoints.md) for interruptions or rollback.
