#!/usr/bin/env python3
"""
inspect_img.py - read-only inspector for an Allwinner IMAGEWTY update.img.

Finds, for the two partitions we care about (init_boot and vbmeta):
  - the payload offset + stored length
  - the matching V-file (add_sum checksum file) offset
and VALIDATES the add_sum algorithm by reproducing the image's existing checksums.

Offsets are per-device/per-build. Run this on YOUR OWN update.img and feed the
printed numbers into build_rooted.py. Nothing is written; this only reads.

Usage:  python inspect_img.py update.img
"""
import sys, struct

def add_sum(buf):
    """Allwinner V-file checksum: zero-pad to a multiple of 4, sum every LE u32 mod 2^32."""
    if len(buf) % 4:
        buf = buf + b"\x00" * (4 - len(buf) % 4)
    s = 0
    for (v,) in struct.iter_unpack("<I", buf):
        s = (s + v) & 0xffffffff
    return s

def scan(f, magic):
    """Return every file offset where `magic` appears."""
    out = []
    f.seek(0); pos = 0; prev = b""; CH = 16 * 1024 * 1024
    while True:
        chunk = f.read(CH)
        if not chunk:
            break
        hay = prev + chunk; base = pos - len(prev); i = 0
        while True:
            j = hay.find(magic, i)
            if j < 0:
                break
            out.append(base + j); i = j + 1
        prev = hay[-16:]; pos += len(chunk)
    return out

def main():
    path = sys.argv[1]
    f = open(path, "rb")
    head = f.read(512 * 1024)
    if head[:8] != b"IMAGEWTY":
        sys.exit("Not an IMAGEWTY image (missing magic at offset 0).")
    size = f.seek(0, 2)

    # The file table is a list of 1024-byte entries starting at offset 1024.
    # Each entry holds the partition name (ASCII at +8) and, among its u32 words,
    # the in-image offset of the payload. We confirm each candidate by checking the
    # real boot/vbmeta magic at that offset, which makes the parse self-validating.
    android = set(scan(f, b"ANDROID!"))   # boot / init_boot / recovery / vendor_boot
    avb = set(scan(f, b"AVB0"))           # vbmeta*

    def entry_offset(name_sub, magicset):
        off = 1024
        while off + 1024 <= len(head):
            nm = head[off + 8: off + 8 + 64].split(b"\x00")[0]
            if nm and all(32 <= c < 127 for c in nm):
                if name_sub in nm.decode("ascii", "replace").upper():
                    words = [struct.unpack_from("<I", head, off + k)[0] for k in range(0, 256, 4)]
                    for w in words:
                        if w in magicset:
                            return w
            off += 1024
        return None

    def vfile_offset(name_sub):
        off = 1024
        while off + 1024 <= len(head):
            nm = head[off + 8: off + 8 + 64].split(b"\x00")[0]
            if nm and all(32 <= c < 127 for c in nm):
                if name_sub in nm.decode("ascii", "replace").upper():
                    words = [struct.unpack_from("<I", head, off + k)[0] for k in range(0, 256, 4)]
                    cand = sorted(w for w in words if 0x1000 < w <= size)
                    if cand:
                        return cand[-1]
            off += 1024
        return None

    ib = entry_offset("INIT_BOOT_FEX", android)
    vb = entry_offset("VBMETA_FEX", avb)
    ib_v = vfile_offset("VINIT_BOOT_FEX")
    vb_v = vfile_offset("VVBMETA_FEX")
    if None in (ib, vb, ib_v, vb_v):
        sys.exit("Could not locate all partitions. Found: ib=%s vb=%s ib_v=%s vb_v=%s" % (ib, vb, ib_v, vb_v))

    ib_len = ib_v - ib          # payload runs up to its V-file
    vb_len = vb_v - vb

    f.seek(ib); ib_data = f.read(ib_len)
    f.seek(vb); vb_data = f.read(vb_len)
    f.seek(ib_v); ib_stored = struct.unpack("<I", f.read(4))[0]
    f.seek(vb_v); vb_stored = struct.unpack("<I", f.read(4))[0]

    print("image size : 0x%x (%d)" % (size, size))
    print()
    print("init_boot  payload @ 0x%-10x len 0x%-8x  V-file @ 0x%x" % (ib, ib_len, ib_v))
    print("           stored checksum 0x%08x | add_sum 0x%08x | %s" % (
        ib_stored, add_sum(ib_data), "MATCH" if ib_stored == add_sum(ib_data) else "MISMATCH"))
    print("vbmeta     payload @ 0x%-10x len 0x%-8x  V-file @ 0x%x" % (vb, vb_len, vb_v))
    print("           stored checksum 0x%08x | add_sum 0x%08x | %s" % (
        vb_stored, add_sum(vb_data), "MATCH" if vb_stored == add_sum(vb_data) else "MISMATCH"))
    print()
    print("If both say MATCH, the checksum math is correct for this image. Feed build_rooted.py:")
    print("  --ib-off 0x%x --ib-len 0x%x --ib-vfile 0x%x \\" % (ib, ib_len, ib_v))
    print("  --vb-off 0x%x --vb-len 0x%x --vb-vfile 0x%x" % (vb, vb_len, vb_v))

if __name__ == "__main__":
    main()
