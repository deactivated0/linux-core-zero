# Ultra-small network boot

The network ISO contains an x86_64 iPXE SNP EFI executable and almost no other data. To avoid carrying a complete NIC driver stack, it relies on UEFI Simple Network Protocol devices exposed by firmware. Use wired Ethernet with DHCP, DNS, working IPv4 HTTPS and an accurate firmware clock. Wireless association/captive portals are not supported in the network loader.

The embedded script fetches the exact EFI-wrapped kernel from the v0.3.0 GitHub release, then fetches a detached CMS signature and verifies it using the embedded release CA and expected signer name before executing the binary. Image trust is mandatory; the script exits to the iPXE shell on errors without bypassing signature verification. The kernel contains the full initramfs and is byte-identical to BOOTX64.EFI in the full ISO, so downloading an ISO9660 wrapper is unnecessary.

The loader embeds TLS trust roots from the locked Debian CA certificates package and the release-specific code signing chain. CMS payload verification is distinct from firmware Secure Boot: these EFI executables are not signed by a key trusted by stock UEFI Secure Boot implementations. Do not weaken Secure Boot; use appropriately signed boot media or trusted firmware keys if required.

A private release CA and signing key were generated locally only for this release; public certificates are packaged here. The key material is not in this repository/release. An independently rebuilt netboot ISO still targets the published v0.3.0 payload, not a local rebuilt kernel. To publish a different release, change the versioned URL, generate and embed a trusted release-signing chain, and sign the matching payload before publishing.

To rebuild, use the verified source package and scripts/build-netboot.sh. The host build needs GCC, make, binutils, OpenSSL, dpkg-source, liblzma development headers and standard build tools. Use scripts/package-iso.sh with the netboot edition argument to package. No firmware/interface boot or network handshake was tested; use the full ISO if the network path fails.
