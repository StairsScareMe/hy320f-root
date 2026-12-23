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

    # Collect every printable file-table entry as (NAME, [256 u32 words]).
    entries = []
    off = 1024
    while off + 1024 <= len(head):
        nm = head[off + 8: off + 8 + 64].split(b"\x00")[0]
        if nm and all(32 <= c < 127 for c in nm):
            words = [struct.unpack_from("<I", head, off + k)[0] for k in range(0, 1024, 4)]
            entries.append((nm.decode("ascii", "replace").upper(), words))
        off += 1024

    def find(pred):
        for name, words in entries:
            if pred(name):
                return words
        return None

    w_ib  = find(lambda n: "INIT_BOOT_FEX" in n and "VINIT_BOOT_FEX" not in n)
    w_vb  = find(lambda n: "VBMETA_FEX" in n and "VVBMETA" not in n and "SYSTEM" not in n and "VENDOR" not in n)
    w_ibv = find(lambda n: "VINIT_BOOT_FEX" in n)
    w_vbv = find(lambda n: "VVBMETA_FEX" in n and "SYSTEM" not in n and "VENDOR" not in n)
    if not all((w_ib, w_vb, w_ibv, w_vbv)):
        sys.exit("Could not find the init_boot / vbmeta table entries.")

    # The payload offset lives at a fixed word index in every entry. Learn that index from the
    # init_boot entry (the word that equals a real ANDROID! offset), then read it in every entry.
    field = next((k for k, w in enumerate(w_ib) if w in android), None)
    if field is None:
        sys.exit("Could not determine the offset-field position from the init_boot entry.")

    ib, vb, ib_v, vb_v = w_ib[field], w_vb[field], w_ibv[field], w_vbv[field]
    if vb not in avb:
        sys.exit("Parse error: vbmeta offset 0x%x does not point at AVB0." % vb)
    if not (ib_v > ib and vb_v > vb):
        sys.exit("Parse error: V-file offsets are not past their payloads (ib=0x%x ibv=0x%x vb=0x%x vbv=0x%x)." % (ib, ib_v, vb, vb_v))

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
