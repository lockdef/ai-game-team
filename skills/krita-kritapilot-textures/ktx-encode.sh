#!/bin/bash
# PNG -> KTX2 with mipmaps. colour maps: ETC1S (BasisLZ), sRGB. data maps (normal, ORM): UASTC + Zstd, linear.
# usage: ktx-encode.sh color|data in.png out.ktx2      (KTX=/path/to/KTX-Software-4.x-Linux-x86_64)
set -euo pipefail
KTX=${KTX:-/workspace/tools/ktx/KTX-Software-4.4.2-Linux-x86_64}; export LD_LIBRARY_PATH=$KTX/lib
case $1 in
  color) "$KTX/bin/ktx" create --format R8G8B8A8_SRGB --assign-tf srgb --encode basis-lz --generate-mipmap "$2" "$3" ;;
  data)  "$KTX/bin/ktx" create --format R8G8B8A8_UNORM --assign-tf linear --encode uastc --uastc-quality 2 --zstd 18 --generate-mipmap "$2" "$3" ;;
  *) echo "kind must be color|data"; exit 2 ;;
esac
"$KTX/bin/ktx" validate "$3" >/dev/null && ls -la "$3"
