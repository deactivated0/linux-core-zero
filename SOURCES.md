# Source provenance

The upstream Linux kernel tarball, detached release signature and signing fingerprint are pinned in [sources.lock.json](sources.lock.json). The fingerprint is Greg Kroah-Hartman's published stable-release key (647F28654894E3BD457199BE38DBBDC86092693E); see [kernel.org verification guidance](https://www.kernel.org/signature.html). The release signature for Linux 7.3.9 was verified against that fingerprint.

The binary userspace is curated from Debian 13 (trixie) packages. The Debian InRelease signature was verified using the Debian archive keyring, and main and non-free-firmware binary/source index hashes were matched against the signed metadata. Every selected .deb was individually checked against SHA-256. The source lock includes exact binary versions, package paths, hashes, and corresponding source package files with hashes. Only selected rtl_nic files from firmware-realtek are copied; firmware licenses are retained.

To fetch the corresponding source archives and Debian packaging material for the runtime, as well as the exact Linux kernel tarball and signature:

~~~sh
python3 scripts/download-lock.py sources.lock.json corresponding-source --sources
~~~

This is a source retrieval helper, not a request to install a package manager. It checks each downloaded archive against the signed-index-derived lock and fails on missing or changed content. Preserve the downloaded source files alongside the ISO when redistributing. If live Debian package URLs no longer carry a pinned file, use [snapshot.debian.org](https://snapshot.debian.org/) to retrieve the exact matching path and checksum. Do not replace an unavailable version with a different one.

The project's build configuration, overlay and scripts are in this repository. No Debian package-manager database or host certificates are included. Package copyright notices are carried in the root filesystem under /usr/share/doc. All bundled components keep their original licenses; the MIT license applies only to project-authored material.

## Linux From AI and optional agents

The included text skill is pinned to upstream commit 9336a2793d670afa1bb6137f2e989cf3d03b2edb. See [snapshot provenance](rootfs/linux-from-ai/UPSTREAM.md). The agents themselves are not distributed in the ISO; their vendor installer endpoints and the optional, hash-pinned Node.js runtime are described in [CLI agents](docs/CLI-AGENTS.md).
