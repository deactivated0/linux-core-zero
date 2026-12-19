#!/usr/bin/env bash
# Single-copy EFI FAT image shared between El Torito and GPT, with compact padding.
set -euo pipefail
if (( $# < 2 || $# > 3 )); then echo "Usage: $0 EFI_BINARY OUTPUT_ISO [full|netboot]" >&2; exit 2; fi
efi=$(realpath "$1"); out=$(realpath -m "$2"); kind=${3:-full}
version=${LCZ_IMAGE_VERSION:-0.3.0}
[[ $version =~ ^[a-zA-Z0-9][a-zA-Z0-9._-]{0,15}$ ]] || { echo "Invalid image version" >&2; exit 1; }
test -s "$efi"
test ! -e "$out" || { echo "Refusing to overwrite $out" >&2; exit 1; }
case "$kind" in full|netboot) ;; *) exit 2;; esac
mkdir -p "$(dirname "$out")"
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
size=$(stat -c %s "$efi")
# Use 64 KiB increments and increase only if the FAT filesystem cannot fit the binary.
blocks=$(( (size + 65535)/65536 + 1 ))
(( blocks>=8 )) || blocks=8
for i in $(seq 0 15); do
    rm -f "$work/efi.img"
    truncate -s "$(( (blocks+i)*65536 ))" "$work/efi.img"
    if mformat -i "$work/efi.img" -v LCZEFI :: &&
       mmd -i "$work/efi.img" ::/EFI ::/EFI/BOOT &&
       mcopy -i "$work/efi.img" "$efi" ::/EFI/BOOT/BOOTX64.EFI; then break; fi
    ((i<15)) || { echo 'Could not fit EFI file'; exit 1; }
done
mkdir "$work/iso"
printf '%s\n' "Linux Core Zero $version | $kind | UEFI x86_64" 'Source: https://github.com/deactivated0/linux-core-zero' 'Unsigned UEFI boot image: firmware trust is required when Secure Boot is enabled.' 'No disk mounting or modification without an explicit user command.' > "$work/iso/README.txt"
label=${version^^}; label=${label//[!A-Z0-9_]/_}
xorriso -as mkisofs -V "LCZ_${label}_${kind^^}" -R -no-pad \
  -append_partition 2 0xef "$work/efi.img" -appended_part_as_gpt \
  -e --interval:appended_partition_2:all:: -no-emul-boot \
  -o "$out" "$work/iso"
python3 "$(dirname "$0")/verify-iso.py" "$out" "$efi"
(cd "$(dirname "$out")" && sha256sum "$(basename "$out")" > "$(basename "$out").sha256")
