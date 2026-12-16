#!/usr/bin/env bash
# Build a single-copy EFI FAT boot image appended to a hybrid UEFI ISO.
set -euo pipefail
if (( $# != 2 )); then echo "Usage: $0 KERNEL_BZIMAGE OUTPUT_ISO" >&2; exit 2; fi
kernel=$(realpath "$1")
out=$(realpath -m "$2")
test -s "$kernel"
test ! -e "$out" || { echo "Refusing to overwrite $out" >&2; exit 1; }
mkdir -p "$(dirname "$out")"
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
size=$(stat -c %s "$kernel")
# Round up to a MiB with 1 MiB slack for the FAT filesystem.
mib=$(( (size + 2*1024*1024-1)/(1024*1024) ))
(( mib >= 4 )) || mib=4
truncate -s "${mib}M" "$work/efi.img"
mformat -i "$work/efi.img" -v LCZEFI ::
mmd -i "$work/efi.img" ::/EFI ::/EFI/BOOT
mcopy -i "$work/efi.img" "$kernel" ::/EFI/BOOT/BOOTX64.EFI
mkdir "$work/iso"
printf '%s\n' 'Linux Core Zero 0.1.0 | UEFI x86_64' 'Source and build recipe: https://github.com/deactivated0/linux-core-zero' 'Unsigned kernel: a trusted signature is required with Secure Boot enabled.' 'RAM-only live environment. No disk is mounted or modified automatically.' > "$work/iso/README.txt"
xorriso -as mkisofs -V LCZ_0_1_0 -R \
  -append_partition 2 0xef "$work/efi.img" -appended_part_as_gpt \
  -e --interval:appended_partition_2:all:: -no-emul-boot \
  -o "$out" "$work/iso"
# Read the actual appended ESP rather than relying on the staging image.
python3 "$(dirname "$0")/verify-iso.py" "$out" "$kernel"
(cd "$(dirname "$out")" && sha256sum "$(basename "$out")" > "$(basename "$out").sha256")
