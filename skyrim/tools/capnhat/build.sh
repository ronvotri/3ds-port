#!/usr/bin/env bash
# Build SkyrimVH-CapNhat.cia: build.sh <cay_port> <thu_muc_ra>   (chay trong WSL, can docker)
set -euo pipefail
S="$(cd "$(dirname "$0")" && pwd)"; PORT="$1"; O="$2"
rm -rf "$O"; mkdir -p "$O/romfs"
cp "$S/main.c" "$O/"
cp "$PORT/engine/app/ctr/home96/icon.png" "$PORT/engine/app/ctr/home96/banner.bnr" "$O/"
cp /etc/ssl/certs/ca-certificates.crt "$O/romfs/cacert.pem"
sed 's/\r$//; s/^\xef\xbb\xbf//
     s/Title: "OpenSK"/Title: "SKVHUp"/; s/CTR-HB-OS91/CTR-HB-SKVU/; s/UniqueId: 0x0F738/UniqueId: 0x0F73A/
     s/RootPath: ".\/cia_romfs"/RootPath: ".\/romfs"/; s/SystemMode: dev1/SystemMode: 64MB/; s/SystemModeExt: 178MB/SystemModeExt: Legacy/
     s/^   - am:app$/   - am:app\n   - am:net/' "$PORT/engine/app/ctr/ctr.rsf" > "$O/app.rsf"
docker run --rm -v "$O:/w" -w /w 3ds-d2/toolchain:local bash -c '
  set -e; export PATH="$DEVKITARM/bin:/opt/devkitpro/tools/bin:$PATH"; P=/opt/devkitpro/portlibs/3ds
  arm-none-eabi-gcc -march=armv6k -mtune=mpcore -mfloat-abi=hard -mtp=soft -O2 -Wall -D__3DS__ \
    -I$P/include -I/opt/devkitpro/libctru/include main.c -o app.elf -specs=3dsx.specs \
    -L$P/lib -L/opt/devkitpro/libctru/lib -lcurl -lmbedtls -lmbedx509 -lmbedcrypto -lz -lctru -lm
  smdhtool --create "Skyrim VH - Cap nhat" "Tai ban Skyrim Viet Hoa moi" "Votri Valley" icon.png app.smdh'
docker run --rm -v "$O:/w" -w /w 3ds-d2/ctrtools:local \
  makerom -f cia -target t -rsf app.rsf -elf app.elf -icon app.smdh -banner banner.bnr -o SkyrimVH-CapNhat.cia
ls -l "$O/SkyrimVH-CapNhat.cia"
