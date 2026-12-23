# 02. Extract partitions and understand the checksums

## The IMAGEWTY container

The stock `update.img` is an Allwinner `IMAGEWTY` container: a header, a file table of
1024-byte entries, then the partition payloads. Each flashable partition is followed by a tiny
**V-file** (for example `Vinit_boot.fex`) that holds a single `add_sum` checksum.

**add_sum**: zero-pad the payload to a multiple of 4 bytes, then add every little-endian u32,
modulo 2^32. The result is stored little-endian in the V-file, followed by zero padding.

If a payload no longer matches its V-file, PhoenixSuit refuses the whole image. So the trick is
to overwrite a payload and then rewrite its V-file, rather than editing stock in place.

## Find your offsets (and prove the math)

```sh
python scripts/inspect_img.py update.img
```

It locates the `init_boot` and `vbmeta` payloads by reading the file table and confirming the
`ANDROID!` / `AVB0` magic at each candidate offset, derives each V-file offset, and then
computes `add_sum` over the stock payloads and compares to the stored checksums. You must see
`MATCH` for both. That proves the algorithm is correct for your image, so the V-files you
recompute later will be accepted.

It prints the exact offsets to pass to `build_rooted.py`.

### Worked example (one HY320F build)

```
init_boot  payload @ 0x11585000 len 0x800000  V-file @ 0x11d85000   add_sum MATCH
vbmeta     payload @ 0x85b47400 len 0x2000    V-file @ 0x85b49400   add_sum MATCH
```

Yours may differ. Use what `inspect_img.py` prints for your image.

## Pull the two partitions out

```sh
python scripts/extract.py update.img 0x11585000 0x800000 init_boot_stock.img
python scripts/extract.py update.img 0x85b47400 0x2000   vbmeta_stock.fex
```

`init_boot_stock.img` should start with `ANDROID!`; `vbmeta_stock.fex` with `AVB0`.

On Android 13+, `init_boot` is a ramdisk-only boot image (no kernel), which is where Magisk
installs. `vbmeta` carries the verified-boot flags.
