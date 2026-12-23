# 05. Finish root, and launch a custom home screen on boot

After the rooted image boots, `magiskd` is already running as root, but two things are awkward
on this firmware, so a small Magisk module handles them cleanly.

## The two gotchas

1. **No `su` in PATH.** Magic-mount is broken here, so Magisk does not place `su` at
   `/system/bin/su`. You can still call the `magisk` binary directly (push the armeabi-v7a
   `libmagisk.so` as `/data/local/tmp/magisk`, then `magisk su ...`), but see the next point.

2. **Root over adb is denied by default,** and the "Superuser access = Apps and ADB" setting is
   not exposed in this build's Magisk settings. The daemon answers `magisk --path` but refuses
   `magisk su` with "access denied". You cannot change `root_access` from a non-root shell
   (chicken and egg).

Both are solved by a module, because module scripts run **as root** at boot regardless of
magic-mount.

## The module

See [`../module`](../module). It has:

- `module.prop` : module metadata.
- `service.sh` : runs after boot (late_start). It:
  - sets Magisk `root_access` to 3 (Apps and ADB) and grants the shell (uid 2000) a policy, so
    adb root works from then on;
  - sets your app as the home activity and launches it, so it comes up on boot.
- `post-fs-data.sh` : kept minimal (package manager is not up that early, so the real work is in
  `service.sh`).

Edit `service.sh` to point at your launcher package and its home activity, for example
`com.example.launcher/.Home`.

### Install the module

Install it in the Magisk app (Modules, then install from storage, pick the zip), then reboot.
If the UI is hard to drive with a remote, you can drive the Magisk app's file picker over adb
with `adb shell input tap X Y` plus `adb exec-out screencap` to see the screen.

After the reboot:
- Your app launches as home automatically.
- `adb` root works: `magisk su -c id` returns `uid=0`.

## Keeping the stock launcher

Do **not** disable `com.htc.magcubicos` to force an "instant" boot. That package also hosts the
Wi-Fi, Bluetooth, keystone, focus, and projector settings, and disabling its launcher component
removes it from the app list too. Keep it enabled and reach it from your launcher. The trade is
a brief flash of the stock screen at boot before your app takes over. If you truly want no
flash, the clean path is to add the specific keystone/focus/projection activities into your own
launcher first, then disable only the stock home component. That is a separate project.

## Removing BadBox bloat (optional)

The stock firmware is a white-label build flagged for BadBox-class behavior. With root you can
neutralize the parts that run. Research the specific package names for your build before removing
anything, and prefer reversible `pm uninstall --user 0` over hard removal. Do not remove the
keystone/autofocus service or the casting apps.
