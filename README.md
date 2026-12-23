# Rooting the Magcubic HY320F projector (Allwinner H726 / sun50iw15, Android 14)

A complete, tested method for rooting the Magcubic **HY320F "M" projector** with Magisk,
and for running a custom home-screen launcher that comes up on every boot. It also covers
what to do when things go wrong, because they did, and how we recovered a bricked unit.

This repo shares the **method and the tooling**, not the firmware image. See
["If you need the stock image"](#if-you-need-the-stock-image) below.

> **Read this first.** Flashing a projector can brick it, can wipe your data, and is done
> entirely at your own risk. Enabling root turns off Android's verified boot, which forces a
> **one-time factory wipe** of your apps and settings on the next boot. Nobody here is
> responsible for your device. If you are not comfortable recovering a device over USB, stop now.

> **Do not install system updates.** After you restore stock or root, the firmware keeps
> prompting to update. Taking that update can throw you out of Developer options and may undo
> root. Tap **ignore / decline** every time. In our testing the first update we accepted kicked
> us out of Developer mode; declining it after that was fine. Keep the projector off the update
> prompt (and consider keeping it off Wi-Fi when you are not using it).

---

## Is this for your device?

Everything here is specific to the **Allwinner H726** (codename **sun50iw15**, FEL id
**0x1911**), as shipped in the **Magcubic HY320F** running **Android 14** with a **32-bit**
userspace and kernel. Confirm yours before doing anything:

- In FEL/download mode, a `sunxi-fel` read reports `soc=00001911`.
- Booted, over adb: `getprop ro.product.cpu.abi` prints `armeabi-v7a`, `uname -m` prints `armv7l`, and `ro.product.cpu.abilist` has **no** 64-bit entry.
- The stock launcher package is `com.htc.magcubicos` (branded "MagcubicOS").

If you see `0x1860` / `sun50iw12`, you have an **H713**, which is a different chip. This is
not for you (look at the H713 projects instead).

---

## What you get

- **Magisk root** on the projector.
- A tiny **Magisk module** (`module/`) that launches a home-screen app of your choice on
  every boot, and enables Magisk root over adb so you do not have to fight the UI again.
- The stock launcher (and its keystone / focus / projector settings) stays installed and
  reachable, so you lose nothing.

---

## Why it is not just "flash a prebuilt image"

Two reasons this is more involved than a normal device:

1. **The firmware is one big signed container.** Allwinner ships an `IMAGEWTY` image where
   each partition is followed by a tiny **V-file** holding an `add_sum` checksum (zero-pad
   the payload to a multiple of 4 bytes, then sum every little-endian u32, mod 2^32). Change
   one byte of a partition without fixing its V-file and PhoenixSuit rejects the whole image.
   So you cannot hex-edit stock in place. You **swap whole partition payloads and recompute
   their checksums**. The scripts here do exactly that, for `init_boot` and `vbmeta` only.

2. **The partition offsets are per build.** Do not copy numbers from a guide for a different
   model, or you will write root into the wrong place and brick it (this is how we bricked
   ours the first time, see [Trial and error](#trial-and-error-how-we-bricked-it-and-recovered)).
   `scripts/inspect_img.py` finds the correct offsets in **your** image and proves the
   checksum math against the image's own checksums before you build anything.

---

## Prerequisites

- A **Windows PC** (PhoenixSuit is Windows only).
- **PhoenixSuit V1.19** and its bundled Allwinner USB driver (`Drivers\AW_Driver\usbdrv.inf`).
  Not the usbipd / VirtualBox driver.
- **Google platform-tools** (`adb`).
- **Magisk** APK (get it only from the official github.com/topjohnwu/Magisk releases).
- **Python 3** on the PC.
- A real **USB-A to USB-A data cable** (a charge-only cable will not work). The projector's
  USB-A port is the device/FEL port.
- Your own **stock `update.img`** for the HY320F (see below).

---

## The method

Full step-by-step notes are in [`docs/`](docs). Short version:

1. **Confirm the chip** (above) and get your **stock `update.img`** (see
   ["If you need the stock image"](#if-you-need-the-stock-image)).

2. **Find your offsets and prove the checksum math** (read-only):
   ```sh
   python scripts/inspect_img.py update.img
   ```
   This prints the `init_boot` and `vbmeta` payload offsets, lengths, and V-file offsets, and
   tells you whether `add_sum` reproduces the image's existing checksums. It must say `MATCH`
   for both before you continue. It also prints the exact `build_rooted.py` arguments.

3. **Extract init_boot and vbmeta** (use the offsets from step 2):
   ```sh
   python scripts/extract.py update.img 0x11585000 0x800000 init_boot_stock.img
   python scripts/extract.py update.img 0x85b47400 0x2000   vbmeta_stock.fex
   ```

4. **Patch init_boot with Magisk, over adb (no GUI).** This device has broken magic-mount, so
   you want Magisk's own patch script run on the device. From the Magisk APK, pull the
   `armeabi-v7a` `libmagiskboot.so`, `libmagiskinit.so`, `libmagisk.so`, `libinit-ld.so`
   (rename them to `magiskboot`, `magiskinit`, `magisk`, `init-ld`) plus `assets/boot_patch.sh`
   and `assets/util_functions.sh`, push them and `init_boot_stock.img` to the device, and run:
   ```sh
   adb push <those files> /data/local/tmp/mgk
   adb shell "cd /data/local/tmp/mgk && KEEPVERITY=true KEEPFORCEENCRYPT=true \
       PATCHVBMETAFLAG=true LEGACYSAR=true sh boot_patch.sh init_boot_stock.img"
   adb pull /data/local/tmp/mgk/new-boot.img init_boot_magisk.img
   ```
   (To get adb before you have root, enable Developer options, then Wireless debugging, and
   pair with `adb pair`. See [`docs/03-adb-and-patch.md`](docs/03-adb-and-patch.md).)

5. **Make a verification-disabled vbmeta:**
   ```sh
   python scripts/make_vbmeta_disabled.py vbmeta_stock.fex vbmeta_disabled.fex
   ```

6. **Build the rooted image** (offsets from step 2):
   ```sh
   python scripts/build_rooted.py --stock update.img --out rooted.img \
       --initboot init_boot_magisk.img --vbmeta vbmeta_disabled.fex \
       --ib-off 0x11585000 --ib-len 0x800000 --ib-vfile 0x11d85000 \
       --vb-off 0x85b47400 --vb-len 0x2000   --vb-vfile 0x85b49400
   ```
   It copies stock byte for byte, swaps the two payloads, recomputes the two V-files, and
   verifies the result. Same size as stock.

7. **Flash `rooted.img` with PhoenixSuit over FEL.** Enter FEL (hold the pinhole reset under
   the HDMI port while powering the USB in, the light turns on), load the image, Upgrade,
   choose a flash mode, re-trigger FEL so PhoenixSuit catches it. See
   [`docs/04-flash.md`](docs/04-flash.md). A failed boot drops back to FEL on its own, so you
   are not bricked if a flash goes wrong.

8. **First boot does a one-time factory wipe** (expected: verified boot is now off). Let it
   boot, set it up, then install the Magisk app and finish root. On this firmware `su` is not
   placed in `PATH` (broken magic-mount) and the hidden "Superuser access = Apps and ADB"
   setting is awkward to reach, so use the **module** below to make root usable over adb.

9. **Install the launcher-on-boot module** (`module/`). Point its `service.sh` at your home
   app. It runs as root at boot, launches your app as home, and enables Magisk root over adb.
   See [`docs/05-root-and-launcher.md`](docs/05-root-and-launcher.md).

Our worked example values (HY320F, one specific build) are shown above. **Find your own with
`inspect_img.py`.**

---

## Trial and error (how we bricked it, and recovered)

We did not get this right the first time, and the mistakes are instructive:

- **We flashed a prebuilt image made for a different board.** The HY300 Ultra uses the same
  H726 chip, so a community "rooted" image for it flashed cleanly and the DRAM trained fine,
  but the display and board config did not match the HY320F. It booted to a lamp with no
  picture. The "stock" HY300 Ultra image did the same. **Same SoC is not the same board.**

- **We had no backup of our own firmware.** With slot A overwritten and no HY320F image to
  go back to, the projector was stuck. Lesson, now baked into this repo: build from **your
  own** stock image and keep it.

- **How we recovered.** The HY320F has a vendor **USB-stick update** path: a FAT32 stick with
  an `update/` folder containing `update.img` and `auto_update.txt` (`auto_update.txt` holds
  `sunxi_flash write update/update.img firmware`). Hold power with the stick inserted, the
  light goes red to blue, a progress bar runs, it reboots. That, plus the correct stock image,
  brought it back. PhoenixSuit over FEL with the correct stock image also works.

- **Keep your Windows setup sane.** Windows 11 **Memory Integrity (HVCI)** blocks the old
  Allwinner USB driver from loading. Turn it off, reboot, flash, turn it back on.

The short version: confirm the chip, build from your own image, keep that image, and FEL plus
the USB-stick path mean a non-booting unit is recoverable, not dead.

---

## Recovery / unbrick

If a flash leaves it not booting:

- It auto-enters **FEL**; re-flash your **stock** `update.img` with PhoenixSuit the same way.
- Or use the **USB-stick update** path described above.

Your per-unit reserve partition (calibration, DRM keys, MAC) is skipped by Allwinner flashing,
so it survives a reflash.

---

## If you need the stock image

The HY320F stock `update.img` is **not redistributed here**, on purpose:

- It is Magcubic's firmware, not ours to hand out.
- The stock image reportedly carries **BadBox-class malware**, so passing it around would
  spread that.

Ways to get it legitimately:

- Ask **Magcubic support** for your model's firmware (they provided ours, as a Google Drive
  link, after we described the problem).
- Back up your own unit **before** you modify anything, if you still can.

If you are stuck and have confirmed you own an HY320F, open an issue and we can talk through
options. No image will be posted publicly.

---

## Repo layout

```
scripts/
  inspect_img.py          find offsets + prove the add_sum checksum math (read-only)
  extract.py              copy a byte range out of update.img (pull init_boot / vbmeta)
  make_vbmeta_disabled.py set the AVB "verification disabled" flag on a vbmeta
  build_rooted.py         build the minimal-diff rooted IMAGEWTY, recompute V-files
module/
  module.prop             the launcher-on-boot Magisk module
  service.sh              launches your home app on boot + enables adb root
  post-fs-data.sh         (kept minimal)
docs/                     step-by-step detail and troubleshooting
launcher/                 bonus: the Dareal OS custom home-screen launcher (apk + notes)
```

---

## Bonus: Dareal OS launcher

If you want a home screen that makes the root worthwhile, [`launcher/`](launcher) has **Dareal
OS**, a custom launcher built for this projector: a black cat with your apps orbiting it, a
built-in app show/hide manager, holiday hats, and meows. It is the superior projector OS, and we
will not be taking questions. Install the apk, point the boot module at it, and it comes up on
every boot. See [`launcher/README.md`](launcher/README.md).

## Credits and references

- The community H726 root research and the `add_sum` / checksum insight (hoangphi01's XDA
  HY300 Ultra guide and repo).
- The josb25 `hy320f-linux` project, which documents the HY320F partitions and recovery.
- Magisk by topjohnwu.

Thanks to all of the above. Mistakes in this write-up are ours.

Built with help from Claude (Anthropic's AI assistant). The hands-on flashing, testing on real
hardware, and the decisions along the way were done by the device owner.

## License

MIT (see `LICENSE`). The firmware, Magisk, and any vendor files are not covered by this
license and are not included here.
