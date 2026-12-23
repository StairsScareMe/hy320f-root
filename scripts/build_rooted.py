#!/usr/bin/env python3
"""
build_rooted.py - build a minimal-diff rooted IMAGEWTY from stock.

Copies the stock update.img byte-for-byte, overwrites ONLY the init_boot payload
(with a Magisk-patched init_boot) and the vbmeta payload (with a verification-disabled
vbmeta), both at their original offsets and padded to the original stored length, then
recomputes the two V-file (add_sum) checksums so PhoenixSuit will accept the image.

Everything else (dlinfo, sys_partition, every other partition) is untouched, so the
image flashes exactly like stock did (reserve/calibration partition preserved).

Get the offsets from inspect_img.py run on YOUR stock image.

Usage:
  python build_rooted.py \
      --stock update.img --out rooted.img \
      --initboot init_boot_magisk.img --vbmeta vbmeta_disabled.fex \
      --ib-off 0x11585000 --ib-len 0x800000 --ib-vfile 0x11d85000 \
      --vb-off 0x85b47400 --vb-len 0x2000   --vb-vfile 0x85b49400
"""
import argparse, os, shutil, struct

def add_sum(buf):
    if len(buf) % 4:
        buf = buf + b"\x00" * (4 - len(buf) % 4)
    s = 0
    for (v,) in struct.iter_unpack("<I", buf):
        s = (s + v) & 0xffffffff
    return s

def h(x):
    return int(x, 0)

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--stock", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--initboot", required=True, help="Magisk-patched init_boot image")
    p.add_argument("--vbmeta", required=True, help="verification-disabled vbmeta (.fex)")
    for n in ("ib-off", "ib-len", "ib-vfile", "vb-off", "vb-len", "vb-vfile"):
        p.add_argument("--" + n, required=True, type=h)
    a = p.parse_args()

    ib = open(a.initboot, "rb").read()
    vb = open(a.vbmeta, "rb").read()
    if ib[:8] != b"ANDROID!":
        raise SystemExit("patched init_boot is not an ANDROID! image")
    if vb[:4] != b"AVB0":
        raise SystemExit("vbmeta is not an AVB0 image")
    if len(ib) > a.ib_len:
        raise SystemExit("patched init_boot (%d) is larger than the partition (%d)" % (len(ib), a.ib_len))
    if len(vb) > a.vb_len:
        raise SystemExit("vbmeta (%d) is larger than the partition (%d)" % (len(vb), a.vb_len))
    ibp = ib + b"\x00" * (a.ib_len - len(ib))     # zero-pad to the exact stored size
    vbp = vb + b"\x00" * (a.vb_len - len(vb))

    with open(a.stock, "rb") as s:
        s.seek(a.ib_off); assert s.read(8) == b"ANDROID!", "stock ib-off does not point at ANDROID! (wrong offset)"
        s.seek(a.vb_off); assert s.read(4) == b"AVB0", "stock vb-off does not point at AVB0 (wrong offset)"

    if os.path.exists(a.out) and os.path.getsize(a.out) == os.path.getsize(a.stock):
        print("reusing existing output copy (same size)")
    else:
        print("copying stock image ...")
        shutil.copyfile(a.stock, a.out)

    with open(a.out, "r+b") as f:
        f.seek(a.ib_off); f.write(ibp)
        f.seek(a.vb_off); f.write(vbp)
        ibsum, vbsum = add_sum(ibp), add_sum(vbp)
        f.seek(a.ib_vfile); f.write(struct.pack("<I", ibsum) + b"\x00" * 12)
        f.seek(a.vb_vfile); f.write(struct.pack("<I", vbsum) + b"\x00" * 12)

    # verify
    with open(a.out, "rb") as g:
        assert os.path.getsize(a.out) == os.path.getsize(a.stock), "output size changed"
        g.seek(a.ib_vfile); assert struct.unpack("<I", g.read(4))[0] == ibsum
        g.seek(a.vb_vfile); assert struct.unpack("<I", g.read(4))[0] == vbsum
    print("init_boot @0x%x len 0x%x  V@0x%x = 0x%08x" % (a.ib_off, a.ib_len, a.ib_vfile, ibsum))
    print("vbmeta    @0x%x len 0x%x  V@0x%x = 0x%08x" % (a.vb_off, a.vb_len, a.vb_vfile, vbsum))
    print("OK ->", a.out)

if __name__ == "__main__":
    main()
