#!/usr/bin/env bash
# Rootless reproducible-input build recipe. Run on x86_64 Debian 13 or equivalent.
if [[ ${1:-} == --target ]]; then
  shift
  exec bash "$(dirname "$0")/scripts/build-portable.sh" "$@"
fi
set -euo pipefail
cd "$(dirname "$0")"
project=$(pwd)
full_version=${LCZ_FULL_VERSION:-0.3.1-dev}
[[ $full_version =~ ^[a-zA-Z0-9][a-zA-Z0-9._-]{0,15}$ ]] || { echo "Invalid LCZ_FULL_VERSION" >&2; exit 1; }
case "$project" in *[[:space:]]*) echo 'Build path must have no whitespace' >&2; exit 1;; esac
test "$(uname -m)" = x86_64 || { echo 'x86_64 host required' >&2; exit 1; }
for tool in gcc g++ make ld as readelf curl python3 dpkg-deb dpkg-source openssl xz tar gpg sha256sum; do
 command -v "$tool" >/dev/null || { echo "Missing host tool: $tool" >&2; exit 1; }
done
work=${LCZ_BUILD_DIR:-"$project/rebuild"}
mkdir -p "$work"
work=$(realpath "$work")
test ! -e "$work/root" || { echo "Use a fresh build directory: $work" >&2; exit 1; }
mkdir -p "$work/downloads" "$work/extracted" "$work/firmware" "$work/tools" "$work/source" "$work/kbuild" "$work/gnupg" "$work/dist"
chmod 700 "$work/gnupg"
python3 scripts/download-lock.py sources.lock.json "$work/downloads"
gpg --homedir "$work/gnupg" --batch --no-autostart --import config/kernel-release-key.asc || gpg --homedir "$work/gnupg" --list-keys 647F28654894E3BD457199BE38DBBDC86092693E >/dev/null
xz -dc "$work/downloads/linux-7.3.9.tar.xz" | gpg --homedir "$work/gnupg" --batch --no-autostart --verify "$work/downloads/linux-7.3.9.tar.sign" -
for p in "$work"/downloads/{runtime,extra-runtime,wifi-runtime}/*.deb; do dpkg-deb -x "$p" "$work/extracted"; done
for p in "$work"/downloads/{tools,extra-tools}/*.deb; do dpkg-deb -x "$p" "$work/tools"; done
for p in "$work"/downloads/firmware/*.deb; do dpkg-deb -x "$p" "$work/firmware"; done
mkdir -p "$work/extracted/usr/lib/firmware" "$work/extracted/usr/share/doc/firmware-realtek"
cp -a "$work/firmware/usr/lib/firmware/rtl_nic" "$work/extracted/usr/lib/firmware/"
cp "$work/firmware/usr/share/doc/firmware-realtek/copyright" "$work/extracted/usr/share/doc/firmware-realtek/"
mkdir -p "$work/wifi-firmware"
for p in "$work"/downloads/wifi-firmware/*.deb; do dpkg-deb -x "$p" "$work/wifi-firmware"; done
for d in "$work"/wifi-firmware/usr/share/doc/firmware-*; do
 mkdir -p "$work/extracted/usr/share/doc/${d##*/}"
 cp "$d/copyright" "$work/extracted/usr/share/doc/${d##*/}/"
done
python3 scripts/stage-wifi.py "$work/extracted" "$work/firmware" "$work/wifi-firmware"
python3 scripts/assemble-rootfs.py "$work/extracted" rootfs "$work/root" "$work/rootfs.cpio"
python3 scripts/verify-rootfs.py "$work/rootfs.cpio"
tar -xJf "$work/downloads/linux-7.3.9.tar.xz" -C "$work/source"
T="$work/tools"; S="$work/source/linux-7.3.9"; B="$work/kbuild"
export PATH="$T/usr/bin:$PATH" BISON_PKGDATADIR="$T/usr/share/bison" M4="$T/usr/bin/m4"
export LD_LIBRARY_PATH="$T/usr/lib/x86_64-linux-gnu" CPATH="$T/usr/include" LIBRARY_PATH="$T/usr/lib/x86_64-linux-gnu"
export KBUILD_BUILD_USER=linux-core-zero KBUILD_BUILD_HOST=build KBUILD_BUILD_TIMESTAMP='2026-12-16 00:00:00 UTC' KBUILD_BUILD_VERSION=1
make -C "$S" O="$B" ARCH=x86_64 tinyconfig
"$S/scripts/kconfig/merge_config.sh" -m -O "$B" "$B/.config" "$project/config/kernel.fragment"
"$S/scripts/config" --file "$B/.config" --set-str INITRAMFS_SOURCE "$work/rootfs.cpio"
make -C "$S" O="$B" ARCH=x86_64 olddefconfig
"$S/scripts/config" --file "$B/.config" -e INITRAMFS_COMPRESSION_XZ -d INITRAMFS_COMPRESSION_NONE -d INITRAMFS_COMPRESSION_GZIP
make -C "$S" O="$B" ARCH=x86_64 olddefconfig
python3 "$project/scripts/check-config.py" "$B/.config"
make -C "$S" O="$B" ARCH=x86_64 -j"${JOBS:-$(nproc)}" bzImage
LCZ_IMAGE_VERSION="$full_version" "$project/scripts/package-iso.sh" "$B/arch/x86/boot/bzImage" "$work/dist/linux-core-zero-$full_version-x86_64.iso"
cp "$B/arch/x86/boot/bzImage" "$work/dist/linux-core-zero-$full_version-x86_64.efi"
if [[ ${LCZ_FULL_ONLY:-0} == 1 ]]; then echo "Full ISO: $work/dist/"; exit 0; fi
# Rebuild the release-pinned network launcher (downloads our publicly signed payload).
# The private release signing keys are not required or distributed for this step.
python3 "$project/scripts/download-lock.py" "$project/sources.lock.json" "$work/source-bundle" --sources --source-package ipxe
# Build iPXE with the host toolchain; the kernel toolchain library paths are not needed.
(
 unset LD_LIBRARY_PATH CPATH LIBRARY_PATH
 "$project/scripts/build-netboot.sh" "$(find "$work/source-bundle/corresponding-source/ipxe" -name '*.dsc' -print -quit)" "$work/extracted/usr/share/ca-certificates" "$work/netboot" "$work/netboot.efi"
)
"$project/scripts/package-iso.sh" "$work/netboot.efi" "$work/dist/linux-core-zero-0.3.0-netboot-x86_64.iso" netboot
echo "Done: $work/dist/"
