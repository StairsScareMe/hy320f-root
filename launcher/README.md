# Dareal OS (bonus launcher)

A little treat if you root your projector: **Dareal OS**, a custom home screen built from
scratch for exactly this hardware. It is, objectively and without bias, the superior projector
OS. (We may be slightly biased.)

`dareal-os.apk` here is the prebuilt launcher. The root method in this repo works with any
launcher, but this is the one it was made for.

## What it is

A home screen designed for a projector and a remote, drawn natively so it stays smooth on weak
hardware:

- A black cat in the middle, apps orbiting it in a ring. Left and right spin the ring.
- Pure black background so the projector throws no stray light around your content.
- A built-in **app manager**: open the drop-down under the logo and every app has an on/off
  switch, so you choose what shows in the ring. Scrolls, so a long app list is fine.
- Press up to the cat to see the time in its eyes and the Wi-Fi state above its head; press
  again and it yawns and goes to sleep.
- Holiday hats that come and go on their own (Santa hat in December, and so on).
- Real meows and little UI chimes.
- A settings panel for sleep timers, colors, which meow, and the hat.

## Install it

1. Copy `dareal-os.apk` to the projector and install it (or `adb install dareal-os.apk`).
2. Point the boot module at it: in [`../module/service.sh`](../module/service.sh) the home
   activity is `com.dareal.os/.Home`. Install the module (see the main README) and reboot, and
   Dareal OS comes up as your home screen on every boot.
3. The stock launcher stays installed, so your keystone and projector settings are still one
   trip to the drawer away.

## Notes

- Built for this device's 32-bit (armeabi-v7a), Android 14 target. It is a native launcher, not
  a web view.
- The meow sounds were cut from a personal video. If that matters to you, swap the audio before
  redistributing your own build.
- This is shared as a fun extra, as-is, with no warranty. Have fun with the cat.
