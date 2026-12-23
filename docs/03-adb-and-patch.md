# 03. Get adb, and Magisk-patch init_boot

## Getting adb on the stock firmware

Developer options exist but are cut down. The flow that works:

1. Settings, tap the build number several times to enable Developer options (if the Settings
   app is locked down, use an activity launcher app to open the hidden Developer options and
   Wireless debugging screens).
2. Turn on **USB debugging** and **Wireless debugging**.
3. Wireless debugging uses pairing: open "Pair device with pairing code", then on the PC
   ```sh
   adb pair 192.168.x.x:PAIRPORT   # enter the 6-digit code
   adb connect 192.168.x.x:5555
   ```

Notes specific to this firmware:
- Wireless debugging tends to turn itself off after a reboot, so you re-enable it each time
  until the module (step 05) makes adb root persistent.
- The USB-A port is in host mode while Android is running, so adb over the A-to-A cable does
  not work; use wireless debugging. The A-to-A cable is for FEL flashing only.

## Patch init_boot with Magisk, over adb

Magic-mount is broken on this firmware, so patch with Magisk's own on-device script rather than
a PC tool. From the Magisk APK (it is a zip), take the **armeabi-v7a** binaries and the patch
scripts:

```
lib/armeabi-v7a/libmagiskboot.so   -> magiskboot
lib/armeabi-v7a/libmagiskinit.so   -> magiskinit
lib/armeabi-v7a/libmagisk.so       -> magisk
lib/armeabi-v7a/libinit-ld.so      -> init-ld
assets/boot_patch.sh
assets/util_functions.sh
```

Push them with `init_boot_stock.img` and run the patch on the device:

```sh
adb push magiskboot magiskinit magisk init-ld boot_patch.sh util_functions.sh init_boot_stock.img /data/local/tmp/mgk/
adb shell "cd /data/local/tmp/mgk && chmod 755 magiskboot magiskinit magisk init-ld && \
    KEEPVERITY=true KEEPFORCEENCRYPT=true PATCHVBMETAFLAG=true LEGACYSAR=true \
    sh boot_patch.sh init_boot_stock.img"
adb pull /data/local/tmp/mgk/new-boot.img init_boot_magisk.img
```

A good run prints "Patching ramdisk", adds `init`, `overlay.d/...`, and writes `new-boot.img`.
That pulled file is your Magisk-patched init_boot.

(Running `boot_patch.sh` on the device uses the device's own environment and the correct
armeabi-v7a binaries, so the architecture is always right.)

## Verification-disabled vbmeta

```sh
python scripts/make_vbmeta_disabled.py vbmeta_stock.fex vbmeta_disabled.fex
```
This sets the AVB header flags to 3 (verification + hashtree disabled).
