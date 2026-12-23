# 04. Flash the rooted image with PhoenixSuit over FEL

## Build the image first

```sh
python scripts/build_rooted.py --stock update.img --out rooted.img \
    --initboot init_boot_magisk.img --vbmeta vbmeta_disabled.fex \
    --ib-off 0x11585000 --ib-len 0x800000 --ib-vfile 0x11d85000 \
    --vb-off 0x85b47400 --vb-len 0x2000   --vb-vfile 0x85b49400
```

Use your own offsets from `inspect_img.py`. The script refuses to run if the stock offsets do
not point at `ANDROID!` / `AVB0`, which protects you from wrong-model numbers.

## Windows prep

- **Turn off Memory Integrity (Core isolation) and reboot.** Windows 11 HVCI blocks the old
  Allwinner USB driver from loading. Turn it back on after you are done.
- Install the Allwinner driver from PhoenixSuit's `Drivers\AW_Driver`, or let Windows bind it
  when the FEL device appears. Success looks like a device named `USB Device(VID_1f3a_PID_efe8)`
  with no error in Device Manager.

## Flash

1. Open **PhoenixSuit V1.19**, Firmware/Image tab, select `rooted.img`.
2. Put the projector in **FEL**: with the A-to-A data cable to the PC, hold the pinhole reset
   under the HDMI port while it powers on; a light comes on.
3. Click **Upgrade**. Choose a flash mode:
   - **Keep data** keeps user data (but the first boot wipes it anyway because verified boot is
     now off, so this is moot the first time).
   - **Wipe part** wipes user data, keeps the protected reserve partition.
   Either is fine; the reserve/calibration partition is skipped regardless.
4. Re-trigger FEL (replug) so PhoenixSuit catches the device at enumeration, and it flashes.
   Wait for **"Firmware upload successful."** Do not unplug mid-flash.
5. Unplug, power on normally. First boot is slow and does a one-time factory wipe.

If anything goes wrong, a non-booting unit drops back to FEL on its own. Reflash your **stock**
`update.img` the same way to recover, or use the USB-stick update path.

## After flashing: refuse OTA updates

Once it is back up (stock or rooted), the firmware keeps prompting for a system update. **Tap
ignore / decline every time.** An accepted update can throw you out of Developer options and may
undo root. Keeping the projector off Wi-Fi when you are not using it avoids the prompt.
