#!/usr/bin/env bash
# Build the network-only iPXE SNP image from the locked Debian source.
set -euo pipefail
project=$(realpath "$(dirname "$0")/..")
(( $# == 4 )) || { echo "Usage: $0 IPXE_DSC EXTRACTED_CA_DIR WORK_DIR OUTPUT_EFI"; exit 2; }
dsc=$(realpath "$1"); ca=$(realpath "$2"); work=$(realpath -m "$3"); out=$(realpath -m "$4")
mkdir -p "$work"
test ! -e "$work/ipxe" || { echo 'Use a clean netboot build directory'; exit 1; }
dpkg-source --no-check -x "$dsc" "$work/ipxe"
sed -i 's/^HOST_CFLAGS[[:space:]]*?=.*/HOST_CFLAGS :=/' "$work/ipxe/src/Makefile"
cat >> "$work/ipxe/src/config/local/general.h" <<'CONF'
#define DOWNLOAD_PROTO_HTTPS
#define IMAGE_TRUST_CMD
#undef DOWNLOAD_PROTO_NFS
#undef DOWNLOAD_PROTO_FTP
#undef IMAGE_PNG
#undef NET_PROTO_IPV6
CONF
# Trust all public roots from the same pinned ca-certificates package and the release CA.
# Do not use the Internet CA cross-certification service or external trust overrides.
trust=$(find "$ca" -type f -name '*.crt' | sort | paste -sd, -)
test -n "$trust"
trust="$trust,$project/netboot/release-ca.pem"
make -C "$work/ipxe/src" -j"${IPXE_JOBS:-3}" bin-x86_64-efi/snp.efi \
    EMBED="$project/netboot/boot.ipxe" TRUST="$trust" CERT="$trust" TRUST_EXT=0
cp "$work/ipxe/src/bin-x86_64-efi/snp.efi" "$out"
