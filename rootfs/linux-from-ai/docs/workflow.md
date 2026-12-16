# Workflow and persistent artifacts

LFA delegates work to an AI agent. The repository contains prompts, schemas and starter examples, not a resolver executable or universal installer.

| Phase | Output | Gate |
| :--- | :--- | :--- |
| Discovery | hardware-report.json | Actual target or clearly labeled supplied evidence |
| Interview | lfa-profile.json (draft) | User choices and unresolved items |
| Resolution | compatibility findings, lfa-lock.json | Exact sources, dependency closure, trust decisions |
| Review | reviewed profile | No unresolved decisions; safety-critical blockers resolved |
| Stage | artifacts and manifest | Isolated workspace, matched architecture/ABI |
| Integrity | gate results | Static integrity only; no assembled OS run |
| Deployment | local install log | Explicit physical target and operation approval |
| Handoff | recovery plan and status | User controls first boot |
| Maintenance | new lock, manifest, rollback plan | Reviewed updates and fresh consequential approval |

Save each checkpoint to an isolated workspace such as .lfa/ beside the build artifacts, not the host root or the skill checkout. Keep identifying hardware and disk details in private local records; share sanitized reports. Use [checkpoints](../skills/checkpoints.md) to resume or handle partial failures.

## Formats

- [profile.schema.json](../schemas/profile.schema.json) is the user's design and choices.
- [hardware-report.schema.json](../schemas/hardware-report.schema.json) is device evidence and driver decisions.
- [lockfile.schema.json](../schemas/lockfile.schema.json) is source provenance, pinned inputs and resulting artifact hashes.
- [checkpoint.schema.json](../schemas/checkpoint.schema.json) tracks workflow state.

The draft files in [examples](../examples/) intentionally contain no invented hardware, versions, signatures or hashes. They are valid starting structures, not executable plans. The checkpoint timestamp is illustrative.

## Static integrity checklist

- Target architecture, required CPU instructions, libc/loader and application ABI match.
- Required driver/modalias mapping, transitive Kconfig dependencies, early root storage and filesystem support are recorded.
- Firmware files and symlink targets, microcode, module release and initramfs contents agree with the chosen kernel.
- Trust evidence and artifact/file checksums match; no unresolved required source or dependency remains.
- Path safety, modes, file ownership, service syntax, users/groups, mounts and root configuration are checked without running the assembled system.
- Bootloader and boot artifacts match firmware mode, root parameters and required signing policy.
- Approved destination, free space, backups, recovery method and exact operation plan are current.

The agent must validate schemas and cross-file relationships: matching profile IDs, exact stored file hashes, unique artifact IDs and resolvable dependencies, and evidence consistent with the chosen versions. JSON Schema alone cannot enforce hardware compatibility or guarantee safe installation.

No VM, emulator, test container, spare test installation, or chroot smoke test is part of this workflow. Non-booting integrity checks do not prove the OS will boot. Record failed/unknown gates, stop for critical blockers, and report actual observations only after the installed OS is booted by the user.
