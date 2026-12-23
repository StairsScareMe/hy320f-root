#!/usr/bin/env python3
"""
extract.py - copy a byte range out of a file (used to pull init_boot / vbmeta out of update.img).

Usage:
  python extract.py update.img 0x11585000 0x800000 init_boot_stock.img
  python extract.py update.img 0x85b47400 0x2000   vbmeta_stock.fex
"""
import sys

def main():
    img, off, length, out = sys.argv[1], int(sys.argv[2], 0), int(sys.argv[3], 0), sys.argv[4]
    with open(img, "rb") as f:
        f.seek(off)
        data = f.read(length)
    with open(out, "wb") as g:
        g.write(data)
    print("wrote %s (%d bytes) from 0x%x" % (out, len(data), off))
    print("first 8 bytes:", data[:8])

if __name__ == "__main__":
    main()
