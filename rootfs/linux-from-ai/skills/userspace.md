# Userspace and software model

Let the user choose PID 1/init (Dinit, systemd, OpenRC, runit, s6 or another compatible system), libc, GNU/BusyBox/hybrid tools, shell, software sources and applications. Verify init can act as PID 1 and supply service dependencies, mount/device management, logging, networking, login and shutdown. Verify the selected desktop's seat/session interfaces separately.

## Runtime closure

Resolve compiler/target ABI and architecture, filesystem layout, C/C++ runtime, ELF interpreter, library SONAMEs and dependencies, certificates, DNS/NSS, locale/timezone, credentials and required runtime data. Inspect foreign/untrusted ELF statically (for example readelf); do not execute it with ldd or run the assembled target system. Keep host toolchain and runtime libraries separate. Build from a verified dependency graph or extract compatible packages with safe paths, modes and symlinks; avoid unsupported repository mixing.

## Software acquisition

Offer source builds, compatible package managers, tracked native binaries, or a hybrid. No conventional package manager does not mean no accounting. Keep a per-artifact source/version/hash/license, dependency list, installed path ownership, mode, symlink and digest manifest. Reject unexpected path collisions, shared file replacement and ABI mismatches. Keep package database ownership consistent in hybrid systems.

Use official releases or trusted compatible sources; resolve an AI terminal's architecture, runtime dependencies, TLS certificates and credentials if requested. Prefer independently verifiable native executables when available; do not pipe downloads into a privileged shell. If a tool requires an unsupported runtime, explain and offer alternatives. Keep build-only tools out of the installed root unless requested.
