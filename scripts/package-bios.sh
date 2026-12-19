#!/usr/bin/env bash
# Produce a BIOS optical/USB hybrid image with GRUB's i386-pc platform.
set -euo pipefail
(( $# == 3 )) || { echo "Usage: $0 KERNEL OUTPUT_ISO ARCH" >&2; exit 2; }
kernel=$(realpath "$1"); out=$(realpath -m "$2"); arch=$3
case "$arch" in x86_64|i686) ;; *) echo "Unsupported BIOS architecture" >&2; exit 2;; esac
test -s "$kernel"
test ! -e "$out" || { echo "Refusing to overwrite $out" >&2; exit 1; }
for tool in grub-mkrescue xorriso python3 sha256sum; do
 command -v "$tool" >/dev/null || { echo "Missing $tool" >&2; exit 1; }
done
platform=${GRUB_PLATFORM_DIR:-/usr/lib/grub/i386-pc}
test -d "$platform" || { echo "Install grub-pc-bin on the build host" >&2; exit 1; }
python3 - "$kernel" "$arch" <<'PY'
import pathlib,sys
p=pathlib.Path(sys.argv[1])
with p.open('rb') as f: h=f.read(0x240)
if len(h)<0x238 or h[0x1fe:0x200]!=b'\x55\xaa' or h[0x202:0x206]!=b'HdrS':
 raise SystemExit('Expected a Linux x86 bzImage with boot protocol header')
# XLF_KERNEL_64 is bit 0 of xloadflags when the header provides it.
if int.from_bytes(h[0x206:0x208],'little')>=0x20c:
 is64=bool(int.from_bytes(h[0x236:0x238],'little')&1)
 if is64 != (sys.argv[2]=='x86_64'): raise SystemExit('Kernel architecture mismatch')
PY
mkdir -p "$(dirname "$out")"
tmp=$(mktemp -d); trap 'rm -rf -- "$tmp"' EXIT
mkdir -p "$tmp/tree/boot/grub"
cp "$kernel" "$tmp/tree/boot/lcz-bzImage"
cat > "$tmp/tree/boot/grub/grub.cfg" <<'GRUB'
set timeout=2
set default=0
set gfxmode=auto
set gfxpayload=keep
menuentry "Linux Core Zero (BIOS)" {
 linux /boot/lcz-bzImage
}
GRUB
grub-mkrescue -d "$platform" -o "$tmp/image.iso" "$tmp/tree"
xorriso -indev "$tmp/image.iso" -report_el_torito plain 2>&1 | grep -q 'BIOS' ||
 { echo 'Missing BIOS El Torito entry' >&2; exit 1; }
mv "$tmp/image.iso" "$out"
(cd "$(dirname "$out")" && sha256sum "$(basename "$out")" > "$(basename "$out").sha256")
echo "Created $out"
