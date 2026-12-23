# 06. Troubleshooting

**PhoenixSuit rejects the image ("firmware file is valid" / corrupted).**
A V-file checksum does not match its payload, or an offset is wrong. Re-run `inspect_img.py`
(it must say MATCH for both), and make sure the `build_rooted.py` offsets are from YOUR image.

**The Allwinner driver will not load (Device Manager shows an error on the FEL device).**
Windows 11 Memory Integrity (HVCI) is blocking the unsigned driver. Turn off Core isolation,
reboot, load the driver, flash, then turn it back on.

**The PC does not see the projector in FEL.**
Use a real USB-A to USB-A **data** cable, not charge-only. Confirm the device shows as USB
VID 1F3A PID EFE8. If you previously bound it into WSL with usbipd, unbind it so Windows handles
it.

**It flashed, but boots to a lamp with no picture.**
Almost always a wrong-board image (for example an HY300 Ultra image on an HY320F). Reflash your
correct stock image. Same SoC is not the same board.

**First boot wiped my apps.**
Expected, once. Disabling verified boot for root forces a one-time factory reset on first boot.
Later reboots do not wipe.

**`adb connect` says "failed to connect" though the port is open.**
The adb daemon may be in TLS pairing mode. Pair first with `adb pair host:pairport code`
(from Wireless debugging, "Pair device with pairing code"), then `adb connect host:5555`.

**Wireless debugging keeps turning off after a reboot.**
Known on this firmware. Re-enable it each time until the module makes adb root persistent; after
that you rarely need it.

**`magisk su` says "access denied".**
Root over adb is off (`root_access` not "Apps and ADB"), and that toggle is hidden in this
build. Use the module, whose `service.sh` sets `root_access=3` as root at boot.

**The projector keeps asking to update, and an update broke things.**
After restoring stock or rooting, the firmware prompts for a system (OTA) update. Taking it can
throw you out of Developer options and may undo root. Tap **ignore / decline** every time. If
you already took an update and lost Developer options or root, you can reflash (stock to recover,
or the rooted image to get root back). Keeping the projector off Wi-Fi when you are not using it
avoids the prompt entirely.

**I need to start over / recover.**
FEL is in mask ROM and cannot be erased, so you can always reflash your stock `update.img` with
PhoenixSuit, or use the USB-stick update path (FAT32 stick, `update/` folder with `update.img`
and `auto_update.txt` containing `sunxi_flash write update/update.img firmware`, insert, hold
power, red to blue, wait, it reboots).
