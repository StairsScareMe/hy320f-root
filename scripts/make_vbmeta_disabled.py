#!/usr/bin/env python3
"""
make_vbmeta_disabled.py - turn a stock vbmeta into a verification-disabled one.

Sets the AVB vbmeta header "flags" field (big-endian u32 at offset 120) to 3, which is
AVB_VBMETA_IMAGE_FLAGS_VERIFICATION_DISABLED | HASHTREE_DISABLED. Same size out as in.

Usage:
  python make_vbmeta_disabled.py vbmeta_stock.fex vbmeta_disabled.fex
"""
import sys, struct

def main():
    src, dst = sys.argv[1], sys.argv[2]
    data = bytearray(open(src, "rb").read())
    if data[:4] != b"AVB0":
        raise SystemExit("not an AVB0 vbmeta image")
    old = struct.unpack_from(">I", data, 120)[0]
    struct.pack_into(">I", data, 120, 3)
    open(dst, "wb").write(bytes(data))
    print("vbmeta flags 0x%08x -> 0x00000003 (verification + hashtree disabled)" % old)
    print("wrote", dst, len(data), "bytes")

if __name__ == "__main__":
    main()
