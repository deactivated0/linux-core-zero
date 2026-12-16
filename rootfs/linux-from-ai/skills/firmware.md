# Firmware and microcode

Resolve firmware for the selected driver, hardware revision and pinned kernel, not just every file in a large firmware bundle. Use upstream driver source/documentation, firmware metadata, relevant logs from the actual target and module firmware declarations where present. Some drivers load dynamically derived names; a module's declared list alone is not exhaustive.

- Resolve firmware release and exact files, including symlink targets, board variants, regulatory/calibration needs and license/redistribution terms. Never copy a private device calibration blob indiscriminately.
- Resolve CPU microcode for the target architecture/vendor when applicable; choose the supported early-loading method and confirm inclusion in boot artifacts.
- Include firmware and dependencies in initramfs when required for early root storage or other early devices; install runtime files where the selected kernel expects them.
- Preserve firmware signatures/trust requirements. Pin source and file hashes; record required, optional, excluded and unresolved decisions.
- Only omit files when evidence and the portability/upgrade policy permit it. For ambiguous revisions, retain the justified compatible set or request evidence.

Static presence and configuration checks do not prove a device initializes. If required firmware or redistribution rights are unresolved, stop or agree on an alternate acquisition path before deployment.
