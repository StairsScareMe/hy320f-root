# 01. Identify your device

Do not skip this. Flashing an image built for the wrong chip or the wrong board is the single
easiest way to brick the projector.

## Confirm the SoC is H726 (sun50iw15)

### From FEL (download) mode
Put the projector in FEL (hold the recessed reset pinhole under the HDMI port while you power
the USB in; a light comes on). A `sunxi-fel` version read should report:

```
soc=00001911
```

`0x1911` is the Allwinner H726 (sun50iw15). If you instead see `0x1860` (sun50iw12) you have an
**H713**, and nothing in this repo applies to you.

### From a booted system over adb
```sh
adb shell getprop ro.product.cpu.abi        # armeabi-v7a
adb shell getprop ro.product.cpu.abilist    # armeabi-v7a,armeabi   (no 64-bit entry)
adb shell uname -m                          # armv7l
adb shell getprop ro.build.version.release  # 14
```

This unit is a genuinely **32-bit** Android 14 build. That matters later: you must use the
**armeabi-v7a** Magisk binaries, not arm64.

## Confirm the stock launcher

The stock launcher package is `com.htc.magcubicos` (branded "MagcubicOS"). It also hosts the
Wi-Fi, Bluetooth, and some projector/keystone screens, which is why you should not delete or
fully disable it.

## A note on "same SoC, different board"

The HY300 Ultra, HY300 Pro, HY450, L018, and others also use H726. Their images may flash and
even train DRAM on your HY320F, but the display and board configuration differ, so they boot to
a lamp with no picture. Build from your **own** HY320F stock image only.
