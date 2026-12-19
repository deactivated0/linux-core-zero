#!/usr/bin/env bash
# Additional architecture builds. Run on a Debian amd64 host.
set -euo pipefail
cd "$(dirname "$0")/.."
project=$PWD
target=${1:-}
case "$target" in
 bios-x86_64)
  work=${LCZ_BUILD_DIR:-"$project/rebuild"}
  full_version=${LCZ_FULL_VERSION:-0.3.1-dev}
  if [[ ! -s "$work/dist/linux-core-zero-$full_version-x86_64.efi" ]]; then
   LCZ_FULL_ONLY=1 bash build.sh
  fi
  scripts/package-bios.sh "$work/dist/linux-core-zero-$full_version-x86_64.efi" "$work/dist/linux-core-zero-bios-x86_64.iso" x86_64
  exit;;
 bios-i686) arch=x86; deb=i386; triplet=i386-linux-gnu; cross=; profile=i686; image=arch/x86/boot/bzImage; goal=bzImage;;
 uefi-arm64) arch=arm64; deb=arm64; triplet=aarch64-linux-gnu; cross=aarch64-linux-gnu-; profile=arm64; image=arch/arm64/boot/Image; goal=Image;;
 uboot-armv7) arch=arm; deb=armhf; triplet=arm-linux-gnueabihf; cross=arm-linux-gnueabihf-; profile=armhf; image=arch/arm/boot/zImage; goal=zImage;;
 *) echo "Usage: $0 bios-x86_64|bios-i686|uefi-arm64|uboot-armv7" >&2; exit 2;;
esac
[[ $(uname -m) == x86_64 ]] || { echo 'Use a Debian x86_64 build host' >&2; exit 1; }
for tool in make gcc g++ ld as bc bison flex curl python3 dpkg-deb apt-get gpg xz readelf sha256sum "${cross}gcc"; do
 command -v "$tool" >/dev/null || { echo "Missing host tool: $tool" >&2; exit 1; }
done
work=$(realpath -m "${LCZ_PORTABLE_DIR:-$project/rebuild/portable-$target}")
case "$work" in *[[:space:]]*) echo 'Build path must have no whitespace' >&2; exit 1;; esac
[[ ! -e "$work" ]] || { echo "Use a new build directory: $work" >&2; exit 1; }
mkdir -p "$work"/{downloads,source,kbuild,gnupg,extracted,dist}
chmod 700 "$work/gnupg"
# APT verifies Debian's signed Release metadata and package hashes. Isolate all
# state from the host package database. Download only, never install.
source_args=()
[[ ${LCZ_PORTABLE_SOURCES:-0} != 1 ]] || source_args+=(--with-sources)
python3 scripts/fetch-portable-runtime.py "$deb" "$work" "${source_args[@]}"
for debfile in "$work"/apt/archives/*.deb; do dpkg-deb -x "$debfile" "$work/extracted"; done
python3 scripts/assemble-portable.py "$work/extracted" "$project/rootfs" "$work/root" "$work/rootfs.cpio" --triplet "$triplet"
# Reuse the pinned and signed upstream kernel from the original build.
python3 - "$project/sources.lock.json" "$work/downloads" <<'PY'
import hashlib,json,pathlib,subprocess,sys
k=json.loads(pathlib.Path(sys.argv[1]).read_text())['kernel']; d=pathlib.Path(sys.argv[2])
for url,sha in [(k['url'],k['sha256']),(k['signature_url'],k['signature_sha256'])]:
 p=d/url.rsplit('/',1)[-1]
 subprocess.run(['curl','-fLsS','--retry','2','-o',str(p),url],check=True)
 with p.open('rb') as f: got=hashlib.file_digest(f,'sha256').hexdigest()
 if got!=sha: raise SystemExit('Checksum mismatch: '+url)
PY
gpg --homedir "$work/gnupg" --batch --no-autostart --import config/kernel-release-key.asc
gpg --homedir "$work/gnupg" --batch --no-autostart --list-keys 647F28654894E3BD457199BE38DBBDC86092693E >/dev/null
xz -dc "$work/downloads/linux-7.3.9.tar.xz" | gpg --homedir "$work/gnupg" --batch --no-autostart --verify "$work/downloads/linux-7.3.9.tar.sign" -
tar -xJf "$work/downloads/linux-7.3.9.tar.xz" -C "$work/source"
S="$work/source/linux-7.3.9"; B="$work/kbuild"
export KBUILD_BUILD_USER=linux-core-zero KBUILD_BUILD_HOST=build
args=( -C "$S" O="$B" ARCH="$arch" CROSS_COMPILE="$cross" )
make "${args[@]}" tinyconfig
"$S/scripts/kconfig/merge_config.sh" -m -O "$B" "$B/.config" config/portable-common.fragment "config/portable-$profile.fragment"
"$S/scripts/config" --file "$B/.config" --set-str INITRAMFS_SOURCE "$work/rootfs.cpio"
make "${args[@]}" olddefconfig
python3 scripts/check-portable-config.py "$profile" "$B/.config"
make "${args[@]}" -j"${JOBS:-$(nproc)}" "$goal"
cp "$B/.config" "$work/dist/kernel.config"
cp "$work/apt/runtime-manifest.json" "$work/dist/runtime-manifest.json"
case "$target" in
 bios-i686)
  scripts/package-bios.sh "$B/$image" "$work/dist/linux-core-zero-bios-i686.iso" i686;;
 uefi-arm64)
  scripts/package-efi-portable.sh "$B/$image" "$work/dist/linux-core-zero-uefi-arm64.iso";;
 uboot-armv7)
  make "${args[@]}" -j"${JOBS:-$(nproc)}" dtbs
  mkdir "$work/dist/armv7-uboot"
  cp "$B/$image" "$work/dist/armv7-uboot/zImage"
  python3 - "$B/arch/arm/boot/dts" "$work/dist/armv7-uboot/dts" <<'PY'
import pathlib,shutil,sys
src,dst=map(pathlib.Path,sys.argv[1:])
for p in src.rglob("*.dtb"):
 out=dst/p.relative_to(src);out.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,out)
PY
  printf "%s\n" "Load zImage and the matching board DTB with your board-specific U-Boot commands." "Use bootz KERNEL_ADDRESS - DTB_ADDRESS and the board-specific console arguments." "The initramfs is embedded in zImage. See docs/ARCHITECTURES.md." > "$work/dist/armv7-uboot/README.txt"
  tar -C "$work/dist" -czf "$work/dist/linux-core-zero-armv7-uboot.tar.gz" armv7-uboot
  (cd "$work/dist" && sha256sum linux-core-zero-armv7-uboot.tar.gz > linux-core-zero-armv7-uboot.tar.gz.sha256);;
esac
echo "Outputs: $work/dist"
