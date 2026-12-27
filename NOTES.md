# iOS 26 on Galaxy A71 (SM-A715F)

## 2026-11-20 — repo made public (Actions minutes)

- Observed on github.com/settings/billing: GitHub Free, included Actions compute $12.00 / $12.00 used in November,
  all of it by private `ios26-a71`; `ios-a71` (public) $58.91 fully discounted. Reset in 11 days (2026-12-01).
- User request: `ssttnd/ios26-a71` made **public** (API confirms `visibility=public`) so CI is free again.
- Known in history: `a618_gmu.bin` (Qualcomm firmware, 32 KB), added `9b05f9c`, removed in `55c5ede`. User chose
  to publish without rewriting history. Actions logs are now public too: keep secrets and serials out of them.

## 2026-11-19 — donor located

- The iOS 16 checkout for this port starts at `ff6e898`. Its handoff is in
  `docs/ios16-notes.md`. The sibling `ios-a71` contains the A71 shim, stock DTB
  and recovery backups. TWRP ADB confirmed `a71` and a 64 MiB `boot` partition.
  Before the first test, saved the current partition to the ignored
  `backup/ios26-first-boot/boot.img` and matched SHA-256 to on-device readback
  (`5ca7519303163fdc81b25c4db3b1ef38599d7add5c44d84f6c5b2514afdd5793`).
- DC28088 reported iOS 26.6.2 (23G90, iPhone12,1) reaching the home screen on
  Redmi Note 10 Pro (`sweet`, SM7150). Donor `4ff9b8e` documents the home-screen
  boot `26r8` and the HFS RAM disk boot `26g` that reached PID 1. Both used
  donor Actions run `43444092685`, which GitHub reports succeeded at `7efa2c8`.
  The kernel uses Bergamota `37a7a7a` on XNU `12377.121.6`.
- Start with the HFS RAM disk diagnostic and the A71 memory map. It can test
  XNU and PID 1 independently of the existing system on `userdata`. The Redmi
  report used eight cores and needed `sweetearlyfb=1` for the framebuffer log.
  Use Samsung-specific touch and USB code before enabling those peripherals.

## 2026-11-19 — first A71 test image

- `a7615dd` is on the separate private remote `ssttnd/ios26-a71`. Actions
  `44545515578` built and verified the 16 MiB HFSX diagnostic RAM disk
  (`d4de664d61f3548a946be84798a666285448d5f6eaf94f2f8276725ce54b52f6`).
  The XNU job was running when the first test image was built.
- `build/a71-xnu26-smoke.img` is 38,494,208 bytes. It carries the verified
  donor kernel from `43444092685`, HFSX RAM disk, and the exact shim and stock
  DTB extracted from the A71's saved `boot`. XNU entry `0xfffffe00075c6488`,
  zero chained fixups, diagnostic volume at physical `0x1029b4000`.
- TWRP wrote only `boot` and verified the 38,494,208-byte readback against
  `48002e40afb98066618910b310098640d7420b119d2ec0b7bfd36d4ad0f789e7`.
  Requested normal reboot. Awaiting the physical display result. This image
  uses `rd=md0` with UFS logging disabled and has no iOS root filesystem.

## 2026-11-19 — early panic diagnosed and second image flashed

- Owner's photo shows `SWEET EARLY 20: kprintf startup complete`, then an early
  panic. Kernel symbols put PC `0xfffffe0007d6e784` at `bzero+0x44` (`DC ZVA,
  X3`) and LR `0xfffffe0007c919bc` at `PE_create_console+0x130`. ESR
  `0x96000061` is an alignment fault on a store to `0xfffffe000ce00040` while
  clearing the legacy 1 MiB `/pram` panic region.
- Removed `/pram` and `embedded-panic-log-size` from the 12377 ADT, matching
  the donor. The second image `build/a71-xnu26-smoke-v2.img` uses the same
  kernel, shim, DTB and RAM disk. TWRP readback verified
  `b1c177217f6dbb6f3c51d45ca0fc5d623f8f48fb4ed9ff0a1d25d2d8aea31a13`.
  Owner photo confirms this boot reached PID 1. Kernel trace shows
  `launchd[1/... u0] open(5) e=2 "/dev/console"`, followed by framebuffer
  stats through 160 s uptime. The diagnostic HFSX mounted and its executable
  ran. The first RAM disk omitted the `/dev` mountpoint, so the diagnostic
  could not print. The revised builder includes `/dev` and its PID 1 sleeps
  even when opening the console fails.
- Apple's N104AP tree was extracted from the iOS 26.6.2 IPSW with its ZIP CRC
  verified. Generated the full iPhone 11 identity ADT with Samsung A71
  addresses. Full iOS root preparation and installation remain pending.
- Restored all 64 MiB of the original `boot` and matched the complete
  readback to `5ca7519303163fdc81b25c4db3b1ef38599d7add5c44d84f6c5b2514afdd5793`.
  Owner confirmed iOS 16 booted. `userdata` was untouched.

## A71 hardware port

- `b058eab` adds `2000-a71-sec-ts-touch.patch` with the Samsung power,
  reset, ID probe and event handling to the 12377 driver. It reuses the
  XNU 12377 HID event queue and GPIO I2C paths, selects Samsung via
  `samsung,a71`, and is opt-in during bring-up. Its diff applies to the
  staged donor source. Actions `44550850053` on `codex/a71-touch-build`
  builds it at `66ae7b1` and regenerates the diagnostic RAM disk with `/dev`.
  Compilation and device validation are pending.

## Full iOS 26.6.2 root preparation

- iPhone12,1 IPSW `23G90` downloaded from Apple. Its SHA-256 matched the CDN
  header (`02d1f0774bac11889483d372b0ecc094ad53681aa85beed9fd56634197effab3`).
- Root build runs in a headless Ubuntu 24.04 VM under QEMU/WHPX launched from
  the Windows workspace, without WSL. `research/root-vm/build-ios26-root.log`
  holds its progress. Bergamota `37a7a7a` Renegade, apfs-fuse `66b86bd`,
  ipsw `3.1.749`, berga-tools v3. Raw 24 GiB HFSX, with jailbreak and
  Bergamota renderer payload disabled. This root has not yet booted.
- Owner authorized replacing `userdata` only after a verified backup.
  A71 is in TWRP. Backup of the entire 117,732,929,536-byte partition is
  underway in `backup/ios16-before-ios26-userdata/`, with separately verified
  1 GiB chunks and a manifest on completion. The existing HFSX filesystem
  is 16 GiB by its volume header. Full iOS 26 image has not been written.

## Ready for first full iOS 26 boot

- The private A71 Actions run `44545515578` succeeded at `a7615dd`, including
  the XNU 12377 kernel (`b5c5424644f056908b880a723a8d54bd1cc98bfde5c0a5fccdea50c361bb76e8`,
  downloaded and hash checked) and its initial RAM disk. The updated RAM disk job
  (with `/dev`) also passed in `44550850053`. Its A71 SEC_TS kernel job is
  passed as well. The touch kernel artifact is `14546595630`.
- `build/ios26-root-a71-23G90.img` is the verified 24 GiB raw HFSX root.
  SHA-256 `54f7898e050730a21073b98a6af79769592d092dce4a6ffa60b1ffd60d7a59f3`.
  HFS fsck passed, boot-task paths and shared-cache signatures passed, and
  Windows read the expected `26.6.2` / `23G90` from SystemVersion.plist.
  The two redundant working copies (Apple IPSW download and the temporary
  VM disk) were removed after their respective outputs were verified.
- `build/a71-ios26-full-cpu.img` (21,721,088 bytes) boots `rd=ufsroot0`.
  SHA-256 `3f2b27496fbda3cdb49130a5f37e5edc370a4dcd3dbb39a74bd6dafd43e11727`.
  It uses the same donor kernel that reached diagnostic PID 1 on A71,
  verified Samsung shim/DTB, and the N104AP product ADT. Touch, GPU and USB
  are disabled for this first full boot.

## Verified iOS 16 backup, first install started

- The 110-chunk backup from TWRP passed SHA-256 checks against all
  117,732,929,536 bytes of `userdata`. Nonzero chunks are stored as 9,022,081,211
  compressed bytes in `backup/ios16-before-ios26-userdata/`. The adjacent
  `userdata-verified.json` describes all offsets, including zero ranges, and
  has a separate SHA-256 file. Rechecked the first GiB against the attached
  phone and confirmed the restored iOS 16 `boot` hash before starting.
- `tools/a71-write-root.py --gzip` keeps per-chunk and whole-image readbacks
  while compressing the USB transfer. Verified the compressed stream against
  a checksum in TWRP without writing partitions before starting the real
  write. Install log is `logs/ios26-first-userdata-write.log` (gitignored).
- The full root write completed in TWRP. Nineteen chunks were written on the
  first attempt and five matched already. The entire 24 GiB readback matched
  SHA-256 `54f7898e050730a21073b98a6af79769592d092dce4a6ffa60b1ffd60d7a59f3`.
- Flashed the full CPU-only boot image, verified the 21,721,088-byte readback
  against `3f2b27496fbda3cdb49130a5f37e5edc370a4dcd3dbb39a74bd6dafd43e11727`,
  and requested a system reboot.
- Owner confirmed the full iOS 26.6.2 boot reached the lock screen. The owner
  saw red clock digits on a black background. This image had touch disabled.
  A long power-button hold turned the display off. Next test the A71 SEC_TS
  build by replacing only `boot`.
- TWRP log `logs/ios26-full-cpu-first.txt` (flush 27, 709,127 bytes) confirms
  Darwin 25.5.0, 8/8 cores, HFS mounted on `ufsroot0`, and execution of
  `launchd`, `SpringBoard`, and `backboardd`. No `panic(cpu` line.

## Samsung touch image

- Actions `44550850053` succeeded. The verified kernel SHA-256 was
  `69cf90672f532a08602e1ee99d6b064ef7b8ed2fb70da778ed0f983eaa690a57`.
- `build/a71-ios26-touch.img` enables `sweettouch=1 sweettouchdelay=3`.
  TWRP wrote only `boot` and verified the 21,737,472-byte readback against
  `bce68159404842a28022d858c8112ac44081ffea94802b1c1c0e0aeb345660ae`.
  Requested normal reboot. Owner confirmed the system started, swipe-up
  unlocked the phone, and Settings opened. The phone is on iOS 26.6.2 with
  this image. GPU acceleration, radio, audio and USB remain outside the
  verified result. The first CPU-only boot showed a black wallpaper.

## 2026-11-19 — first CPU renderer abort

- Owner reported a SpringBoard reload. The TWRP log
  `logs/ios26-touch-springboard.txt` (flush 19, 701,826 bytes) confirms the
  Samsung S6SY771 driver attached. `backboardd[64]` aborted with signal 6 on
  `push_surface`, `ogl-context.cpp:1186` (`found != slist->end()`). The log
  shows both backboardd and SpringBoard executing again. No kernel panic or
  separate SpringBoard crash was recorded for this event.
- DC28088's iOS 26 log records the same assertion on the Bergamota-only
  Redmi kernel with CPU rendering (boot 26c8b). The Metal path avoids this
  renderer on Redmi. A71 Adreno 618/Metal has not been brought up on iOS 26.
- After a normal reboot from TWRP without changing `boot`, the owner
  reported that Settings opens and immediately freezes. There is no log
  for this separate event yet. Whether it is the same compositor abort
  remains unverified.

## 2026-11-19 — button test and Metal preparation

- `logs/ios26-settings-freeze.txt` (flush 48, 1,417,276 bytes) captured the
  second boot. `Preferences` started and framebuffer swaps continued. No
  `CRASH Preferences`, `CRASH backboardd`, `CRASH SpringBoard`, or panic
  appears in the recovered ring. The reported Settings stall is unexplained.
- The touch image had `sweetkeys=0`. `build/a71-ios26-keys.img` uses the
  same verified touch kernel with `sweetkeys=1`. After owner authorization,
  TWRP verified its `boot` readback SHA-256
  `1ae8e60bbd90139821c2d872ac4eef63980bae8452fecf630fedd3a975d38638`.
  Announced and requested reboot. Button behavior is pending confirmation.
- Commit `2f36327` builds an optional Adreno kernel using DC28088 `4ff9b8e`
  through patch 2011 on the same Bergamota base. The Redmi touch diff is
  omitted in favor of A71 SEC_TS. Patch 2100 ports the A71 raw package
  installer and requires both `samsung,a71` and `sweetpayload=1`. Local
  patch checks passed. Actions run `44560785792` is building it.
- Donor Metal build 36, CI `44101448882` at `19236822`, passed its bundle
  hash manifest check. Package `build/a71-ios26-metal36.payload` has 11 entries,
  8,966,144 bytes, SHA-256
  `51c0a91d059d384f4d60483015fdfb9f673c78865222735213995c059fd9debe`.
  It installs `SweetMetal2.bundle` and `FD_MESA_DEBUG=sysmem`. Neither is
  in the original iOS 26 root. The package has not been written. A71 GMU,
  SQE and signed ZAP files were checked by the ADT packer offline.

## 2026-11-19 21:10 — keys confirmed; handoff to a new agent; next: Adreno + Metal

- Owner: `build/a71-ios26-keys.img` (sweetkeys=1) boots, slowly (long Apple logo); power and volume
  buttons work. Boot time not measured, no log of that boot pulled yet. The second agent was stopped.
- Goal set by the owner: everything that worked on the iOS 16 port works on iOS 26. Reference for the A71
  side: `ios-a71` patches 0184-0229 (touch, USB ACM, RTC, payload, battery/charge, panel and brightness,
  torch, PSCI halt, PMEM, Wi-Fi SMMU and link events, ADSP/SMMU audio, GPU 700 MHz, LLCC, swap wait).
  Donor for the SoC side: DC28088 NOTES (iOS 26 on sweet: GPU, Metal builds to 36, wallpaper, Control
  Centre via MobileGestalt arm64e override, Bluetooth, sound; Wi-Fi blocked on wlan_pd UNINIT).
- Found in the donor NOTES (2026-11-17 08:20 IST): `serial=3` starts `serial_keyboard_poll` at kernel
  priority 95 and it spins a whole core (cyclic gPESF list); their fix was `serial=1` and patch 2008.
  `tools/a71-pack-ios26.py` now uses `serial=1` (guess: part of the slow boot here; not measured).
- Plan: (1) Adreno kernel CI 44560785792 (2000-2011 + 2100) + touch + keys + A71 GPU firmware +
  `--metal --payload` with `build/a71-ios26-metal36.payload`; (2) USB console (0187 port); (3) Wi-Fi;
  (4) audio; (5) battery, brightness, torch, RTC; (6) sweetdbg and the launchd/lockdownd fixes.

## 2026-11-19 21:25 — first Metal image flashed (metal-a)

- Kernel: Actions `44560785792` (2f36327) succeeded in 19 min; kernel SHA-256
  `96a56929a53fca541266534439c70da324025bad237bf0ff77c85327e2cd4a3d` (matches its SHA256SUMS), in
  `research/ci-44560785792/` (ignored). Has SEC_TS, keys, GPUCC audit v2, Metal plugin, payload, donor 2000 cpufreq.
- `logs/ios26-keys-boot.txt` (keys image boot, 859,728 bytes): `SWEET KEYS` key events, no panic; daemons
  gamepolicyd, liveactivitiesd, nehelper killed with sig 9. Why that boot was slow was not measured.
- `build/a71-ios26-metal-a.img` = that kernel + `--touch --keys --adreno-firmware <ios-a71 research/a71-firmware>
  --metal --payload --cpufreq`, `serial=1`; cmdline 503 bytes. TWRP: package `build/a71-ios26-metal36.payload`
  VERIFY OK `51c0a91d...`, then boot VERIFY OK `4f6bf224cf650e047cfc6c2e7e7ada3a5f4421964f870fff5f0032e3c4b5cea4`,
  reboot requested. Fallback: `build/a71-ios26-keys.img` (1ae8e60b...). Result pending.
- Not in this image: sweetm2restart (iOS 16 0200; SpringBoard restart when the GPU comes up) and A71 battery,
  brightness, USB, Wi-Fi, audio.

## 2026-11-19 21:40 — metal-a result, GPU firmware fix, metal-b flashed, combined kernel building

- metal-a (owner): a little smoother, Metal not active, Settings froze again. TWRP log `logs/ios26-metal-a.txt`:
  cpufreq A55 1804.8 MHz, A76 2208 MHz (was 300), L3 1459.2; 8/8 CPUs; payload 11/11; GMU and HFI up, then
  `CP firmware properties errno=22 SQE=32304 MDT=6860 ZAP=1968` and `rendering unavailable`: donor sizes are
  Redmi's. Also SiriAUSP/MauiAUSP/MacinTalkAUSP/KonaSynthesizer abort (sig 6) in a loop (donor saw the same).
- Kernel CI `44565383497` (ed4492b: 2100-2107 = payload, USB ACM 2101, A71 GPU firmware facts 2102 = iOS 16
  0190, 0202, 0216, 0218, 0220, 0222) succeeded; kernel `7e4eeae2...b943`, series hashes match the repo.
- `build/a71-ios26-metal-b.img` = that kernel + touch, keys, A71 GPU firmware, `--metal --payload --cpufreq --usb`
  (sweetusb=3); package `build/a71-ios26-noausp.payload` (moves the four speech synthesizer .appex from
  /System/Library/ExtensionKit/Extensions to /private/var/local/disabled-appex; reversible) VERIFY OK `9d057494...`,
  boot VERIFY OK `95561ac06e89dcd34f5531175c0b04cdc65141e92584cb4d85dfd49a55a13884`. USB log recording to
  `logs/usb-ios26-metal-b.txt`. Result pending.
- Combined kernel CI `44568269777` (fc3b49e) building: 2108-2115 hand ports (battery, power off, charger, torch,
  pmem injection, privileges, Wi-Fi/ADSP, command-mode brightness). Series checked with git apply in order on the
  staged tree (scratch copy of research/xnu-12377); not compiled before this run.
- Resolution: iOS draws 828x1792 (iPhone 11 @2x) scaled to 1080x2400 (`presented as 828x1792, scale 1`). Plan
  after Metal works: canvas 1242x2688 + MobileGestalt scale 3 (same 414x896 points), ADT and MG only.

## 2026-11-19 21:45 — metal-b: Metal runs; USB log works; package mv missing

- USB ACM works on iOS 26: Windows `USB Serial Device (COM7)`, `logs/usb-ios26-metal-b.txt` (tools/a71-usblog.py).
- Observed in it: `CP firmware properties errno=0 SQE=32304 MDT=6860 ZAP=1968` (2102 works), `NativeAdreno ABI + Metal
  discovery published on live A618 context`, `restarted backboardd for Metal discovery`; then backboardd renders through
  SweetNativeMetal (5 s window: 58 commands, 3287 draws, transport submits 90, failures 0). SpringBoard exec once after
  the restart; no SpringBoard/backboardd CRASH after it. Owner saw SpringBoard go down once ("crashed at once") and
  "no Metal": guess = the planned backboardd restart at GPU publish (sweetm2restart default 1; 2 is in 2109).
- FB stats right after: copy mode, swaps 10.9/s, copy_us ~10.6 ms per frame (CPU copy to the panel).
- Package: `op 5 ... KonaSynthesizer.appex -> 22`, `finished 3/7`: no SP_MOVE in 2100 -> xnu 2116 (0196 installer part).
  Combined run 44568269777 cancelled; rerun `44568994432` (978c888 = 2101-2116).
- Owner photo before this boot (first boot after the TWRP flash): shim blue screen `PANIC SYNC`, STAGE loader,
  ESR 0x96000000, ELR 0x801EA5A0, FAR 0x6C207369C1952320, X30 0x3030454646464646 (ASCII "00EFFFFF"); reset, next boot
  fine. Cause unknown (guess: a pointer read from stale RAM in the first stage; ELR is outside the 180 KiB shim image).

## 2026-11-19 21:50 — metal-c with jetsam limits off and the Control Center fix (old kernel)

- Owner on metal-b: Metal visible (dock outline = Liquid Glass), Settings hangs, Control Center blur but no
  modules. USB log: many `sig 9` jetsam kills (`ns 1 code 0x7`): lsd, linkd, donotdisturbd, deviceaccessd ...
  Guess: Settings waits on a killed lsd. Donor fix `sweetjetsamlimits=0` (2006, in the Adreno kernel) now on
  every Adreno image.
- Read from the phone in TWRP with the new `tools/a71-hfs-get.py` (raw reads, no mount; files in research/mg,
  ignored: the MobileGestalt cache holds device identifiers): MobileGestalt cache 9678 bytes, CacheExtra had
  neither `li+w2foswFu0srn5UxdOug` (arm64e) nor `jdLgKT+0BZmGrzd9J0cuPA` (camera-flash); ControlsIconState.plist
  289 bytes, empty layout (as the donor had).
- `build/a71-ios26-cc-old.payload` (15 entries, `f04f4994...`): originals to /var/local/mg-backup and
  /var/local/cc-backup, MobileGestalt cache with both keys true (mode 0666), rm of ControlsIconState.plist and
  ControlsMigrationSettings.plist (this kernel has no package mv). `build/a71-ios26-metal-c.img` = metal-b +
  sweetjetsamlimits=0, boot VERIFY OK `40ccca6a...`. Result pending.
- RTC offset read in TWRP: 1778420636 s (rtc0 since_epoch 16686302), for --rtcoff with the 2108 kernel.
- Prepared for the combined kernel: `build/a71-ios26-cc.payload` (20 entries: the same with mv, plus the four
  speech synthesizers moved).

## 2026-11-19 22:05 — metal-c result; combined kernel built; all-a flashed

- metal-c first boot: early kernel panic photo `assertion failed: strlen(name) <= (sizeof(new_list->el_name) - 1)`
  (subr_eventhandler.c:125, assfail in uipc_socket.c:8260), during the cpufreq prints; nothing reached the UFS log
  or USB. Same kernel as metal-b; the only new arg (sweetjetsamlimits=0) sets one flag. Rebooted from TWRP without
  changes: booted. Guess: random memory corruption, like the shim blue screen before metal-b (both first boots right
  after a TWRP flash). Not explained.
- metal-c second boot (owner): Control Center has its modules (MobileGestalt arm64e/camera-flash override works);
  no `sig 9` jetsam kills in `logs/usb-ios26-metal-c.txt` (154 in the metal-b boot, incl. lsd x5); Settings still
  hangs. Preferences logs nothing; fairplayd.H2 respawns in a loop (as on iOS 16, where removing its launchd job
  unblocked the FairPlay clients).
- Phone `/System/Library/xpc/launchd.plist` read in TWRP: identical to the image (692 jobs). Package
  `build/a71-ios26-fp.payload` (`c9c54edd...`): original to /var/local/apple-orig/launchd.plist, plist without
  com.apple.fairplayd.H2 (691 jobs), the four speech synthesizers moved (needs 2116). Takes effect at the second boot.
- Combined kernel CI `44568994432` (978c888, 2100-2116) succeeded at the first build; kernel `539bc512...`.
- `build/a71-ios26-all-a.img`: that kernel + touch, keys, GPU firmware, metal, payload, cpufreq, usb,
  rtcoff 1778420636; packer added sweetbattery=2, sweetm2restart=2, DCS brightness on, sweetcharge default;
  cmdline 533 bytes. Package VERIFY OK, boot VERIFY OK `3bc04ed8a20a0a5929d1cf8b7e0562dada9b8e03d04cd06ec96e1b9ecad0f14b`.
  Fallback: metal-c (`40ccca6a...`).

## 2026-11-19 22:20 — all-a results; MobileGestalt override protected; wallpaper; all-b flashed

- all-a (owner, two boots): battery right (log `s2mu106 66% 3988mV 21mA`), torch ok, gestures ok after the GPU
  restart (sweetm2restart=2), power off by holding the key not reported. Settings still hang on the second boot
  although fairplayd.H2 is gone there (0 lines) and the speech synthesizers no longer crash (package 11/11).
  Control Center back to 3 empty buttons, home screen icons vanish. Lock screen date "31 Dec 04:00": the kernel
  set the calendar right (`calendar set from the PM6150 RTC: 1795107806 s`) and no SWEET TIME setter appeared;
  Scion reports the same lock screen date on iOS 27 (guess: lock screen rendering, not the clock).
- Cause of the lost override (read in TWRP): the cache now uid 501 gid 0 mode 0666, same CacheUUID and 23G90, our
  two CacheExtra keys gone: MobileGestaltHelper (runs as mobile) rewrote the file in place, which my mode 0666
  allowed (its directory is root 0755). Now written root 0644.
- Package `build/a71-ios26-wall.payload` (25 entries, `13d7bd1d...`, recipe userspace/wallpaper26/build-payload.sh):
  MobileGestalt override root 0644, Control Center layout moved aside again, Bergamota sweetnet26 tools from
  CI 44573984243 (sweetfp26.dylib replaces /usr/local/lib/sweetfp.dylib, old one in /var/local/pb-backup;
  sweetlegacywall, sweetposterset), a gradient /var/local/wallpaper.png, /var/local/wall.sh run once by the new
  launchd job org.a71.wallpaper-once (log /var/local/wall.log, marker /var/local/wall.done); launchd.plist without
  fairplayd.H2, with that job (692 jobs). The job runs from the second boot.
- `build/a71-ios26-all-b.img` = all-a + `sweetdtlog=Preferences` (Settings os_log on the console), VERIFY OK
  `3e069f06...`. USB log `logs/usb-ios26-all-b.txt`.

## 2026-11-19 22:30 — all-b panicked; USB SMMU bank translates (guess at the corruption); all-c flashed

- all-b first boot (owner: panic, back in TWRP). USB log: package `finished 25/25 errno=0`, then cut off at
  backboardd start. TWRP ring (`logs/ios26-all-b-panic.txt`, 1872 lines) ends in text XNU does not print:
  `Exit EBS [ 5459] UEFI End`, format strings with literal `%s`, `Log Flush : 0 m`: memory holding the log ring was
  overwritten. No panic text saved.
- Pattern so far: all three corrupt boots (metal-b shim blue screen, metal-c eventhandler assert, all-b) were
  sweetusb=3 images on the first boot after a TWRP flash; metal-a (no USB) and the second boots did not corrupt.
- Every sweetusb=3 log: `SWEET USB: SMMU SMR3 0x80000540 S2CR 0x00000001 already matches the stream`: S2CR type 0 =
  translate through bank 1, whose page tables are whatever the last kernel (TWRP's Linux) left; sweet_usb DMA uses
  physical addresses. Guess (not proven): USB DMA lands in the wrong memory. xnu 2117 turns that bank's translation
  off (SCTLR.M = 0) if only USB uses it, else moves the stream to its own pass-through bank, and logs which.
  Kernel CI `44575804195` (8cf9a40) building.
- `build/a71-ios26-all-c.img` = all-b without --usb (sweetusb=0), VERIFY OK `12f7bb58...`. The wall package was
  applied in the all-b boot (25/25), so the wallpaper job, MobileGestalt 0644 override and the Control Center
  reset are on the root. Settings os_log (sweetdtlog=Preferences) goes to the UFS ring only (TWRP).

## 2026-11-19 22:45 — all-c result, Settings os_log, dynamic posters; all-d flashed (USB SMMU fix)

- all-c (owner): Control Center works and stays (MobileGestalt override root 0644 holds); Settings hang; no
  wallpaper; home screen icons vanish and come back. Owner: no static wallpaper, dynamic posters only.
- TWRP ring `logs/ios26-all-c.txt`: wall.log only "wall: start" (the job was still in its sleep). PosterBoard,
  PhotosPosterProvider, CollectionsPoster exec, no crashes. Settings os_log (sweetdtlog=Preferences): last calls
  before the hang open com.apple.AudioAccessoryServices, managedconfiguration.profiled, com.apple.HearingModeService
  and com.apple.DeviceAccess.xpc (deviceaccessd), plus many "bootstrap_look_up of WiFiManager server failed" (no
  wifid). Which one blocks: not known (needs a stack).
- Userland time is wrong: Preferences' os_log stamps read `1969-12-31 16:02:40-0800` although the kernel logs
  `calendar set from the PM6150 RTC: 1795107806 s`. Not explained yet.
- Poster providers on the root: CollectionsPoster, GradientPosterExtension, KaleidoscopePoster, AegirPoster, Unity
  posters, WeatherPoster, EmojiPoster, LegacyPoster, PhotosPosterProvider, ... (com.apple.posterkit.provider).
- Package `build/a71-ios26-poster.payload` (`6f18488e...`): /var/local/poster.sh (userspace/wallpaper26/poster.sh)
  run by launchd job org.a71.poster-probe as mobile: after 120 s lists configurations and the descriptors of the
  dynamic providers, then selects GradientPoster darkBlue.preset1 (or /var/local/poster.want); log
  /var/local/poster.log (pre-created 0666). The wallpaper-once job is removed. Job runs from the second boot.
- Kernel CI `44575804195` (8cf9a40, 2100-2117) succeeded; GitHub artifact downloads from here were reset, the owner
  downloaded it in the browser; kernel hash matches SHA256SUMS.
- `build/a71-ios26-all-d.img` = that kernel + all-b options with --usb and sweetdtlog=PosterBoard,GradientPosterExtension
  (cmdline 580 bytes), VERIFY OK `7ce69769...`. Expect `SWEET USB: SMMU bank ...` lines. USB log `logs/usb-ios26-all-d.txt`.

## 2026-11-19 22:52 — all-d booted; the SMMU guess was wrong

- all-d first boot after the TWRP flash: booted (owner). USB log `logs/usb-ios26-all-d.txt` (3.5 MB): Metal published.
- 2117 logged `SMMU SMR3 0x80000540 S2CR 0x00000001 matches the stream (type 0 bank 1)` and
  `SMMU bank 1 SCTLR 0x000000e0: translation already off`: bank 1 does not translate, USB DMA was already physical.
  So the USB SMMU is NOT the cause of the corrupt boots (my guess in the 22:30 entry is refuted); 2117 changes
  nothing on this phone and stays as a check. One clean first boot proves nothing (metal-a was clean too).
  Open: what overwrites memory on some first boots after a TWRP flash (shim blue screen before XNU, eventhandler
  assert, UEFI text in the log ring). Candidates not checked: RAM the bootloader/TZ still uses inside XNU's
  map (ADT memory map vs the A71 reserved-memory nodes), USB ACM log thread reading the ring while it wraps,
  DMA of other devices TWRP left running.
- Pending on all-d: second boot runs org.a71.poster-probe (poster list, dynamic descriptors, gradient select).

## 2026-11-19 — Settings hang traced to InterfaceNamer

- Owner reports broken Liquid Glass and frozen Settings. Donor 26bF reports similar glass artifacts. In all-d,
  build 36 returns `nil` for same-format BGRA8 2D views of mip level 1. The log also shows `flushticks=6` on
  the 59–60 Hz display, effectively a 10 Hz limit on framebuffer copies. These are separate observations.
- Built `build/a71-ios26-settings-glass.img` with the unchanged CI `44575804195` kernel
  (`db13e924739d982a67e83c86a0e2b448307f32538a6d51b96ac200e59235c138`), `sweetfb_hz=30`,
  `sweetdtlog=Preferences`, `sweetsample=Preferences sweetsamplems=8000`, and no payload replay. TWRP verified
  the 22,478,848-byte boot readback against `bc7f38621d9bac2bcfa6fe0a3ce417e07454b796cbef772511bb4ae409f20b7e`.
  USB capture `logs/usb-ios26-all-d-boot2.txt` is this diagnostic boot (it acquired COM7 before the new logger).
  Metal started. `flushticks=2`, one measured copy window reached 22.89/s. Visual comparison is pending.
- Repeated `Preferences[400]` t0 stack on 23G90: `__SCNetworkInterfaceCopyAllWithPreferences` →
  `SCDynamicStoreNotifyWait` → `mach_msg2_trap` (symbolicated against the local root's shared cache).
  `configd` starts and configures loopback. The SWEET tree already skips the IOKit daemon hold, but the donor
  Wi-Fi path's `MiniIONetworkStackStart` is a stub and the actual `IONetworkStack` only publishes with USB
  Ethernet, not serial-only USB. Patch 2118 moves publication of that existing service to UFS boot init.
  Patch applies to the staged source. Hardware verification pending. Owner reported an exit during testing;
  the captured segment kept sampling the same PID with no Preferences crash line. The exit remains unexplained.
- The new boot also repeats `hfs_getnewvnode` sanity-check failures (`hfs_cnode.c:946`, reason 0), seen in
  all-d. Cause and impact are unverified. No filesystem repair was attempted.

## 2026-11-19 — full-panel mode verified; dynamic poster inventory

- Settings fix is `60c653d` (xnu 2118) on `codex/a71-settings`. Actions run `44583376344` is building
  the Adreno kernel. The HFS ring and USB log show Preferences eventually leaving the InterfaceNamer wait
  on the old kernel, after several minutes, consistent with the fallback timeout.
- Owner reported bars across the top and bottom. The old run measured `scale 1 (pad 0,31)` for an
  828×1792 canvas on the 1080×2400 panel. `build/a71-ios26-full-panel.img` uses the same 44575804195 kernel
  and diagnostic args with `--fb-scale 2`. TWRP verified the 22,478,848-byte boot readback SHA-256
  `184ab2f62455ad598ec30b3db811cc4e865911496e078958fbf011c27d853b5b`. USB reported `scale 2 (pad 0,0)`
  and the owner confirmed both bars disappeared. This setting slightly stretches the canvas vertically.
- Read `/private/var/local/poster.log` in TWRP (5,866 bytes, saved in ignored `research/wall/`). Lock role
  has a Mercury `space.dynamic` config and a selected CollectionsPoster `5010`. Home role has zero
  configs (`-2203`). GradientPoster descriptors fail `-2218`, creation fails `-2220`; old USB trace lists
  `darkBlue.preset1.DOWNLOADABLE`. Owner clarified they want the stock iOS 26 wallpaper. The 23G90 root
  contains MercuryPosterExtension.appex (`com.apple.MercuryPoster`) and its `default.fluidity` resource.
  PosterBoard advertised `fluidity.dynamic` and four fixed variants in all-d. The recipe now requests
  `fluidity.dynamic`. Selection and visible wallpaper still need verification. The full-panel boot did
  not replay a payload.
- Owner also requested Dynamic Island. The phone cache was read in TWRP and stored under ignored
  `research/mg/`. It has `ArtworkDeviceSubType=1792` and the `SupportsDynamicIsland` override is absent.
  Plan to test the targeted capability override with a restore payload before changing the artwork subtype.
- Added `TODO.md` at the owner's request to track the five UI items and their acceptance checks.

## 2026-11-19 — Metal mip views in CI; wallpaper and Island test packages prepared

- `a91329b` adds a pinned iOS 26 Metal build using Redmi `4ff9b8e` plus an A71 patch for same-format, 2D
  views of mip ranges. Views keep the original Gallium resource and translate the relative level for texture
  sampling, image bindings, CPU transfers, rendering and clears. Locally verified that the patch applies
  to the generated source with `git apply --check --whitespace=error`. Actions `44584865459` is building the
  `SweetMetal2` compatibility bundle. Compiled and visual results pending. This patch does not address all
  Metal features, including render pass attachment level on a parent texture.
- `build/a71-ios26-stock-dynamic-wall.payload` sets the existing poster probe's `poster.want` to Mercury
  `fluidity.dynamic`. SHA-256 `c874a5801805ffc32346783b1fdc49a35398b96135afb185a726665a8cc65ac1`.
  Check whether `poster.want` exists in TWRP and preserve any existing file before applying. Mercury being
  listed as a descriptor does not verify rendering. The root recipe skipped Bergamota's Mercury-specific
  renderer because its dylibs were absent. Test on the current NativeMetal first.
- `build/a71-ios26-island-test.payload` appends just `SupportsDynamicIsland=true` to the real cache and copies
  the original into root-only `/private/var/local/mg-backup/MobileGestalt.plist.before-island`. Validated binary
  plist round trip and exact preservation of all other keys. Test SHA-256
  `aea963f7c08f9e8c6cfd61609ddd68a602db87ec11542581a817224a488b2eaf`, restore payload
  `5cd50f06f7d6b7efbeff7c8b9caad1d9a737c5fcc5f346aab73de0d55324369d`. Recheck cache hash in TWRP before applying.
- No wallpaper or Island test payload was written. The verified full-panel image is on `boot`. Settings CI
  `44583376344` and Metal CI `44584865459` were still building as of 23:11 local. Next hardware run should
  isolate settings kernel behavior, then verify wallpaper selection/appearance and Dynamic Island.

## 2026-11-19 — stock wallpaper picker check

- Owner checked the wallpaper gallery and reports old iOS 8-style choices instead of the stock iOS 26 Dynamic option. This verifies the gallery symptom only. Direct `fluidity.dynamic` selection remains pending.
- Built `build/a71-ios26-poster-test.img` (22,478,848 bytes, SHA-256 `d1f705896597904fc0ab71afea090c1f49dde3bb1f61be399153ddf20df43a57`) using CI `44575804195`, `--fb-scale 2 --fb-hz 30 --payload --dtlog PosterBoard,MercuryPosterExtension`. Requested TWRP and confirmation to write the verified wallpaper payload. Neither image nor package was written yet.
- Owner clarified that the iOS 26 wallpaper can be selected manually but appears black. Existing USB capture shows MercuryPosterExtension launches but no cause. Built boot-only trace `build/a71-ios26-mercury-trace.img` (22,478,848 bytes, SHA-256 `b65e9b2aaf27400f4abc9cfd9d7cb0225a97f3d92645639e8180b380260b0025`) using the same kernel and boot options without `--payload`. Awaiting TWRP for manual reproduction. No write to the phone this turn.
- TWRP flashed only `boot` with `a71-ios26-mercury-trace.img` and verified SHA-256 `b65e9b2aaf27400f4abc9cfd9d7cb0225a97f3d92645639e8180b380260b0025`. Boot reached launchd, PosterBoard and a SpringBoard wallpaper client (USB log `logs/usb-ios26-all-d-boot2.txt`, new boot args `sweetdtlog=PosterBoard,MercuryPosterExtension`). Waiting for manual wallpaper selection and visual result. No wallpaper payload written.
- Mercury trace shows `NativeAdreno ABI + Metal discovery published` before the extension starts. MercuryPosterExtension PID 286 loads SweetNativeMetal but reports `native A618 backend unavailable: ... no msm device to open`. PosterBoard and SpringBoard report the same error in this boot. The GPU is live for backboardd. Next trace the service match and open return for the wallpaper process. A manual repro result for this new boot is still pending.
- Owner reports black on the wallpaper test and that the old wallpaper remains. USB COM7 stayed up and GPU submissions continued. Mercury repeated `no msm device to open`. The kernel only allows backboardd and AegirPoster. Patch 2119 adds MercuryPosterExtension to the bounded extra slots. Apply check passed. Hardware result pending.
- Patch 2119 commit `ad17b72` is building in Actions `44586441232`. No change to the phone after the Mercury trace boot.
- Metal CI `44584865459` succeeded. Downloaded artifact `14560783206` and verified SHA-256 for all six bundle files against `build.json`. Installation and visual check pending. Kernel CI `44583376344` (Settings) and `44586441232` (Settings plus Mercury) are still compiling XNU.
- Settings CI 44583376344 succeeded and kernel hash a9ca1d30e6017fb0ac2455cbf33e75faa571ccc2eefc6327522b82e436b6860c was verified. Flashed only boot with build/a71-ios26-settings-2118.img, verified SHA-256 7c797242df365287724e18525ba6faa4d80c34faa31ad6f4e85816c6e0f54cf4, and requested reboot. No payload. Boot and Settings results pending.
- Built the verified Metal test package `build/a71-ios26-metal-mip-test.payload`, SHA-256 `d5690cad4fb932ef5fd530109d8139a31c30fad63373a41894ce8b865ac79d15`. Owner requests installation. Old build 36 package is available as rollback. Awaiting TWRP before installation.
- CI 44583376344 booted and USB verified `IONetworkStack published`, `configd opened IONetworkStack user client (type 0): 0x0`, and `exec Preferences`. UI result pending. Built `a71-ios26-settings-metal-mip.img` (SHA-256 `1d0c436af5980ccf7e098fa544345a0e489200294e80024583312b1007b80b79`) with 2118 and payload enabled. Waiting for TWRP.
- Owner confirmed Settings works on 2118. On old Metal build 36, blur and gradients still appear gray, black, or otherwise wrong. COM7 present, TWRP ADB absent; new Metal install pending.
- TWRP verified the staged mip Metal payload and 2118 payload-enabled boot hashes given above. Reboot requested. Wait for SWEET PAYLOAD and visual blur check.
- USB log `logs/usb-ios26-settings-glass.txt` confirms 2118 published IONetworkStack, the mip bundle installed 9/9 entries with errno=0 and Metal discovery published on A618. Visual result pending. Combined 2118+2119 CI 44586441232 was still building.
- Owner reports no substantial visual improvement with the installed mip-view bundle. New USB capture has no logged `a texture view is not implemented` refusals so far, but the general request trace covers only the first 48 calls and is not matched scene-for-scene. Next collect a targeted CoreAnimation draw trace of one bad blur and check the destination attachment level. Mercury kernel CI 44586441232 still compiling.
- TWRP backed up existing poster.sh and verified diagnostics payload 769651505A4E7BAB293DA1CE4031716C913831CA53972D497E8808F1F7FC72FA. Existing 2118 payload-enabled boot verified again; reboot requested. Wrapper waits 150 seconds, then changes the drawlog flag before invoking the original job. Awaiting capture.
- CI 44586441232 succeeded; verified kernel SHA-256 9af42db32279362cc3fbd9e9476f0a01c32a53a5d923ca5f4056be4a64ab3872. Packed mercury-2119 boot SHA-256 5365E374937BF16EEDFB14BC12DC5FE8DDCCC8219056349749F6F92F83815879, pending flash.
- Draw trace boot succeeded, diagnostics package installed 4/4. First boot showed shell jobs starting before payload application; no DRAWLOG marker through 219 s despite compositor activity. Next boot should pick up the installed wrapper. Owner asked to enter TWRP for combined 2119 boot and a new capture.
- TWRP verified and rebooted mercury-2119.img; awaiting logs.
- 2119 USB confirmed `MercuryPosterExtension open type=0x4147` and NativeAdreno ABI1 A618. Mercury coordinator now fails to compile an AIR intrinsic (`argument 3 is not a constant`, block 0 instruction 26 opcode 17). Wallpaper rendering still blocked; GPU access is verified.
- Through 232 s on 2119, draw trace did not arm despite compositor swaps. Mercury specifically fails compiling VariableBlurrer::downsample (non-constant intrinsic argument 3) and VTMTSComputeFunction1x1 (unsupported llvm.umax.i32). 2119 was verified and booted; shader failures remain. Next read poster.log and marker from TWRP to see whether the wrapper ran, then restore or revise it.
- TWRP readback after 2119: poster.sh wrapper is present mode 0755, trace flag is mode 0666 but still contains initial 1500. poster.log only has earlier job output. Requested a normal reboot on the same 2119 boot without writes to see whether the wrapper works while the phone remains awake.
- Second 2119 boot after read-only TWRP inspection: owner sees prolonged Apple logo. USB stays online; SpringBoard repeatedly execs through 148 s and framebuffer remains at 2 swaps. No kernel panic line. Draw trace not armed. Return to previously verified 2118 boot to recover UI; TWRP needed.
- Owner reports touching the display during the stuck boot. USB still shows repeated SpringBoard execs and 2 swaps through 168 s. No evidence ties those restarts to touch. TWRP ADB still unavailable for 2118 rollback.
- Recovery: TWRP verified 2118 boot SHA-256 7c797242df365287724e18525ba6faa4d80c34faa31ad6f4e85816c6e0f54cf4 and reboot requested. Awaiting visible UI.
- Owner clarified they wanted to boot with 2119 and did not want a rollback. The 2118 write and reboot had already completed by the time the interruption arrived. Stop any further writes; report actual 2118 state.
- 2118 rollback also stalls at Apple logo (owner), COM7 and repeated SpringBoard execs, 2 swaps through 99 s. Prepared recovery payload restoring donor Metal build 36 and original poster.sh and removing only the temporary drawlog flag. Awaiting TWRP to apply.
- TWRP verified recovery payload SHA-256 822cbe870bd79a95d1e067431dfccc4acbb4e2b89b31f9111b1c984f88af27ab and 2118 payload-enabled boot SHA-256 1d0c436af5980ccf7e098fa544345a0e489200294e80024583312b1007b80b79. Reboot requested; checking installer and UI.
- First recovery boot reported panic by owner. Saved `logs/ios26-recover-ui-panic.txt` (479549 bytes, flush 9) is an earlier boot ending in power-key shutdown; no fresh panic text. TWRP confirmed trace wrapper and marker still installed. Requested normal reboot without flashing again so pending recovery payload can run.
- Recovery package applied 12/12 (errno=0), GPU opened, but owner still reports Apple logo and USB shows SpringBoard repeatedly launching with 2 swaps through 88 s. Built 2118 CPU-only recovery image SHA-256 1A6FD6DF0F12646B62E317708A86394A26CD617E0ACEABCAAEC8B6896689BCFB (touch, keys, USB, no payload). TWRP needed.
- TWRP verified CPU-only 2118 boot readback SHA-256 1a6fd6df0f12646b62e317708a86394a26cd617e0aceabcaaec8b6896689bcfb. Reboot requested.
- CPU-only 2118 reached launchd/backboardd/SpringBoard but repeated SpringBoard starts and remained at 2 swaps through at least 78 s. Observed HFS runtime inconsistency warnings again. Neither removing the draw trace and restoring build 36 nor disabling GPU restored the UI. No filesystem repair attempted. Next collect fresh TWRP ring and investigate persistent state/read-only filesystem checks.
- Fresh CPU ring `logs/ios26-recover-cpu-stall.txt` shows repeated SpringBoard voluntary exits on SQLite 8458/ERANGE reading `_ATXInfoSuggestionStore.db-wal`. Built reversible package 90ffcbf4fe847dbc3d4c83bb6ba25852efff102d8ead1142edeb8b1d2744dc5c moving the db/wal/shm each to a previously absent `.a71-backup-20261119` sibling. TWRP verified package and boot image ae8da3bff51501b77396d722c70a54397ae44050d76b619f817f30b6f7d6ac92 (2119; existing Metal build 36). Reboot requested. No fsck repair.
- Owner confirmed A71 reached iOS again on the 2119/ATX recovery boot. USB recorded all three rename ops with return 0 and framebuffer resumed (42 swaps at 79 s). Original ATX files remain under the backup suffix. Build 36 remains installed. Owner clarified they want blur draw tracing, not a watchdog.
- Prepared 2120 for blur tracing: optional `sweetpayloaddelay` boot arg delays verified package installation after root mount, default unchanged. Next run can install a temporary drawlog marker after backboardd starts, without changing the poster job. Local patch application check passed.
- Diagnostic kernel 2120 at fa4a06f, Actions 44593327297, queued. Prepared but not flashed.
- Owner returned to TWRP. Read-only check verified archived ATX db/wal/shm and recreated live database. Requested normal reboot on 2119 without writing. Marker package SHA-256 63649c1473ff4ba8d4a1f243b07e1d8e262c8c12318e48908da191b85e223e8e; not staged, pending 2120.
- Owner declined to wait for diagnostic kernel 2120. Continue with current 2119; no 2120 or drawlog marker installed.
- Owner asks for substantive blur fixes and Wi-Fi, and declines the trace-only kernel. On 2119 second boot USB observed frames resuming at uptime 92 s. Native Metal patch fixes render/clear honoring colour attachment mip levels (including view offsets and framebuffer cache key) and lowers LLVM unsigned maximum; staged patch applies after mip-view patch. Metal CI needed. Wi-Fi diagnosis started.
- Native Metal CI 44594040990 at 3c6a578, queued.
- Wi-Fi: current USB log has `/dev/wlan ready` but no `exec wland` or `exec wifid`. Local launchd plist gates wifid on a WLAN ADT node. Added packer `--wifi` (same ADT helper, pmem, WLAN SMMU and wland log). `build/a71-ios26-wifi-2119.img` SHA-256 307338d043e76f511053c5a5886cebc7634d4effd46759771331a01bf324b02e. Verified wifi30 wland/netsvc manifests. Prepared 85-entry `build/a71-ios26-wifi-2119.payload` SHA-256 0580d264b45d1cc7ddccecdd558e9383106789f5be5bd7832115b7c518d3dfc5 with local A71 firmware and rmtfs FILE copies only (no modem partition writes), merged launchd and original backup. Before flashing compare live launchd.plist to research/wall/launchd.plist.poster, rebase if different, and preserve existing WLAN files. TWRP requested. No package installed.
- Wi-Fi TWRP: live launchd hash matched base dcc5a39dc892a75dbfee3e102852fefb3cae411d2e03b161fdb82b5f132ac1f8, no existing wland/netsvc/rmtfs/modem files. Verified Wi-Fi payload and boot readbacks against exact hashes above, requested system reboot. wland launch job is expected on second boot.
- First Wi-Fi boot: USB confirmed `exec wifid` and verified installer 85/85 errno=0; wland job will be read on next normal reboot. Owner asked to reboot after reaching the screen. No en0 or association yet.
- Metal CI 44594040990 succeeded; verified the bundle hashes against the manifest. TWRP staged 9-entry Metal package d2f709472dd5077184ccc7ffb051da5f75e3001b1acd9265408d9e9f254e5469 and verified Wi-Fi 2119 boot readback. Reboot requested. Pre-reboot TWRP inspection: wland executable exists, no /var/local/wland.log and no wland.off.
- Latest captured Wi-Fi boot reaches WLFW FW READY, WMI mission mode and 12 CE rings, then `bridge: /dev/wlan open: en0 and wifid` with no subsequent kernel `flame wlan: the radio is up` / FW_HELLO or en0 publication. Early TFTP misses are recoverable (wlanmdsp requested from /readonly/firmware/image and FW READY followed). USB not present after Metal reboot yet, cannot verify Metal installer from USB.
- Subsequent USB log confirms revised Metal payload installed 9/9 errno=0 on Wi-Fi 2119. Visual verification pending.

## 2026-11-20 — Wi-Fi resets the phone; first Liquid Glass in Control Center; no-Wi-Fi Metal image flashed

- Owner on Wi-Fi 2119 + Metal 3c6a578 (blur attachments): lock screen almost invisible and flickering; **Control
  Center shows glass for the first time**; then everything went down and the phone restarted.
- Observed: in `logs/usb-ios26-settings-glass.txt`, three Wi-Fi boots (lines 728560, 733698, 738848) end right after
  `wlfw: wlan config sent, mission mode on` / `radio: ce: host memory f0000000..f00a5000` / `12 rings programmed, rx
  buffers posted` / `bridge: /dev/wlan open`. The next lines are a fresh `Darwin Kernel Version` or UEFI ABL text: an
  instant reset with no panic text, twice confirmed, the third capture just stops. TWRP ring of the last boot
  (`logs/ios26-metal-blur-crash.txt`, seq #7) also stops without panic. Guess: WLAN firmware DMA into the CE host
  memory at 0xf0000000 (or an XPU/SMMU violation) makes TZ reset the SoC. Not proven.
- Also in every recent boot: `hfs: BlockMarkFreeInternal() trying to free unallocated blocks on volume iOSRoot` and
  `Runtime corruption detected on iOSRoot` (hfs_cnode.c:946, VolumeAllocation.c:3362). No fsck attempted.
- No Metal userspace errors in the last boots because sweetdtlog was not set. Earlier 2119 boot: Mercury refused
  `llvm.umax.i32` (lowered in 3c6a578) and `VariableBlurrer::downsample` "intrinsic: argument 3 is not a constant"
  (block 0, instr 26, opcode 17), not addressed yet; donor source in `research/ios26/native-glass-src/donor/tools/mesa/air/`.
- `build/a71-ios26-metal-nowifi-2119.img` = same CI 44586441232 kernel (9af42db3...) and options as wifi-2119
  without `--wifi` and without `--payload`, plus `--dtlog MercuryPosterExtension`. TWRP boot readback SHA-256
  `86fa6155b16a26d622e38eafb99d014923029ac20c58bd083f08b440bf146568`. `adb reboot` from TWRP came back to TWRP (ring unchanged, seq #7: iOS never ran), so reboot from the TWRP menu (Reboot -> System). USB log to
  `logs/usb-ios26-metal-nowifi.txt`. The wland launchd job and Wi-Fi files from the wifi payload stay on the root.
- no-Wi-Fi boot (owner rebooted from TWRP; `logs/usb-ios26-metal-nowifi.txt`): Metal published, but backboardd
  traps (sig 5) three times, heap strings `IOHIDEventSystem creation failed` and a dlopen of
  `/System/Library/HIDPlugins/SessionFilters/TactSwitchHIDSessionFilter.plugin/TactSwitchHIDSessionFilter`
  (message cut). Never seen in earlier boots. Also crashing: cryptexd, CommCenter, audiomxd, liveactivitiesd,
  UserEventAgent, chronod ("Too many corpses"). launchd then logged `Rebooting to device recovery environment`.
  Owner: the next boot restarted before the Apple logo, then a panic. Panic text not captured yet.
- Guess (not proven): the root filesystem was damaged by the repeated hard resets during the Wi-Fi boots; the
  HFS `Runtime corruption detected on iOSRoot` / `freeing unallocated blocks` lines support it. Next: in TWRP,
  read the TactSwitch plugin with `tools/a71-hfs-get.py` and compare with the reference root; a read-only fsck
  if TWRP has one. Any repair needs the owner's OK.
- Correction (log survey, all logs/ files): HFS `Runtime corruption detected on iOSRoot` is NOT new. The first iOS 26
  boot (`ios26-full-cpu-first.txt`) has none; every later boot has it, from the second boot
  (`ios26-touch-springboard.txt`, 2026-11-19 20:51) on, long before Wi-Fi. So the Wi-Fi resets did not start it.
  Read-only compare in TWRP: TactSwitchHIDSessionFilter (binary + Info.plist), backboardd, audiomxd and
  UserEventAgent are byte-identical to `build/ios26-root-a71-23G90.img`. Damaged files are not shown. The
  backboardd loop is so far only seen on the no-Wi-Fi image, so the image difference (no sweetpmem /
  sweetsmmuwlan / sweetnull=wland / sweetpayload, no WLAN ADT node, sweetdtlog=MercuryPosterExtension) is an
  equal suspect. dyld shared cache compare in progress.
- dyld shared cache: all 75 files on the phone byte-identical to the reference root. No damaged system file found.
- `build/a71-ios26-nowifi-b-2119.img` = wifi-2119 options minus `--wifi` only (keeps `--payload`, no dtlog), to
  split the backboardd loop between the Wi-Fi args and payload/dtlog. TWRP boot readback SHA-256
  `7158452737401877f97a9a9510e8fae0e3293281dd9a77c943d48bcf1d8dc726`. USB logger still appending to
  `logs/usb-ios26-metal-nowifi.txt`. Result pending.
- nowifi-b booted (rebooted by `adb shell twrp reboot system`, which works; plain `adb reboot` returns to TWRP).
  No backboardd crash, no IOHIDEventSystem failure, Metal up: the loop on the first no-Wi-Fi image came from
  `sweetdtlog=MercuryPosterExtension` or the missing `sweetpayload=1`, not from the root. Owner: everything
  flickers, lock screen not visible, Control Center appears briefly and vanishes. No reset so far without Wi-Fi.
- Cause found in the USB log: backboardd `the draw failed` 389 times, always `colour attachment 1 is 2W x 2H and
  attachment 0 is W x H` (256/128, 128/64, 448x960/224x480 ...): CoreAnimation's blur writes level 1 of one
  target and level 0 of another in one pass. Metal draws such a pass into the smallest common area; our check
  (air_metal.c) refused it, so those passes vanished (3c6a578 made the levels real, which exposed it).
  Fix: render size = MIN over colour (and depth) attachments, regenerated
  `userspace/native-metal/ios26-blur-attachments.patch` with `research/ios26/make-attachment-patch.py`;
  air_metal.c part applies to the local donor tree. Commit 34846e7, Metal CI `44690309011` (public repo, free minutes) building.
- Wallpaper (Mercury `fluidity.dynamic`, black): `research/mercury/default.metallib` (ignored; read from the
  reference root) has `VariableBlurrer::downsample` = `air.write_texture_2d.i16.v4f16` + `air.sample_texture_2d`.
  "argument 3 is not a constant" is the write's mip level (tex, coord, value, lod): the kernel writes a
  computed level. air_intrinsics.c only takes a constant 0, and an image binding is a single level
  (`pipe_image_view.u.tex.level = first_level`, air_metal.c ~3911). Planned fix: for a non-constant lod emit an
  if-ladder of image stores, branch k storing to an extra image slot bound by the host to level k of the same
  texture (new air_resource fields: level slot base and count). Not written yet.
- Metal CI `44690309011` (34846e7, attachment size fix) succeeded; artifact `14608602053`, all six bundle files
  match build.json. Package `build/a71-ios26-metal-attsize.payload` (9 entries) TWRP VERIFY OK
  `26835c7ccecb65b6e121a67af04772477776dbf5ad3edff7c81102fcfc6c9168` (owner asked to install it). Boot is
  nowifi-b (`71584527...`, sweetpayload=1). Rebooted with `twrp reboot system`. Result pending.
- Wallpaper fix written: `userspace/native-metal/ios26-image-write-levels.patch` (generator
  `research/ios26/make-image-level-patch.py`), applied in CI after the blur patch. Checked: applies alone and
  stacked on the blur patch to the donor air files. Commit da20e9a, Metal CI `44690970901` building. Not compiled
  before this run.
- **Attachment-size Metal works (owner: flicker gone).** USB: payload 9/9 errno=0, Metal published, `the draw failed`
  0 times this boot (389 before), swaps up to ~24/s, no backboardd crash. Lock screen / CC glass visual detail
  not yet reported.
- Owner on attachment-size Metal: glass in the Settings search bar disappears now and then. USB for this boot: no
  `the draw failed`, no refused pipeline, GPU completion failures 0, gpu/latch timeouts 0; swap_wait_timeouts
  674 and late_scheduled ~160-200 per 5 s window. No logged cause; needs a draw trace of the moment it vanishes.
- Metal CI `44690970901` (da20e9a, + image write levels) succeeded; artifact `14608981486`, 6/6 files match
  build.json. Package `build/a71-ios26-metal-levels-sync.payload` (12 entries: bundle + empty
  `/var/local/sweet-native-sync-commit`, owner OK for the race test) TWRP VERIFY OK
  `b335b8316546f9de3b9be641f67336264720db51c305a5667fe4138f1a825d53`. Boot unchanged (nowifi-b). Pitfall: in Git
  Bash run a71-payload.py with MSYS_NO_PATHCONV=1, or `/System/...` becomes `C:/Program Files/Git/System/...`.
  To undo the race test: rm `/var/local/sweet-native-sync-commit` (payload `rm:`).
- First boot after writing levels-sync: owner saw a panic; nothing on USB (log stops at the 11:58 power-off), TWRP
  ring (`logs/ios26-levels-sync-panic.txt`) is the previous boot. The payload area still holds the whole
  levels-sync package (magic + sha b335b831), so the panic came before root mount / payload install: not the new
  Metal. Matches the known random early panics on a first boot after TWRP. Rebooted unchanged.
- Second boot: payload `finished 12/12 errno=0`; backboardd `command buffers wait for the GPU at commit` (race test
  active); Metal published; MercuryPosterExtension opened the GPU; `the draw failed` 0. Mercury's own shader errors
  are not on the console (no sweetdtlog). Visual result (wallpaper, Settings/CC glass) pending from owner.
- Owner: wallpaper still black with the image-level Metal. Mercury's shader result is not on the console.
  Built `build/a71-ios26-nowifi-mercurylog.img` = nowifi-b + `--dtlog MercuryPosterExtension,PosterBoard` (keeps --payload),
  SHA-256 `e47ec7a986b068e2d00fe8987d3a342862c115b931f627514aa2c2e608cfe28b`, TWRP boot readback verified. Also
  tells whether dtlog or the missing sweetpayload caused the earlier backboardd loop.
- Owner on levels-sync: iOS 26 wallpapers vanished from the wallpaper list; Settings search glass still vanishes;
  CC a bit better, but pressing a button makes the buttons around it lose glass, sometimes all of them. So waiting
  at commit (sweet-native-sync-commit) does NOT fix it: a CPU-side completion race is unlikely. Flag still on.
- levels-sync boot: PosterBoard aborts twice (sig 6, same pc), never seen before; likely why iOS 26 wallpapers left the list.
- mercurylog boot (dtlog MercuryPosterExtension,PosterBoard + payload): no backboardd loop (so the earlier loop was
  the missing sweetpayload=1 / no-payload image, not dtlog), but ~10k console lines in 100 s; owner: touch not
  working (kernel touch init identical to good boots; guess: console flood). Mercury: "argument 3 is not a
  constant" is gone (level slots work); new refusal `a bitcast from 1 x 32 bits to 4 x 8 bits` (4x, block 1434)
  -> coordinator not set up ("trying to update environment for a coordinator that isn't there" x398).
  Fix: any same-size bitcast via nir_bitcast_vector, added to ios26-image-write-levels.patch (0f18b42, Metal CI `44693533395`).
- Metal CI `44693533395` (0f18b42, + bitcast) succeeded, 6/6 files match. Package `build/a71-ios26-metal-bitcast.payload`
  (bundle + rm of /var/local/sweet-native-sync-commit) VERIFY OK `689e9eab...d38b`. Boot
  `build/a71-ios26-nowifi-mercuryonly.img` (nowifi-b + dtlog MercuryPosterExtension only) readback
  `23eebb59439172f6fc88e1e703a69ad3a0f194c75836beba35d6a64eacd9aeb6`. Rebooted.
- bitcast boot: payload 10/10; bitcast refusal gone. Next Mercury refusal: `intrinsic: air.pack.unorm.rgb10a2.v4f32`
  (4x). Added pack/unpack unorm rgb10a2 (saturate, x1023/x3, round-even; R low bits, A top two) to
  ios26-image-write-levels.patch.
  Commit 5973a66, Metal CI `44694428663`.
- Owner: transparency still vanishes (bitcast build, sync flag removed). No logged error. Plan: driver draw log
  (`/var/local/sweet-native-drawlog`, SweetNativeDrawLog.inc) arms only when the file appears or changes after
  backboardd started, so it needs the delayed payload of kernel 2120. CI 44593327297 (fa4a06f, 2118-2120)
  kernel downloaded, SHA256SUMS OK, `research/ci-44593327297/`. Prepared, not written:
  `build/a71-ios26-2120-drawlog.img` (nowifi-b options, 2120 kernel, `--payload-delay-ms 150000`) SHA-256
  `f1f759c1f6817164c6429a3db6bbe9b36472f166497bb3f959a9b0b5d204f06b`, and `build/a71-ios26-drawlog-on.payload`
  (text /var/local/sweet-native-drawlog=1500) `7585fd0dc658353d2ff458d2845030e8eee8506b69c9ef1e52c2f4d6e58b7be8`.
  Order: first install the rgb10a2 Metal normally, then this.
- Metal CI `44694428663` (5973a66, + rgb10a2) succeeded, 6/6 match. `build/a71-ios26-metal-rgb10a2.payload`
  `b426046a9d485f9492ccfa62e93c3707cec23c3470ce81df33d23ceff250ca2e` written in TWRP; boot still mercuryonly (23eebb59).
- rgb10a2 boot: payload 9/9; rgb10a2 refusal gone. Next: `intrinsic: air.pack.unorm4x8.v4f32`. Added pack
  unorm/snorm 4x8 and 2x16 and unpack snorm4x8, unorm/snorm2x16 (NIR opcodes) to the levels patch.
  Owner: same problems (black wallpaper, glass vanishing).
  Commit 61fddec, Metal CI `44695495470`. Next TWRP: this bundle + drawlog flag in one package with the 2120 delayed image; boot 1 traces the glass (old bundle loaded), boot 2 runs the new bundle for Mercury.
- Instead of one refusal per build: listed every air./llvm. function in Mercury's default.metallib and
  VideoToolbox's default.metallib (both from the reference root, in ignored `research/mercury/`) and checked each
  against the frontend. Missing were only: llvm.smax (Mercury, i16), llvm.bswap (VideoToolbox), air.fast_sincos;
  plus the pack family already added. Added sincos (pointer or struct result), llvm.smax/smin/umin, llvm.bswap.
  Cancelled 44695495470 (lacked these). Caveat: this checks names only; an argument shape the frontend does not
  take can still be refused.
  Commit 1ff2038, Metal CI `44695754790`.
- Metal CI `44695754790` (1ff2038) succeeded, 6/6 match. Prepared for the next TWRP visit (not written yet):
  `build/a71-ios26-metal-all-drawlog.payload` (bundle + /var/local/sweet-native-drawlog=1500)
  `0c3e6d4c3716b681651fbaf29fd5a217ec73a503746d22e5524c1a2478665ee3`; boot `build/a71-ios26-2120-drawlog.img`
  (2120 kernel, payload delay 150 s, dtlog MercuryPosterExtension) `3e439df5ada2195ae74c5d3d11ada9c43fd1ff25b929bd51a4462da6c36168c2`.
  Boot 1: package lands at ~150 s, the drawlog file appears after backboardd started -> trace (old bundle loaded).
  Boot 2: new bundle for Mercury. Afterwards remove the drawlog file (it re-arms only on change, harmless).
- Written in TWRP: metal-all-drawlog payload VERIFY OK, boot 2120-drawlog readback 3e439df5 OK. Rebooted.
- **All Mercury shaders compile now** (1ff2038 boot 2: compute pipelines for VTMTSComputeFunction1x1,
  VariableBlurrer::downsample/fallbackCopy, no `pipeline refused`). New blocker: `couldn't set up coordinator:
  ... makeTexture failed for format astc_6x6_srgb` (albedo-a.ktx). The format table had no ASTC. Added ASTC LDR
  (Metal 186-200 sRGB, 204-218 LDR -> PIPE_FORMAT_ASTC_*), caller row stride and slice size counted in blocks.
- Draw trace (`logs/drawlog-glass-20261120.txt`, 1501 draws, ~8 frames, owner pressed CC buttons): every frame
  has 2 `glass_background_no_bleed` draws and a downsample/narrow_blur chain; no failed draws. Early frames blur
  through separate 192x384 / 320x704 textures; later frames blur 640x1408 -> 640x1408 (rt and sampled texture the
  same size: probably the same texture, different mip levels). The log shows neither texture identity nor level,
  so this is a guess. Added `#id/L<level>+<levels>` to rt and tex entries of the draw log for the next trace.
  Commit c146e30, Metal CI `44698113596`.
- Metal CI `44698113596` (c146e30, ASTC + draw log ids) succeeded, 6/6 match. TWRP: `build/a71-ios26-metal-astc.payload`
  VERIFY OK `917bb91b...3f2e`, boot back to mercuryonly (23eebb59, no payload delay) so the new bundle runs on
  the first boot. Draw trace with ids is the next TWRP visit (2120 image + a payload that rewrites the drawlog file).
- ASTC boot (c146e30, mercuryonly image): payload 9/9; makeTexture astc_6x6_srgb passes now. Next Mercury error:
  `albedo-a.ktx: textureCreationFailed("Failed to create staging buffer")` with no driver line before it:
  `newBufferWithBytesNoCopy:` always returned nil. Implemented as copy into our own buffer, caller's deallocator
  run when that buffer is freed (associated object). Owner: transparency still vanishes (trace with ids next).
  Commit 083a576, Metal CI `44699219394`. Next TWRP: 2120-drawlog image + payload (this bundle + rewritten drawlog file): boot 1 traces with ids (ASTC bundle loaded), boot 2 runs NoCopy for Mercury.
- Owner asked for a shorter wait: `build/a71-ios26-2120-drawlog75.img` (payload delay 75 s; last time 150 s landed at uptime ~180 s, Metal restart of backboardd ~60 s) SHA-256 `5ec226ee862bcd91de6d079068309793e9ea017081fbee996e551f2552946b0f`. Not written yet.
- Metal CI `44699219394` (083a576) 6/6 match. TWRP: `build/a71-ios26-metal-nocopy-drawlog.payload` VERIFY OK `7ec690aa...345e`, boot 2120-drawlog75 readback 5ec226ee OK. Rebooted.
- **Glass cause found** (trace with ids, `logs/drawlog-glass-ids-20261120.txt`; console lines are split, rejoin
  `|backboardd|` pieces to read it): CoreAnimation's variable blur builds its mip chain IN PLACE.
  DRAW 7 renders texture #c298 (448x960, 3 levels) from #c288; DRAW 8/9 `variable_blur_downsample_frag` render
  into #c298 while sampling #c298 (L0+3) in the same draw; then `glass_background(_sdf)_no_bleed` samples all 3
  levels of #c298. Same resource as colour target and texture in one draw: no ordering guaranteed on the
  Adreno. Fix (in ios26-image-write-levels.patch): render_draw records its colour targets; bind_stage gives a
  texture that is also a target a GPU copy of all its levels (resource_copy_region just before the draw,
  copy resource kept per texture). Logs "a draw samples its own colour target" (first 4).
  Commit 08d807d, Metal CI `44700658186`.
- NoCopy boot: staging buffer works (`newBufferWithBytesNoCopy: N bytes copied`). Next Mercury error:
  `Failed to create blit encoder for private texture upload`: the driver had NO blit encoder
  (-blitCommandEncoder returned nil). Added SweetNativeMetalBlitEncoder: buffer->texture, texture->buffer,
  texture->texture (via a 16 B/texel temp), buffer->buffer, fillBuffer, no-op fences/sync, generateMipmaps
  not done (logged), unknown selectors swallowed (logged once). Copies run at encode time through the
  replaceRegion path. Also blitCommandEncoderWithDescriptor:. Cancelled 44700658186 (glass only).
  Commit 6a0e11f, Metal CI `44701198795` (glass copy + blit encoder).
- Metal CI `44701198795` 6/6 match. TWRP: `build/a71-ios26-metal-blit-glass.payload` VERIFY OK `36aaf7b7...edeb`, boot mercuryonly (23eebb59). Rebooted.
- **Two panics in a row after writing blit-glass** (owner saw "exit code 5"). TWRP ring (`logs/ios26-blit-panic.txt`):
  root mounts (dirty, non-journaled), then 43x `hfs_swap_BTNode: offset #0 invalid (0x0000) (blockSize 0x2000
  numRecords 98)` `node=28370 fileID=4` (catalog), tzinit `force_system_dataset() failed: Input/output error`,
  `pid 18 exited ... exit 5`. Payload area still holds blit-glass (not applied): not the new Metal.
  Raw read in TWRP: catalog node 28370 (fs blocks 3851251-3851252, catalog extent 7) is valid on disk: kind -1,
  height 1, num 98, offsets 14,106,184..., sha256 aaf024b9... Volume not journaled. So iOS's kernel gets the
  node's second 4 KiB as zeros while Linux reads it fine. Guess: our UFS driver mishandles that LBA (e.g. a read
  with recovered-error sense), not proven. Proposed: rewrite those two blocks with the identical bytes (auto
  mode refused without explicit owner OK); asked the owner.
- Owner OK: rewrote catalog node 28370 (fs blocks 3851251-3851252) with the identical bytes, readback sha aaf024b9 same. Rebooted.
- Panic 3 (after identical rewrite): same node 28370 / tzinit exit 5 (`logs/ios26-blit-panic2.txt`). Last good boots were on the 2120 kernel; flashed 2120-drawlog75 (5ec226ee) back to test.
- 2120 kernel panics the same way, so not the kernel version. UFS driver (xnu 0028/0030/0034) reads through a
  1 MiB bounce buffer in <=1 MiB pieces; nothing obviously wrong found yet. The phone has no working boot now.
  Options put to the owner: (1) rewrite the iOS root (first 24 GiB of userdata) from
  `build/ios26-root-a71-23G90.img` and replay the setup payloads (reliable, destructive, loses runtime state);
  (2) keep debugging why XNU reads catalog node 28370's second half as zeros (kernel CI per try).
- **Correction: catalog node 28370 IS corrupt on disk.** Offsets 0..93 valid; table entries 94..98 are
  51739, 61467, 5660, 0, 0 (98 = free-space offset = 0, which is what XNU reports as "offset #0 invalid").
  Record data from byte 7076 (record 93) on is zero: records 93..97 (thread records, CNIDs after 609266) lost.
  Likely cause: the in-kernel payload installer adding catalog records during the LIVE delayed install
  (2120 sweetpayloaddelay, NoCopy boot) overfilled the node instead of splitting it. Do not use delayed payloads
  again until the installer is checked. Proposed minimal repair (needs owner OK): numRecords 93, offsets
  0..92 unchanged, free-space offset 7076, zero the rest; keep the current node as a backup to undo.
- Owner OK: repaired catalog node 28370 in place. Backup `research/hfs-repair/node28370-before.bin` (aaf024b9),
  repaired `node28370-repaired.bin` (numRecords 93, offsets 0..92 kept, free space 7076, rest zero) written to
  fs blocks 3851251-3851252, readback 44487a98 OK. Lost: 5 thread records (CNIDs after 609266). Header
  leafRecords not adjusted. Boot `build/a71-ios26-nopayload-2119.img` (no sweetpayload, no dtlog) readback
  ca6839df OK, to check the FS before the pending blit-glass package is applied.
- **Repaired boot works.** tzinit passes, no BTNode errors, Metal published, frames (15.8 swaps/s). Expected side
  effect: `cat_delete() failed to delete thread record id=609270/609274/609283` (the lost thread records),
  handled without a crash. Usual `hfs_cnode.c:946` warnings (old). blit-glass package still pending in the
  payload area (this image has no sweetpayload). Next: install it with a NON-delayed image (mercuryonly).
  Root cause to fix later: the in-kernel installer (2100/2120) inserting catalog records into a full node.
- Before install: node 28370 now 67 records, table valid (kernel rewrote it during the repaired boot). Flashed mercuryonly (23eebb59, install at mount) to apply pending blit-glass (36aaf7b7). Rebooted.
- blit-glass boot (install at mount, 9/9): glass copy active (`a draw samples its own colour target (256x192,
  5 levels)`); owner: Settings glass vanishes less often, CC / App Library / dock still lose it. backboardd calls
  `generateMipmapsForTexture:`, which the blit encoder skipped. Mercury: blit upload passes; next refusal
  `this render pipeline is refused: a phi between pointers that name different places`.
- Next Metal (in ios26-image-write-levels.patch): (1) blits are queued as command-buffer work (block in
  SweetNativeMetalWork.nativeBlit) and run in order at commit, not at encode time; (2) generateMipmaps via
  util_gen_mipmap (rwa_texture_generate_mipmap); (3) pointer phis between different BUFFERS: a 32-bit selector
  register stored on each edge + the existing AIR_VAL_PTR_SELECT chain (textures/samplers/argbuf still refused).
  Commit 55996bf, Metal CI `44705378496`.
- Metal CI `44705378496` 6/6 match. TWRP: `build/a71-ios26-metal-mips-phi.payload` VERIFY OK `c61457c9...c355`, boot mercuryonly (23eebb59, install at mount). Rebooted.
- mips-phi boot (9/9): generateMipmaps runs now (no "not done" line). Owner: glass unchanged. Mercury still
  refuses the pointer phi: so it is between textures/samplers (not buffers). Also `air.is_null_texture_2d`
  (called by Mercury) was not translated at all. Added: pointer phis between textures/samplers/null allowed
  (argbuf still refused); texture_op splits a texture/sampler chosen at run time into one op per place and
  selects the results (writes refused, a null side takes the other's result); is_null_texture on resolved and
  run-time-chosen pointers.

## 2026-11-20 evening — HANDOFF (owner stopped for the day)

State of the phone: boots iOS 26 on `build/a71-ios26-nowifi-mercuryonly.img` (2119 kernel, no Wi-Fi, payload at
mount, dtlog MercuryPosterExtension). Installed Metal: CI 44705378496 (55996bf: queued blits + util_gen_mipmap +
buffer pointer phis + everything before). Catalog node 28370 was repaired by hand today (backup in
`research/hfs-repair/`).

Running when stopped (results NOT checked):
- Metal CI `44706701933` (6dce3a5): textures chosen at run time (pointer phis between textures/samplers/null;
  texture_op split per place) + `is_null_texture`. Goal: Mercury wallpaper. Install with a package at mount
  (mercuryonly image), never with sweetpayloaddelay.
- Kernel CI `44707209045` (ad4cbb2): xnu 2121 makes `ufsverify=1` (read back every UFS write, retry) the default.
  Untested. Expect slower writes. Pack with the usual options; `ufsverify=0` turns it off.

Done today and verified on the phone: flicker fixed (attachment size MIN); Settings works; Mercury shaders all
compile; ASTC, NoCopy buffers, blit encoder; Wi-Fi resets the phone (keep `--wifi` off).
Open:
1. Glass still vanishes (Settings rarely; CC, dock, App Library often). Copy-on-self-sample and real mipmaps did
   not fix it. Next: a draw trace with ids at the moment it vanishes (`logs/drawlog-glass-ids-20261120.txt` is
   from before those fixes), compare frames with and without glass; check sampler LOD clamps on the
   variable blur and whether `glass_background` draws are skipped by CoreAnimation itself.
2. Wallpaper: after 44706701933, read Mercury's next error (`grep Mercury` in the USB log).
3. Root cause of the catalog corruption is unknown (B-tree code would panic before writing a bad node, UFS
   strategy is locked): candidates are a device-level bad write (2121 checks) or memory corruption.
4. Wi-Fi: phone resets right after `mission mode on` / CE rings at 0xf0000000.

## 2026-11-20 night — texture-phi Metal installed; 2121 image packed

- Both CIs from the handoff succeeded: Metal `44706701933` (6dce3a5) artifact `14616085754`, 6/6 files match
  build.json; kernel `44707209045` (ad4cbb2, xnu 2121) artifact `14617185412`, kernel SHA-256 `7392a6b7...b443`
  matches SHA256SUMS (both in ignored `research/ci-*`). `gh` is not installed here: use `tools/flow/ghauth.py`
  with `ghauth.API = ".../repos/ssttnd/ios26-a71"`. adb is `misc\misc\71stuff\Minimal ADB and Fastboot\adb.exe`.
- Phone was in TWRP with mercuryonly on boot (readback 23eebb59 OK). Wrote `build/a71-ios26-metal-texphi.payload`
  (9 entries) VERIFY OK `2b15803f9dbae98722abf4800ccbcf598354eb950ae48277866e9be23ff1277b`, `twrp reboot system`.
  USB log `logs/usb-ios26-texphi.txt`: payload `finished 9/9 errno=0`, Metal published.
- Packer recipe for mercuryonly (repack differs only in the ADT random-seed, by design): `a71-pack-ios26.py
  --shim research/a71-boot-before/kernel --dtb research/a71-boot-before/dtb --product-adt build/a71-ios26-n104.adt
  --touch --keys --adreno-firmware ../ios-a71/research/a71-firmware --metal --payload --cpufreq --usb
  --rtcoff 1778420636 --dtlog MercuryPosterExtension --fb-hz 30 --fb-scale 2`.
  `build/a71-ios26-mercuryonly-2121.img` = that with the 2121 kernel, SHA-256 `3a3f0342...77be5`. Not flashed.
- texphi boot: the texture-phi refusal is gone. Next Mercury refusal: `a call passing a pointer chosen at run time
  as argument 14` (translate_callee). Fix 9e38959 (in ios26-image-write-levels.patch, generator
  `research/ios26/make-image-level-patch.py`, now tracked with -f): the call is split by nir_goto_if on the choice,
  one specialised call per side, join block after (unstructured CFG, like the switch lowering). Metal CI
  `44788805733` succeeded, 6/6 match; package `build/a71-ios26-metal-callsplit.payload`
  `11d46130ae547cf008c4e3bfecd6aec6ad78318bd6852d2bb4b000bb8f63ea8b`. Not written.
- Owner asked for fewer one-error-per-flash rounds. Plan: donor's offline `air2nir --report` (host build) over every
  metallib, giving all refusals at once. All 210 AIR metallibs of the reference root extracted to ignored
  `research/metallibs/` (index.txt maps numbers to paths; 31 more are GPU binary archives, skipped). Building
  host Mesa + air2nir in the local VM (`research/root-vm/start.py`, new overlay disk, ssh port 2227, use a fresh
  known_hosts: the host key changed). Donor sources under research/ios26 are CRLF: convert to LF before git apply
  on Linux. QuartzCore's glass shaders are not on disk as .metallib (embedded in the dyld cache): carve MTLB
  containers from the cache next, then audit them for approximations (glass vanishing has no refusals).
- **Offline air2nir report done** (host build in the VM: `~/w/work/build-host/src/compiler/air/air2nir`, Mesa
  25.0.7 + donor + blur + levels patches incl. 9e38959, `-Dgallium-drivers=` is enough for air2nir). Whole root:
  9144 modules translate, 14947 refused, mostly irrelevant (8988 air.visible library functions, ray tracing,
  tessellation, imageblock).
  - Mercury (`research/metallibs/0018.metallib`): 29/44 translate. **All space::* (the selected poster) and all
    fluidity::* (stock iOS 26 wallpaper) translate** with 9e38959, so call-split should unblock their shaders.
    Still refused (other Mercury posters): Ajisai/Jurin frag "an externally initialized variable that is not a
    function constant", Flocon colour frag "a struct where a number belongs", shippou compute stores function
    pointers in memory ("function value used before it is defined"), tori::four vertex "array where a number
    belongs".
  - CoreAnimation glass: `/System/Library/Frameworks/QuartzCore.framework/default.metallib` is a fat file (cafebabe);
    its first MTLB at +48 (1,552,128 bytes) is CA's AIR. Carved to ignored `research/metallibs-wrapped/w0000_0.metallib`.
    173/189 translate; the 16 refusals are all imageblock tile shaders. Every glass/blur shader translates (glass_
    background*/foreground*, variable_blur*, downsample*, narrow_blur*), with no approximation note. Glass samples
    the blur chain with an explicit level (txl) through an inline sampler: linear/linear/mip linear, lod 0..65504,
    decoded correctly. setVertexBytes/setFragmentBytes copy at once; viewport and scissor are applied
    (air_metal.c ~7086, rasterizer scissor=1). So the vanishing glass is NOT a translation problem.
- 0b083bf adds GLASSSTAT (always on, no file): once a second each process logs `GLASSSTAT ... draws N glass_bg
  N glass_fg N blur N`. With the owner opening CC and pressing buttons, this tells whether CA stops sending glass
  draws when it vanishes (CA's own choice, e.g. late frames: swap_wait_timeouts 674 in a boot) or keeps sending
  them (our rendering). Combined Metal CI `44791373178` (call-split + GLASSSTAT) building.
- CI `44791373178` OK, 6/6. Phone was in TWRP, boot mercuryonly (23eebb59) verified; wrote
  `build/a71-ios26-metal-glassstat.payload` VERIFY OK `9ae80ea0...b32eb`, rebooted. Pitfall: the logger from the
  previous boot (a71-usblog.py, appending to `logs/usb-ios26-texphi.txt`) still held COM7, so this boot is in that
  file from line 13338 (copy `logs/usb-ios26-glassstat-part.txt`). Stop old loggers before starting a new one.
  Payload 9/9, Metal published. Mercury: the argument-14 refusal is gone; next refusal (render pipeline)
  `a phi of pointers one of whose operands is itself a pointer chosen at run time`. Not seen offline even with all
  function constants = 1 (VM air2nir has a local `AIR2NIR_FC_ONES=1` sweep), so it comes from a specialisation or
  another library. Fixed generally in a871a6b (phi operands flattened to leaf places; the edge stores a bcsel
  index); offline corpus: that refusal 32 -> 0, +6 modules translate, no regressions; Metal CI `44794161842`.
- GLASSSTAT in that boot (backboardd, per second): CoreAnimation sends glass all the time while the UI is used:
  glass_bg 150-730 and blur 30-290 per second, total draws 3000-6700 per second. Owner: glass DID vanish in that
  boot, so CoreAnimation keeps sending glass draws and the fault is in our rendering.
- 24d92d5: periodic draw log (`/var/local/sweet-native-drawlog-every` = "SECONDS DRAWS PROCESS", read once at
  process start; installed at mount, no delayed package). Metal CI `44794565128` OK 6/6; package
  `build/a71-ios26-metal-glasstrace.payload` (bundle + that file = "30 1200 backboardd") VERIFY OK `a4d7ab9f...e108`,
  boot mercuryonly unchanged. Boot: payload 11/11, `DRAWLOG every 30 s, 1200 draws`; USB log
  `logs/usb-ios26-glasstrace.txt`. Owner: bigger clock, wallpaper black (no glass test result yet).
- Mercury now builds every pipeline (no refusal). Black wallpaper causes in the log: (1) `colour attachment 0 asks for
  a multisample resolve ... this driver resolves nothing` (~250x): Mercury renders, resolves into a resolveTexture,
  and the driver never resolved, so the shown texture stayed black; (2) unimplemented blit
  `copyFromTexture:sourceSlice:sourceLevel:toTexture:destinationSlice:destinationLevel:sliceCount:levelCount:`.
  fa83a3d: resolve queued at render -endEncoding as a GPU pipe->blit (rwa_texture_resolve, in order at commit), and
  the slice/level-count copy. Applies; not compiled locally. Metal CI `44796529125`.
- Glass trace boot (`logs/usb-ios26-glasstrace.txt`, 5 windows; rejoin `|backboardd|` pieces before parsing): every
  window has 55-95 glass_background draws; each samples (slot 3, source_texture) a blur texture that
  variable_blur_downsample rendered just before; no draw failed. Some of those blur textures report
  mipmapLevelCount 0 (texture made with 1 level). Which window was the vanished state is unknown (no marker).
- Resolve build CI `44796529125` OK, installed (`build/a71-ios26-metal-resolve.payload` `1328dc41...c6ee`), boot
  mercuryonly; payload 9/9, log `logs/usb-ios26-resolve.txt`. Resolve/blit messages gone. Owner: still no wallpaper,
  glass still vanishes (no volume-key markers in the log).
- Wallpaper cause now: Mercury never draws (no GLASSSTAT line from it): `no drawable: interface: Metal format 53 /
  IOSurface 0x42475241 (207x448 pitch 832) is not a supported linear import` (redwooddrawable.m). 9869ff6 lets
  R32Uint/Sint/Float view a 4-byte BGRA/RGBA IOSurface, and logs textures created with mipmapLevelCount 0 (first 16,
  with descriptor class). Metal CI `44798290743`.
- Drawable fix CI `44798290743` installed (`build/a71-ios26-metal-drawable.payload` `8fc24515...577f`, includes the
  trace file "10 800 backboardd"), log `logs/usb-ios26-drawable.txt`: payload 11/11, drawable error gone. Next
  Mercury stop: `the dispatch failed: VTMTSComputeFunction1x1 writes texture 0 and that texture was made without
  MTLTextureUsageShaderWrite` (VideoToolbox writes a CVMetalTextureCache IOSurface texture). cde0f53: an imported
  IOSurface is writable when the GPU can bind its format as an image. Metal CI `44800087775`.
- In the resolve boot, marker presses were all `SWEET KEYS: key=1` (= volup per tools/a71-dbg.py KEYS); key=2
  (voldown) never appeared. GLASSSTAT between/after the presses: 130-470 glass draws/s, so CoreAnimation keeps
  drawing glass while it is invisible.
- **xnu 2122** (97d2aeb): USB ACM bulk OUT bytes are scanned for "a71:recovery" / "a71:reboot" / "a71:bootloader";
  a kernel thread calls sweet_reboot_set_mode + reboot_kernel(RB_AUTOBOOT). sweet_reboot_init now also runs on
  samsung,a71 (before it returned early: only xiaomi,sweet), so restarts on the A71 now go through
  sweet_reboot_restart (UFS flush, PON spare 0x88f, IMEM 0x146aa65c = 0x77665502 for recovery, PSCI reset).
  Untested. Kernel CI `44799888353`. PC side: tools/a71-usblog.py opens COM read+write and sends the content of
  `logs/usb-command.txt` once (e.g. `a71:recovery`). Restart the logger to get the new code.
- Glass marker test on the drawable boot (`logs/usb-ios26-drawable.txt`): one volup at line 19995 = "glass gone".
  For ~10 s after it CA sent 130-330 glass draws/s, then the screen went static (~130 draws/s, glass 0): the
  vanished picture is the result of those glass draws (trace window at line 20159). Window contents look like the
  windows where glass was visible: variable_blur_downsample -> glass_background(_sdf)_no_bleed, every pass has two
  colour attachments (80 BGRA8 + 115 RGBA16F, same size). No visible-state marker yet.
- 8c577e4 TEXSTAT: for each logged glass_background draw, the slot-3 blur texture is read back per level (mean
  BGRA, % alpha 0). Superseded Metal CI 44800087775 cancelled; new Metal CI `44800819116` (IOSurface write +
  TEXSTAT).
- 2122 first CI failed (two printf strings broken by a real newline from the generator script); fixed in de31684,
  kernel CI `44802195088`.
- TEXSTAT boot (`build/a71-ios26-metal-texstat.payload` `b76f7731...c52c`, log `logs/usb-ios26-texstat.txt`): blur
  textures sampled by glass are NOT empty: after the "gone" marker uniform dark grey (~39,39,39,255), earlier up to
  130 grey; at boot black (black wallpaper). So the blur chain works; glass over a black/dark backdrop may simply
  be near invisible, or glass_background output is wrong. Fix the wallpaper first.
- Mercury: no more refusals, but every compute dispatch was dropped: `207x448x1 threads do not divide into groups
  of 32x32x1 ... partial-group support` (dispatchThreads, VariableBlurrer/VTMTS/space). freedreno ignores
  pipe_grid_info.last_block. 38c5652 rounds groups up (extra edge threads; Adreno drops OOB image/IBO stores).
  Metal CI `44802843341`.
- Partial-group Metal (CI `44802843341`, `build/a71-ios26-metal-groups.payload` `35e340b1...30f9`) installed: no more
  dispatch refusals. Mercury still draws nothing: RunningBoard refuses its rendering assertions ~2500x, "Assertion's
  invalidation time is in the past". Cause: userland clock is 1969-12-31 (epoch + uptime). 2108 sets the calendar
  from the PM6150 RTC early, then IOKitInitializeTime() waits up to 30 s for IORTC (none here) and
  clock_initialize_calendar() overwrites it from PEGetUTCTimeOfDay. **xnu 2123** (fc2dff8): re-read the RTC right after
  clock_initialize_calendar, IORTC wait 30 -> 2 s on sweet boards. Kernel CI `44805072035`.
- **xnu 2122 verified on the phone.** `build/a71-ios26-2122.img` (CI 44802195088 kernel `2222d86c...b51d`, mercuryonly
  options) readback `d7ab4015...e410`. First boot hung after `SWEET EARLY 9` (red shim screen, no USB; the known random
  first-boot fault), second boot fine: `SWEET REBOOT: ... IMEM mapped, PON spare write ready`. Writing `a71:recovery` to
  `logs/usb-command.txt` (new a71-usblog.py running) -> `SWEET USB: host asked for a reboot into recovery` and TWRP came
  up by itself. The PC can now go iOS -> TWRP without the owner.
- **2123 verified**: CI `44805072035` kernel `e80ab708...a754`, `build/a71-ios26-2123.img` readback `f6679f41...c8b0`,
  booted first time. Userland time now correct (os_log 2026-11-20), RunningBoard "invalidation time in the past" 0
  (was ~2500). Owner: time correct, lock-screen clock smaller, still no wallpaper. Mercury now runs its compute
  (dispatchThreads rounded up) with no Metal errors, but issues no render draws: only 2 command buffers completed
  in 25 s, render session active ("Extending render session ... ScreenWake"). It waits on something (guess: display
  link / CAMetalLayer drawable delivery). Not identified.

## 2026-11-21 ~01:10 — HANDOFF (owner out of tokens)

Phone state: boot = `build/a71-ios26-2123-sample.img` (2123 kernel, mercuryonly options minus dtlog, plus
`sweetsample=MercuryPosterExtension` every 20 s), readback `a5744063...361d`, rebooted into iOS; USB logger was
appending to `logs/usb-ios26-2123.txt` (stopped at handoff; no `SMP MercuryPoster` lines had arrived yet, the
sampler starts ~90 s after process start). Installed Metal: CI 44802843341 (38c5652: partial groups + everything
before; payload `35e340b1...30f9`). Root has `/var/local/sweet-native-drawlog-every` = "10 800 backboardd".
Plain image without sampling: `build/a71-ios26-2123.img`.

Next:
1. Wallpaper: restart the logger, read `SMP MercuryPosterExtension[...]` lines, symbolicate with
   `tools/sweet-crash.py research/ios26/dsc/dyld_shared_cache_arm64e ROOT` (ipsw at research/ipsw-cli/ipsw.exe) to see
   which thread waits where (display link? nextDrawable? MTLSharedEvent?). Then implement what it waits for.
2. Glass: TEXSTAT shows the blur source is fine; recheck once the wallpaper draws (glass over black looks empty).
   If it still vanishes, compare glass_background output (read back the drawable region) between marker states.
3. Commit pending: none. All work is pushed on `codex/a71-settings`.
4. First boot after a TWRP write still sometimes hangs early (red shim, after SWEET EARLY 9): reboot once.
- Pitfall: in bash heredocs `\\n` reaches Python as `\n` (a real newline in C strings). Use raw strings or chr(92).
- Marker protocol for the next glass test: Volume Up when glass is gone, Volume Down when visible (`SWEET KEYS:
  key=` lines land in the same USB log as the 30 s draw-trace windows).

## 2026-11-21 — Mercury stack sampler corrected

- Local `codex/a71-settings` and GitHub were both at `45fdca4` at the start. Restarted the USB logger in a
  hidden process, writing `logs/usb-ios26-2123-resume.txt`. On the old diagnostic boot the `SMP --- sample`
  ticks appeared without Mercury stacks. `proc_name()` returns `p_comm` (`MercuryPosterExt`), and the sampler
  compares exact names. The USB log shows the short name in `SWEET VMPROT` messages for Mercury.
- Built `build/a71-ios26-2123-mercury-stack.img` using the SHA256SUMS-verified kernel from CI `44805072035`,
  `--sample MercuryPosterExt --sample-interval-ms 5000` and package replay disabled. The PC sent `a71:recovery`.
  TWRP verified the previous 22,478,848-byte image at `a57440635b7e664d1b259aef1bbe6c85580fe5fb392388bf03c09473ec85361d`,
  then wrote and verified only `boot` at `b9ff188c62db00977038765316d36a646b1aee4250bce70529a8c5c429a8e222`.
  Requested system reboot. This test still uses the installed Metal from CI `44802843341`.
- Boot succeeded on the first attempt. USB confirmed the requested sampler and captured 40 snapshots for each
  of two Mercury processes. No kernel panic, `hfs_swap_BTNode` error or package replay in the captured boot.
  The known `hfs_cnode.c:946` warnings still appear.
- Symbolicated the shared-cache PCs and matched the bundled Mach-O call sites. The active Mercury's main
  thread waited in `__psynch_mutexwait` for samples 8–13 (at least 25 s), first in
  `-[SweetNativeMetalCommandQueue device]`, then in `-[SweetNativeMetalTexture width]` called from
  `copyFromTexture:...sliceCount:levelCount:`. These methods take the global `nativeObjectLock`. During part
  of that interval a VideoToolbox thread was in `-[SweetNativeMetalCommandBuffer commit]` through
  `rwa_dispatch_buffers`, with the backend waiting in `pthread_cond_wait`. By sample 14 the main thread had
  returned to the normal UIKit run loop. This shows transient Metal contention, with no evidence yet that it
  accounts for the persistent black wallpaper. The other Mercury process's main thread stayed in UIKit's run loop.
- Phone remains on the verified `2123-mercury-stack` boot. The logger is still appending to the ignored USB log.
  The 40-sample window is exhausted. For the next wake-to-wallpaper test, capture Mercury's `sweetdtlog` alongside
  stack samples and correlate the first render session with backend dispatch latency and completion. Glass has
  not been retested. No new kernel or Metal CI was dispatched.

## 2026-11-21 — combined Mercury os_log and stack trace

- `d0c1f63` is on `origin/codex/a71-settings`. `WORKFLOW.md` now requires pushing each commit and continuing
  authorized work without waiting for another request.
- Combined `--dtlog MercuryPosterExtension` with `--sample MercuryPosterExt --sample-interval-ms 5000`.
  The initial command line was 614 bytes (shim limit: 607); removed `sweetfb_flip=0` from the packer after
  verifying XNU defaults to zero in `SweetFramebuffer.cpp`. Kept the same verified kernel (CI `44805072035`),
  30 Hz setting and no package replay. TWRP wrote and verified only `boot` for
  `build/a71-ios26-2123-mercury-correlate.img` (22,478,848 bytes), SHA-256
  `004c6ceaf427149a51b135f02b87eb5621ce10a797cb48d7d37f44f4cc42c874`. Requested system reboot.
  New USB log is `logs/usb-ios26-2123-correlate.txt`.
- The owner reported a panic on the first boot. Windows saw neither A71 USB serial nor TWRP ADB, and the
  new USB log was empty. The older first-boot fault is a possibility; the panic details are unconfirmed.
  Compared the packed command lines: the only differences are removal of `sweetfb_flip=0` and addition of
  `sweetdtlog=MercuryPosterExtension` (599 bytes total). Asked the owner for one physical restart. If the
  second boot panics, collect the displayed panic or TWRP log before changing the image.
- The owner restarted the phone once and confirmed iOS booted. USB independently confirmed both boot arguments,
  the sampler output, Metal startup, and framebuffer `flip=0`. `SWEET RTC` set the calendar twice; RTC
  `1795206000` corresponds to 2026-11-21 01:20:00 +05:00, consistent with the host boot time.
- Mercury extended render sessions on wake and unlock and reported two successful levelset captures. That
  reports capture completion; the log gives no evidence about the captured pixels. No Mercury `GLASSSTAT`,
  `dispatch failed` or GPU fence failure in this capture. The first three `FinishRender` assertions were
  acquired; around 12:21:15 -0800 assertion 3 was invalidated (reason 4), then assertion 4 and subsequent
  requests were rejected as `Assertion's invalidation time is in the past` (over 4,600 errors with the
  calendar already set). The first main-thread sample of the active Mercury showed `__psynch_mutexwait`;
  subsequent samples included `_mach_msg2_trap` and `_writev`.
- Symbolicating the earlier Metal artifact's `rwa_dispatch_buffers` at return offset `0x87dc` puts the
  condition-variable wait in `compute_state_for()` calling `get_compute_state_info` to query the compiled
  variant. That ties the earlier Metal lock contention to a compile-time query. The combined trace shows
  a separate expired-deadline loop after the first captures. Next, correlate deadlines across wake/unlock,
  and trace whether the captured background pixels are nonzero before changing the renderer.
- Phone is running the verified `2123-mercury-correlate` image. The hidden logger remains active. The Metal
  bundle is still CI `44802843341`; no CI dispatched in this session.

## 2026-11-21 — cache compiled compute variants

- Continued logging showed three `VTMTSComputeFunction1x1` pipeline creations alongside frontend command
  windows with 23.74, 21.63 and 16.77 s of encode time, zero render draws, and 37, 24 and 6 ms of finish time.
  Combined with the symbolicated `get_compute_state_info` wait, this points to real CPU compile latency before
  GPU execution. It is still unverified whether eliminating repeat compilation restores the wallpaper.
- `e8aa89a` is pushed. The Metal backend retains eight recent compute variants per Gallium context. Reuse
  requires an exact serialized NIR match after function specialization and baking in the threadgroup size.
  Pipeline references keep evicted states alive; keys over 2 MiB and failed compiles are not retained.
  This does not speed up the first compile of a new variant.
- Verified the Metal patches apply in CI order and the resulting Mesa backend passes a host C syntax/type
  check. iOS Metal CI `44811566296` is building `e8aa89a`. Phone still runs the previous verified bundle.
  Test the completed artifact for cache hits, Mercury encode times, and whether the wallpaper draws.
- An isolated host test called the actual cache code with a mock Gallium context and NIR. It passed serialized
  NIR reuse across independent pipelines, a miss for a different group size, rejection above the device limit,
  survival after eviction while still referenced, and exactly one deletion per created state. It did not
  execute GPU work. Device installation requires confirmation because the bundle is on the iOS root.
- CI `44811566296` succeeded for `e8aa89a`. Artifact `14668201081`: all six bundle hashes matched
  `build.json`, and the backend contains the reuse diagnostic. Owner authorized replacing the bundle.
  TWRP verified `build/a71-ios26-2123.img` on `boot` at
  `f6679f41d1c0906084c11cecd818c6ca14563a7fa32db4db266bd6f1eb4ec8b0`; the image enables install at mount.
  Wrote `build/a71-ios26-metal-compute-cache.payload` (9 entries, bundle only) and verified readback at
  `54778591432f53c461df3a987177e716a2faee2a7c3b848b81b2f7b39f2c2f15`. Requested system reboot and
  captured USB in `logs/usb-ios26-metal-compute-cache.txt`.
- Phone booted on the first attempt; payload `finished 9/9 errno=0 sync=0 clear=0`, then Metal published.
  Mercury's first encode took 17.78 s. Its next VideoToolbox pipeline logged a cache hit on
  `VTMTSComputeFunction1x1 (1024x1x1)` and encoded in 0.100 s, with 0.005 s finish time. Draws were still zero
  in both windows. The owner initially saw black after two lock/unlock cycles, then reported that wallpaper
  appeared but did not look like the iOS 26 wallpaper.

## 2026-11-21 — Mercury 10-bit drawable and cold compile fixes

- The cache boot exposed 18 `no drawable` refusals for Metal format 94 with IOSurface `0x6c313072` (`l10r`),
  followed by frame drops. `6e98f6d` adds that exact drawable pair, mapping BGR10A2Unorm to
  `PIPE_FORMAT_B10G10R10A2_UNORM`. The existing pitch, dimensional and import checks still apply.
- Offline `air2nir` reproduced the failed static initializer in VideoToolbox's `VTMTSComputeFunction1x1`.
  The evaluator lacked the unsigned-boolean-to-float AIR intrinsic and constant `switch` support.
  `4431bc2` adds both and reuses the translator's switch case selection. Local pinned VideoToolbox AIR:
  VTMTS fell from 49,134 NIR instructions to 4,264 with constants set to zero, and 7,114 with ones.
  All 10 functions translate in the baseline and both new runs. Actual cold GPU compile time is unverified.
- Both commits are pushed. Verified the complete patch order on the donor. CI `44813311915` builds both fixes
  on `4431bc2`; requested cancellation of superseded drawable-only run `44813058465`. The phone still runs
  the cache build from `44811566296`. The same approved bundle installation is needed to test the combined build.
- The cache boot selected at least one `space::` pipeline. The log has no evidence that the stock `fluidity::`
  wallpaper was selected during the test. Also observed four fragment specialization failures in the look
  preview (`uber-*` and `plane_color-*`, `unsupported constant type or value ABI`). The current diagnostic
  combines unsupported types and method ABI failures, so the specific mismatch remains unknown.
- Offline before/after sweep on 211 libraries (including QuartzCore): translation outcomes unchanged,
  9,323 successes, 14,957 refusals and 77 modules without a translation result. QuartzCore remained 173/189.
- CI `44813311915` succeeded for `4431bc2`, artifact `14668532613` verified 6/6 against `build.json`.
  Superseded `44813058465` cancelled. TWRP verified the existing `f6679f41...c8b0` boot image and left it
  in place. Wrote only the approved bundle package `build/a71-ios26-metal-mercury-drawable.payload`, readback
  SHA-256 `d4e84d4777b1e4be369923d00158db49448b8127a2e7c22b39b63c3505d7cfb1`. Requested system reboot.
  The new USB capture is `logs/usb-ios26-metal-mercury-drawable.txt`.
- Boot succeeded, payload `finished 9/9 errno=0 sync=0 clear=0`, Metal published. The first Mercury window
  (two commands, no draws) took 156,491 µs encoding and 3,767 µs finishing, compared with 17,780,529 µs and
  6,728 µs on the cache-only boot. Mercury reports initializer evaluation, and no expired-deadline errors
  through the first capture. A local Mesa unpack test confirmed the `l10r` bit masks decode to B, G, R and A.
  On the owner's preview test Mercury and backboardd both reached `l10r` format 94 texture imports without
  previous `no drawable` errors. Owner reported all previews black. Mercury repeatedly rejected the
  `uber-*`/`plane_color-*` fragment function specialization and logged unsuccessful look snapshots.

## 2026-11-21 — wider function constants for the wallpaper preview

- `ef3a733` carries packed 96- and 128-bit `float3/4`, `int3/4` and `uint3/4` constants from Metal through the
  AIR specialization table, static initializer interpreter, and NIR vector loads. The failure diagnostic now
  distinguishes Metal datatype, method ABI, and missing key or data. The previous combined 64-bit error did not
  identify which case caused the owner's preview failure. On-device confirmation remains pending.
- Verified the complete patch series applies. Local Mesa backend C type check passed. A host test passed distinct
  nonzero lanes through 96- and 128-bit NIR loads and the static initializer byte reader, including the bounds
  check. CI `44814681485` is building `ef3a733`. Phone still runs the verified `4431bc2` bundle and boot image
  `f6679f41...c8b0`; capture `logs/usb-ios26-metal-mercury-drawable.txt`.
- CI `44814681485` succeeded; artifact `14668654726` verified 6/6 files. The existing boot image still matched
  `f6679f41...c8b0` in TWRP. Wrote and verified bundle-only package `build/a71-ios26-metal-wide-constants.payload`,
  SHA-256 `98db2cd1a3ed1d101aee20d65fed1a8f6753da875e40f20e306155695f8e04c9`. iOS booted, package installed 9/9
  with errno=0, Metal published. Capturing `logs/usb-ios26-metal-wide-constants.txt` while the owner retests the
  same preview.
- In the retest the previous constant and ABI errors were absent. Mercury issued actual draw calls (one
  window: 8 commands, 14 draws), but the owner still saw a black preview. The remaining recurring failure was
  `path_distance-kba6pa7jbmhia3`: a pointer phi rejected because an incoming operand had not yet been translated.

## 2026-11-21 — path-distance pointer loop

- Reproduced the same refusal offline in `path_distance_vertex` from local `0180.metallib`. Its loop advances
  a pointer within one bound buffer and a second phi carries the resulting offset to the exit.
- `e124390` lowers pending buffer pointer phis to 32-bit byte offsets and validates the buffer identity on all
  reachable incoming edges once translated. Pointers that change buffer bindings still fail. Offline the vertex
  now translates (775 NIR instructions) with constants set to zero and to ones; the fragment still translates.
  Pushed the commit and dispatched iOS 26 CI `44815994187`. Real GPU output is unverified.
- Corpus comparison showed the loop change adds 175 translations and does not lose any working ones.
  It also exposed an earlier regression from unlocking wide constants: `primitive_coverage_fragment` in the
  same library switched from a clean refusal to a Mesa assertion. The inliner requires helper returns
  lowered first. `be206bc` orders `nir_lower_returns` before `nir_inline_functions` after CFG structuring.
  Offline `primitive_coverage_fragment` now translates alongside `path_distance_vertex`. CI `44816642930`
  builds both fixes; loop-only run `44815994187` was cancelled before installation.
- Final local corpus comparison (211 libraries) added `primitive_coverage_fragment` and lost no translations.
  Final totals: 9,521 translations, 14,759 refusals, 53 pre-existing aborts, and 24 non-applicable modules.
- CI `44816642930` succeeded on `be206bc`; artifact `14669917019` verified 6/6. TWRP verified and kept the
  existing `f6679f41...c8b0` boot image. Wrote bundle-only `build/a71-ios26-metal-path-distance.payload`,
  readback SHA-256 `7a934ab639773f6482db717af9ff104546204a9c7f8664a2f7b51ac98e445980`, then rebooted.
  USB capture `logs/usb-ios26-metal-path-distance.txt`: boot succeeded, install 9/9 with errno=0, Metal published.
  Asked the owner to check the same preview while monitoring for errors and actual draws.
- The owner still saw a black preview. `path_distance_vertex -> path_distance_fragment` linked and issued
  draws on the device. The remaining repeated refusal changed to `accumulator_color` with
  `interface: an air.render_target input without a target`.

## 2026-11-21 — specialized framebuffer targets

- Local accumulator AIR confirmed both the fetch input and color output use a global reference in place of
  their literal attachment number. A static initializer extracts a lane from the wide shader-state constant
  to choose attachment 0 or 2. `2d5c0ec` evaluates the specialized metadata before assigning shader I/O,
  leaves inline sampler assignment after explicit resource bindings, and handles vector lane extraction.
- Local `accumulator_color_fragment` now translates. A nonzero test independently verified fetch mask `0x6`
  and three color slots for attachment 2, versus mask `0x3` and two slots for attachment 0. Other accumulator
  functions also translate except the pre-existing visible-function-reference limitation in `accumulator_custom`.
- Pushed the fix and dispatched iOS Metal CI `44817972400` on `2d5c0ec`. The phone is still on Metal
  `44816642930` and boot `f6679f41...c8b0` until the new artifact is ready.
- Local 211-library before/after run gained 16 successful translations, including `accumulator_color_fragment`,
  and lost none. Pre-existing abort and non-applicable counts did not change.
- CI `44817972400` succeeded for `2d5c0ec`; artifact `14670890459`, six hashes verified. TWRP verified the
  existing `f6679f41...c8b0` boot. Wrote `build/a71-ios26-metal-framebuffer-target.payload`, SHA-256
  `aabbeeba5504b1fb1316420ba131cbb47b1ff655c1c110de780c341db2b166d4`, and verified readback. iOS booted,
  installed all 9 entries with errno=0, and published Metal. USB capture
  `logs/usb-ios26-metal-framebuffer-target.txt` is active for the owner's preview test.

## 2026-11-21 — Uber preview shader

- `c904f4f` handles specialized optional inputs/outputs, aggregate phis, computed byte offsets in helper calls, and narrow helper returns. The actual `uber_fragment` translated offline (16,092 NIR instructions). Prior boot linked accumulator_color; owner still saw black.
- CI `44819830656` passed, artifact `14672630199` verified 6/6. At owner's request installed the bundle-only package from TWRP. Verified existing boot `f6679f41...c8b0`, left it in place, and verified package readback `0c3bd315c9cc031d9a83bfd282c65121ec6dc52faab142fe24d679b349f4bc9a`. Requested system reboot. Visual preview not verified.

## 2026-11-21 — Uber on-device retest

- CI 44819830656 bundle applied on the next boot (USB log `logs/usb-ios26-metal-framebuffer-target.txt`, line 50608, payload 9/9 errno=0). Owner confirmed wallpaper still absent.
- Uber vertex/fragment pipeline links, but preview draws repeatedly fail with `uber_fragment reads texture 0 and 0 textures were bound`. Mercury also logs `unable to create heap: 0` and unsuccessful look snapshots. The device frontend's `newHeapWithDescriptor:` currently returns nil. Next isolate whether the failed heap allocation leaves the preview texture unbound, or whether the shader resource list still retains a disabled texture. The causal link is not verified. No new code or device changes in this check.

## 2026-11-21 — MTLHeap for the Uber preview

- Phone was found in TWRP (11:45 local). Pulled the ring: same boot as the Uber retest (ends 13:35 PST, no panic):
  35× `uber_fragment reads texture 0 and 0 textures were bound`, 34× `unable to create heap: 0`, CRASH sig 6 in
  ScreenshotServic, fileproviderd, Photos (not investigated). The donor frontend answered `newHeapWithDescriptor:`
  with nil and both `heap*SizeAndAlign` queries with {0,0}.
- `fafafd0` (generator `make-image-level-patch.py`, regenerated patch): `SweetNativeMetalHeap` hands out ordinary
  device textures/buffers (no shared memory, aliasing is a no-op), conservative sizes (16 B/texel, mip chain,
  64 KiB align; buffers 256), logs `newHeapWithDescriptor: size N -> ptr`, the first heap textures, and any
  unanswered heap selector (returns zero instead of abort). Series verified on the pristine donor (local donor
  copy already contains mip-views: reverse it first). Not compiled locally (needs the iOS SDK).
- Metal CI `44877334898` dispatched on `fafafd0`. Guess, not verified: the unbound texture is the heap texture.
- CI `44877334898` succeeded on `fafafd0`; artifact `14696104346`, 6/6 hashes match `build.json`, frontend contains the
  new heap log string. TWRP: `boot` still `f6679f41...c8b0` (kept). Wrote bundle-only
  `build/a71-ios26-metal-heap.payload` (9 entries), VERIFY OK `1586fd89d2af460223e5c1fec963c9956fd7fd382b03306f1c6100172d6e8d9f`.
  `twrp reboot system`; USB log `logs/usb-ios26-metal-heap.txt` (background logger).
- Boot OK on the first try: payload `finished 9/9 errno=0`, Metal published. **backboardd** (not Mercury) created two
  12,582,912-byte heaps and allocated format-80 (BGRA8) textures from them (28x28 .. 80x38); no unanswered heap selector,
  no `unable to create heap` so far, no backboardd/SpringBoard crash. MessagesBlastDoor sig 5 crashes also existed on the
  previous boots (12 in framebuffer-target). Mercury preview not yet opened in this boot: the owner's visual test is pending.

## 2026-11-21 — heap boot: big clock, still no wallpaper

- Owner on the heap bundle: lock-screen clock now large (as intended), wallpaper still absent.
- `logs/usb-ios26-metal-heap.txt`: Mercury (PID 300) selected the `space::` poster (pipelines rasterizeArc/Background/
  Cylinder, compute updateCylinderVertexPositions, VariableBlurrer, VTMTS), imported its drawable IOSurface 24
  (`&BGA` 828x1792), dispatched compute and took extended rendering assertions. No Mercury errors besides two
  `scratch load stays` notes; no uber/heap errors (the look editor was not opened this time). No Mercury GLASSSTAT
  line (it prints only on a draw after a 1 s window, so a single burst is not reported).
- backboardd draw trace (`10 800 backboardd` already on the root) composites a full-screen `80:828x1792` texture
  through `PBGRABsovXm_TimgA2Xhf_Isrc` (375 of 3657 traced draws). Guess: that is the wallpaper layer.
- `925da4b`: draw trace reads back (TEXSTAT mean/clear %) any sampled texture >= 600x1200 (24 max per process),
  with the texture's IOSurface pointer. Metal CI `44878166112` building.

## 2026-11-21 — wallpaper snapshot is black; Mercury encodes no draws

- TWRP read (new `hfsls` walk, read-only) of Mercury config `2BF923B3...` `versions/1`: `RuntimeSnapshot-lock.atx`
  16,392 bytes = one ATX `FILL` block of zeros; `RuntimeSnapshotColorStatisticsMetadata-lock.plist` averageColor
  a=1 only (black), contrast/saturation 0; created 06:59:27Z in the heap boot. Copies in ignored `research/wall/heap/`.
  So Mercury's own output is black; not a compositing problem. Owner: lock screen and preview both black.
- Installed `build/a71-ios26-metal-layerstat.payload` (CI `44878166112` bundle + drawlog-every "10 1500
  MercuryPosterExtension"; original "10 800 backboardd" saved in `research/wall/heap/drawlog-every.orig`),
  VERIFY OK `e99656c0...`, 11/11 errno=0. Mercury: `frontend window_ms=193092 commands=2 draws=0` (two VTMTS compute
  buffers), DRAWLOG never armed (no draw call at all), drawables 24-27/43 (`&BGA`) imported, 178x "We don't have a
  location / guess at solar position" (frame loop alive), no driver refusals.
- Flashed `build/a71-ios26-2123-mercury-stack.img` (b9ff188c..., VERIFY OK; no payload, no dtlog). 40 samples of
  two Mercury PIDs (284, 300): every thread static; main thread idle in the UIKit run loop, others in cvwait or
  workq. Not hung: nothing asked it to render during 90-290 s (screen state unknown).
- Mercury binary (from the local root image) uses CADisplayLink, nextDrawable, supportsFamily. Profile 0 claims
  Apple1/Common1 only; iOS 16 showed metal_profile=3/5 abort backboardd. `0abc4b7`: `-supportsFamily:` logs each family
  per process and `/var/local/sweet-mtl-families` ("PROCESS FAMILY..." lines) answers YES for that process only.
  Metal CI `44879831350` building. Phone is on boot `b9ff188c...` (stack image); return to `f6679f41...` for packages.
- CI `44879831350` succeeded on `0abc4b7`; artifact `14697497138` 6/6. TWRP: restored boot `build/a71-ios26-2123.img`
  (VERIFY OK f6679f41...), wrote `build/a71-ios26-metal-family.payload` (bundle + `/var/local/sweet-mtl-families` =
  "MercuryPosterExtension 1002 1003 1004 1005 1006 3002 3003 5001", iPhone 11 / A13 truthful set), VERIFY OK
  `91add23d...`, installed 11/11. Log: Mercury asks supportsFamily 1001, 1002, **1006 (Apple6)** - previously NO, now YES
  by override; backboardd asks 1001-1009 and still gets only Apple1. No Mercury draws yet right after boot; owner's
  wake/preview test pending.
- Owner on the Apple6 override: lock screen and preview still black. Log (Mercury PID 397): GLASSSTAT 88 draws
  (first Mercury draws in these boots), RenderBox `uber` pipeline now refused 10x: `interface: input
  air.function_constant`. Offline (VM air2nir, RenderBox `0180.metallib`): uber_fragment has constants
  `has_function_table`, `has_coverage`, `floating_point_color`, `extended_color` packed in `_shader_state` (uint4);
  with all 128 bits set the input is `air.visible_function_table` (custom_fn), which the translator had no case for.
  VM-only hack: `AIR2NIR_FC_ALLBITS=1` (with `AIR2NIR_FC_ONES=1`) sets bits and bits_hi to all ones.
- `28993d8`: function-table input = empty resource, `air.get_function_pointer*` = null, call through a pointer =
  zero result (notes logged). Offline uber_fragment all-bits: translate ok, 17,642 NIR instrs (was "a pointer where
  a number belongs"). RenderBox 51 ok / 31 fail and PencilKit 34/0 unchanged. `*_custom_fragment` still fail
  (`custom_fn.MTL_VISIBLE_FN_REF`, a linked visible function, different mechanism). Draw trace: periodic mode arms
  on the first draw; TEXSTAT also reads full-screen colour targets (>= 600x1200). Metal CI `44881050326` building.

## 2026-11-21 — offline sweep before the next Metal build (owner: fix what can be fixed first)

- Cancelled superseded Metal CI `44881050326` (28993d8). VM `air2nir` now has a local-only `AIR2NIR_FC_ALLBITS=1`
  (with `AIR2NIR_FC_ONES=1`): every constant's bits and bits_hi all ones. VM keeps `/tmp/air2nir_old` (sources before
  today) and `/tmp/air2nir_new`, libraries in `/tmp/ml/` (lost on VM restart).
- Mercury's `Space.metallib` is not AIR (binary archive); its `space::` shaders come from `default.metallib` and all
  translate. No translator cause found for the black Space poster; `space::rasterizeBackgroundVertex` reads a 6-entry
  i16 corner table by vertex_id through scratch (stores explicit, looks correct).
- `7339f5d` (on top of `28993d8`): NONE-based loop pointer phis (RenderBox gradients) with a back-edge check, rgb565
  pack/unpack, named global in the externally-initialised refusal. Old vs new over Mercury, RenderBox, VideoToolbox,
  CoreImage, QuartzCore, PencilKit and poster extensions 0015/0016/0029/0233/0238/0240 in three constant modes: zero
  lost; RenderBox +2 (zero/one) and +6 (all bits: uber_fragment, 3 gradients, 2 resolves).
- Still refused (not fixed, other posters / bigger work): Mercury Ajisai/Jurin fragments use externally initialised
  `TEXTURE__ColorRampLut*` globals; shippou compute kernels take a function by value ("function value used before
  it is defined"); tori/Ajisai/Jurin vertex and Flocon fragments hit aggregate-as-number; RenderBox `*_custom_*`
  call linked visible functions (`custom_fn.MTL_VISIBLE_FN_REF`) and `__RB::*` are air.visible library functions.
- Gradient phi with zero constants is still refused (it really moves from an unbound pointer into a buffer).
- Not built yet: owner asked to wait. Next Metal CI must be dispatched on `7339f5d` or later; then install bundle
  (keeps `/var/local/sweet-mtl-families` Apple6 override for Mercury) and test lock screen + preview.

## 2026-11-21 — sweep build on the phone; Mercury command buffers fail; fixes eefd2b4

- CI `44881676138` (80a21c5) succeeded, artifact `14698049298` 6/6. TWRP: boot still `f6679f41...`; wrote
  `build/a71-ios26-metal-sweep.payload` VERIFY OK `69bb3414...`. First boot after the write panicked early (nothing on
  USB: the known first-boot fault); owner restarted once, booted, payload 9/9, Metal published.
- Owner: wallpaper black everywhere (lock screen and home; preview is not the goal). Log: RenderBox `uber` now draws
  (clock/labels, 567x197 etc.), Space poster still 0 draws. 56x `the draw failed: uber_fragment reads texture 0 and 0
  textures were bound` -> 56x Mercury `command buffer error: N, 4, 4`. Also `MESA: error` NIR validation of
  uber_fragment: `invalid src bit size: 1` at `u2u32` of a `flt` (extractelement indexed by a compare). Offline
  sweeps missed both (other constant values; driver-side check).
- `eefd2b4`: backend binds a shared 1x1 zero texture for a declared, unbound, read-only texture slot (logged, max 8)
  instead of failing the draw; translator widens i1 extract/insert indices, shift amounts, GEP indices (now signed per
  LLVM), i1 integer arithmetic and ordered compares. Old vs new: 13 libraries x 3 modes, nothing lost, no crashes.
  air_metal.c gcc syntax check in the VM: no new errors (only the pre-existing environment DRM_FORMAT_MOD_LINEAR).
- Metal CI `44882950660` building.
- CI `44882950660` (eefd2b4) artifact `14698643411` 6/6; payload `build/a71-ios26-metal-nulltex.payload` VERIFY OK
  `7faa73af...`. Pitfall seen: the owner entered TWRP by hand while my `a71:recovery` was queued; the logger
  delivered it on the next iOS boot, which went straight back to TWRP (payload had installed 9/9). Do not queue
  `a71:recovery` when the owner may enter TWRP manually; check `adb devices` first.
- Owner: still no wallpaper. Log: zero-texel fallback works (texture 0/1/3), but 11x `uber_fragment binds a sampler at
  index 16, past the 16 slots` -> every Mercury command buffer still failed. uber declares 2 API + 15 inline samplers.
- `7d454cf`: inline samplers with the same state word share a slot (uber 17 -> 8). Offline: nothing lost (13 libs,
  zero/all-bits); every function of rb/mercury/qc/vt/ci/0064/0015 scanned for texture/image/sampler slot >= 16: none
  (old translator flags uber). Metal CI `44883726021` building.

## 2026-11-21 13:20 — session end: state and next steps

- Final install: CI `44883726021` (7d454cf) artifact `14699335850` 6/6, `build/a71-ios26-metal-sampslot.payload` VERIFY OK
  `2a27dcc9...`, boot unchanged `f6679f41...c8b0` (2123, payload at mount). Booted first try, 9/9 errno=0, Metal up.
- Observed in that boot: no Metal errors at all (no `command buffer error`, no `draw failed`, no `MESA: error`, no
  refusals). Only crashes: MessagesBlastDoor sig 5 (pre-existing, every boot). Owner: wallpaper still empty.
- Mercury: space:: pipelines link, VTMTS compute runs, `frontend ... commands=2 draws=0` and `commands=1 draws=0`; the
  Space renderer never encodes a draw. RenderBox uber did not run in this boot (it draws the lock-screen labels/clock).
  So the remaining cause is not a driver refusal; it is upstream of Metal draws (guess, unverified: Space's
  CADisplayLink-driven render loop never asks for a frame, or a capability query other than supportsFamily makes it
  skip rendering).
- Phone root state now: `/var/local/sweet-mtl-families` = "MercuryPosterExtension 1002 1003 1004 1005 1006 3002 3003
  5001" (Apple6 etc. for Mercury only); `/var/local/sweet-native-drawlog-every` = "10 1500 MercuryPosterExtension"
  (original "10 800 backboardd" saved in research/wall/heap/drawlog-every.orig). USB logger still appending to
  `logs/usb-ios26-metal-heap.txt` (background process of this session).
- Next: (1) sample Mercury stacks right after wake (`--sample MercuryPosterExt`, image 2123-mercury-stack b9ff188c...)
  while the owner looks at the lock screen, to see whether its display-link callback runs; (2) log CADisplayLink /
  CAMetalLayer nextDrawable calls in the frontend; (3) try a simpler poster (Gradient/Photo) to separate "Mercury
  Space" from "any poster". Not fixed: other Mercury posters (Ajisai/Jurin/shippou/tori/Flocon), RenderBox custom fn.
- Commits this session (all pushed, codex/a71-settings): fafafd0 heap, 925da4b layer readback, 0abc4b7 supportsFamily,
  28993d8 function tables + trace, 7339f5d gradients/rgb565, eefd2b4 zero texel + i1 widening, 7d454cf sampler slots.

## 2026-11-22 — Space poster: frame loop without command buffers; commandBufferWithDescriptor:

- Re-read the last heap-log boot (`logs/usb-ios26-metal-heap.txt` from line 152827, Mercury PID 302). Observed: on every
  wake Mercury logs "Making a guess at solar position" once per frame and takes a new drawable (IOSurfaces 24, 25, 26, 27
  in turn), but no frame commits a command buffer: the only Mercury GPU work is one `space::updateCylinderVertexPositions`
  dispatch (3602 threads) at setup and the VTMTS snapshot scaling. No `unimplemented -[...]` line from any process.
- The 2.4 MB `newBufferWithBytesNoCopy` copy is Mercury's KTX staging buffer (filled before the call): not the cause.
- Mercury's binary (extracted from `build/ios26-root-a71-23G90.img` with `MSYS_NO_PATHCONV=1 tools/hfsread.py --dump`,
  scratch only) uses `commandBufferWithDescriptor:`. SweetNativeMetalCommandQueue has no such method, so it falls to
  `_MTLCommandQueue`'s own, which the forwarding log cannot see. Guess (not disassembled): it returns nil like the
  `_MTLDevice` queue stub, and Swift's `guard let` skips the frame.
- `21db73a` (generator + regenerated `ios26-image-write-levels.patch`): `commandBufferWithDescriptor:` returns
  `[self commandBuffer]` and logs calls 1-3 and every 1024th. Metal CI `45026843334` building.
- Phone booted again at about 18:17 local on the unchanged boot `f6679f41...c8b0`; new USB log `logs/usb-ios26-1122.txt`
  (background logger of this session).
- CI `45026843334` succeeded, artifact `14756615484` 6/6. Sent the phone to TWRP from the PC (`a71:recovery`), boot still
  `f6679f41...`, wrote `build/a71-ios26-metal-cbdesc.payload` VERIFY OK `69f616e3...`. First boot after the write hung
  (no USB, known fault); owner restarted, booted, payload 9/9 errno=0, Metal published.
- Result: owner — still no wallpaper. **Guess refuted:** no `commandBufferWithDescriptor:` line at all; Mercury again
  does one `updateCylinderVertexPositions` dispatch and `commands=2 draws=0`. The completion stats show `handlers=0`
  (its two command buffers had no completed handlers). `commands` counts committed command buffers.
- `17b7296`: per-process trace (`/var/local/sweet-mtl-trace` lists process names, 600 lines, thread ids): command buffer
  request/grant (slot wait), render pass target (color0 size/format/load/store), compute encoder, endEncoding with
  draw-call count and clear mask, presentDrawable, addCompletedHandler, waits, commit. Metal CI `45028576809` building.
  Plan: package = bundle + `text:/var/local/sweet-mtl-trace=MercuryPosterExtension`, then wake the lock screen.
- CI `45028576809` (17b7296) artifact `14757201151` 6/6. Owner had reported the preview fully black (earlier it showed
  buttons): PosterBoard aborts sig 6 right after creating a 276x597 BGRA thumbnail surface (4 times in that boot, 10 in
  the heap log, so not new). `ipsw` is gone from the VM (disk recreated), so not symbolicated. New boot image
  `build/a71-ios26-2123-pbtrace.img` = 2123 image options + `--dtlog MercuryPosterExtension,PosterBoard` (same kernel
  e80ab708; only other cmdline difference: `sweetfb_flip=0` no longer emitted, XNU default 0), readback VERIFY OK
  `82d6ca2f9ece285bac5797bbdd85533a352def60e1929575c7454f536b3f251e`. Package `build/a71-ios26-metal-trace.payload` (bundle +
  `/var/local/sweet-mtl-trace` = "MercuryPosterExtension PosterBoard") VERIFY OK `3bd24e36...`, 12/12, first boot OK.
- **Trace result (observed):** Mercury encodes every frame on one thread: compute, render pass into 414x896 (3 draws,
  depth attached), compute, render pass into the 828x1792 drawable (4 draws), then `commit: 24 works, status 5` —
  the command buffer is already in error, so commit drops it (hence `draws=0`). `failWith:` is silent; of its callers
  only `setCullMode:` (non-zero = "culling is not implemented") fits, and Mercury's binary calls `setCullMode:`.
- `79c3dfb`: cull/winding/fill are kept per draw (`rwa_draw.native_cull/_winding/_fill`, declared but never used
  before); the backend makes rasterizer variants (Metal clockwise -> Gallium `front_ccw=1`, because the viewport y scale
  is negative; guess, reasoned not measured). `/var/local/sweet-mtl-cull` = `none` (ignore culling) or `flip` (invert
  winding) for checking on the phone. `failWith:` logs its reason (16/process). Metal CI `45029584119` building.
- 79c3dfb failed in CI (`patch failed: redwoodmetal.m:830`): the local `donor` has mip-views but not blur-attachments,
  and the new hunks sat next to blur lines. `64e5f1c`: the generator diffs against `research/ios26/native-glass-src/
  base-mip-blur` (LF copy of donor userland+tools with the blur patch applied; ignored, rebuild per WORKFLOW). Series
  checked on donor with mip-views reversed. CI `45029807843` succeeded, artifact `14757342902` 6/6.
- Installed `build/a71-ios26-metal-cull.payload` VERIFY OK `84c70c72...` (boot unchanged `82d6ca2f...`, trace file kept),
  9/9. **Observed:** `setCullMode: 1 honoured`, variant `cull 1 winding 0 -> front_ccw 1`; Mercury commits now arrive
  with status 1 and `space::rasterizeBackground*` draws execute into the 414x896 target. Next failure, now logged:
  `the shader's own sampler at index 0 asks for filter::bicubic` fails the command buffer.
- `6fd5fdb`: inline bicubic sampled as linear (logged once). Metal CI `45030566816` building.
- CI `45030566816` (6fd5fdb) artifact `14757528286` 6/6; `build/a71-ios26-metal-bicubic.payload` VERIFY OK `f47c1a08...`, 9/9.
  **Observed:** no Mercury failures any more (bicubic logged once as linear); every frame commits status 1 with 4 draws
  (background, circle A, circle B, arc) into 828x1792. Owner: wallpaper still black.
- That 828x1792 target is the same texture every frame (not drawables 24-27), **4x multisample**, `store 2`
  (MultisampleResolve). TEXSTAT readback of it fails ("4 samples per texel"); its "mean 238" is TEXSTAT's own 0xEE
  pre-fill, not image data. No `presentDrawable` passes through our command buffer (Mercury presents the drawable itself).
- `2b1af7f`: trace adds sample count, resolveTexture (size, format, level, IOSurface) per render pass and a line per
  resolve blit. Metal CI `45031476531` building. Plan for the same install: drawlog-every -> "10 800 backboardd" so
  backboardd's TEXSTAT reads the full-screen wallpaper layer it composites.

## 2026-11-22 ~19:30 — FIRST WORKING iOS 26 WALLPAPER (Mercury fluidity.dynamic on NativeMetal)

- Resolve trace (CI `45031476531`, 2b1af7f, package `build/a71-ios26-metal-resolvetrace.payload` `1f694eeb...`, also
  drawlog-every -> "10 800 backboardd"): Space renders 4x MSAA, resolves every frame into rotating drawables (IOSurfaces);
  backboardd's traced draws never sampled a format-81 828x1792 texture (only its own format-80 buffers). Lock snapshot
  read from TWRP was identical to yesterday's zero FILL (but the reader skips the journal: not conclusive).
- Owner wants the stock iOS 26 blue/green wallpaper, not the Earth: all three Mercury configs on the phone were
  `space.dynamic`; the phone's `/var/local/poster.sh` was the OLD recipe (GradientPoster darkBlue, failing -2220). Installed
  the repo `userspace/wallpaper26/poster.sh` (default `com.apple.MercuryPoster fluidity.dynamic`) with
  `build/a71-ios26-poster-fluidity.payload` VERIFY OK `67c2325a...`, 3/3. Old phone copy: `research/wall/1122/poster.sh.phone`.
- **Observed:** PosterBoard created `fluidity.dynamic(BC120642-...)` and made it the active LockScreen poster; Mercury compiled
  `fluidity::sdf*`/`fluidity::vertex/fragmentShader`, no driver failures. **Owner photo: the home screen shows the iOS 26
  fluidity wallpaper (curved dark blue / light blue / cream shapes, smooth gradients).** First GPU-rendered wallpaper.
  It is the Dynamic variant (colours change); owner's reference picture is blue/green: likely one of the static
  descriptors `fluidity.one`..`four` (mapping unknown). Select one by `text:/var/local/poster.want=com.apple.MercuryPoster fluidity.N`.
- Fixes that made it possible today: 79c3dfb/64e5f1c (cull/winding/fill honoured instead of silently failing the command
  buffer), 6fd5fdb (inline bicubic as linear), 17b7296/2b1af7f (per-process trace), ddd07f1 (HFS --ls, overflow extents).
- Phone state: boot `build/a71-ios26-2123-pbtrace.img` (`82d6ca2f...`, dtlog Mercury+PosterBoard); Metal CI 45031476531
  bundle; `/var/local/sweet-mtl-trace` = "MercuryPosterExtension PosterBoard"; drawlog-every "10 800 backboardd".
  Open: PosterBoard aborts (sig 6) when the editor/preview opens (not yet captured with its dtlog); Space poster still black.
- Owner: the iOS 26 stock wallpaper they want (two discs/spheres, blue/green) is a different wallpaper from fluidity
  (= iOS 18 default). Not in the 23G90 root: Mercury has only space.* and fluidity.*; /Library/Wallpaper collections are
  iOS 17 (7565, this model's default), Bokeh, Stripe, Clownfish; other poster appexes (DynamicBackground, Gradient
  Background, Extragalactic, Rhizome, Unity2025, Infograph) are not it. CollectionsPoster has entitlement
  `com.apple.MobileAsset.Wallpaper` and `WKWallpaperBundleDownloadManager`: newer stock wallpapers are downloaded
  MobileAssets. The legacy mesu catalog (`mesu.apple.com/assets/com_apple_MobileAsset_Wallpaper/...xml`, 312 assets)
  stops at iOS 15-era sets. Next: Pallas `POST https://gdmf.apple.com/v2/assets` (AssetType com.apple.MobileAsset.Wallpaper,
  iPhone12,1/N104AP 26.6.2 23G90, audience 01c1d682-6e8f-4908-b724-5501fe3f5e5c). Its TLS chains to Apple Root CA, which
  neither Git's nor Windows' store trusts; `curl -k` was refused by the session's safety check. Waiting for the owner's OK
  to download AppleIncRootCertificate.cer from www.apple.com/appleca/ and use it as --cacert. Phone: hung on the first
  boot after the drawlog-Mercury package (`86a1b8c8...`); needs a power-key restart.
- Owner OK'd downloading Apple Root CA (`www.apple.com/appleca/AppleIncRootCertificate.cer`, 1215 bytes, SHA-256 fingerprint
  B0:B1:73:0E:...:F0:24; scratch only) as --cacert for gdmf.apple.com. Pallas with audience 01c1d682 (iOS SU): 404 "Active
  not found". With audience 0c88076f-c292-4dad-95e7-304db9d29d34 (present in the 23G90 shared cache): 200, 130 Wallpaper
  assets, all iPad screen classes, old sets (WWDC 2020/21, Desert, Lake, Fans...). No iPhone and nothing newer than iOS 17.
  The only asset type string in the cache is com.apple.MobileAsset.Wallpaper. DefaultWallpapers~iphone.plist in 23G90:
  default 7565 (iOS 17), iPhone15,2/15,3 -> 7600-7650 (collection 1E9A5729, files absent). Conclusion (inference): the iOS 26
  sphere wallpaper ships only in the firmware of newer iPhones, not in the iPhone12,1 IPSW nor as a download.
- Fresh boot with fluidity.dynamic preselected: black (owner). Mercury drew without errors. Test package
  `build/a71-ios26-poster-fluidity-one.payload` (poster.want = fluidity.one, `66997e21...`): at ~120 s the job switched live to
  `fluidity.one(3B6CAB4C...)`. Owner: wallpaper turned WHITE, then a hang; leaving Settings restarted SpringBoard.
- Same boot, observed: PosterBoard[406] (editor opened, PREditor scenes) aborted with NSInvalidArgumentException
  "-[__NSPlaceholderDictionary initWithObjects:forKeys:count:]: attempt to insert nil object from objects[1]" right after
  `PUIPosterSnapshotter ... Snapshot acquired runtime assertion` (the long-standing PosterBoard sig 6). SBRendererService
  aborted twice (no message). backboardd[66] aborted with the old `push_surface ... ogl-context.cpp line 1186` assert (the
  CoreAnimation OpenGL-path renderer; guess: a snapshot/remote renderer still on the OGL path), which restarted SpringBoard.
- iOS 26 wallpaper hunt (owner approved downloads): iPhone18,3 IPSW 26.6.2 23G90 (same build), OS image
  `094-96558-090.dmg.aea` (8,388,608,000 bytes, IPSW range 2591079680-10979687679) downloading inside the VM to ~/i18 with
  BuildManifest/Restore.plist; ipsw 3.1.749 linux_x86_64 in ~/ipswtool (sha256 5d704501... matches release checksums.txt).
  Plan: `ipsw fw aea` (key from Apple), then `ipsw extract --files --pattern` (go APFS reader; `sudo apt` for apfs-fuse was
  refused by the session safety check). Remote zip helper (scratch): rzip.py.
- After the crashes the UI came back without clock and with black wallpaper (no crash loop); rebooted from the PC
  (`a71:reboot`). **Owner: iOS 18 wallpaper (fluidity.one) shows at boot with all animations, lock-screen clock present.**
  So a preselected Mercury poster can render at boot; the earlier black boot with fluidity.dynamic preselected is not explained.
- iPhone18,3 OS image downloaded in full in the VM (8,388,608,000 bytes, AEA1, key URL wkms-public.apple.com) and decrypted
  with `ipsw fw aea` (pure Go) to a 9,758,048,256-byte raw APFS container (NXSB). It now lives only inside
  `~/i18/mini2.ipsw` in the VM (stored zip: BuildManifest without cryptex/exclave entries, Restore.plist, the raw DMG).
  `ipsw extract --files` on Linux needs apfs-fuse (not installed); `sudo apt-get install` and `apt-get download` +
  building apfs-fuse 66b86bd were both refused by the session safety check. Wallpapers NOT extracted yet.
- **C: is nearly full: 2.4 GB free.** VM overlay `research/root-vm/root-build.qcow2` grew to ~47-49 GB (deleted AEA/DMG copies
  inside the guest do not shrink it). Do not start large writes. Options: delete/recreate the VM overlay after the
  extraction (loses ~/w air2nir build), or free space elsewhere; backups stay.

## 2026-11-22 evening — Marble (iPhone 17 wallpapers), PosterBoard GPU fix, Dynamic Island attempts

- iPhone18,3 26.6.2 OS image: decrypted container streamed out of the VM to `research/ios26/iphone18-3/094-96558-090.apfs`
  (9,758,048,256 bytes, ignored); **7-Zip 26.01 on Windows reads APFS** (`7z x img "Library/Wallpaper/*" -r`). New
  collection vs the iPhone 11 build: `Marble-V57.wallpaperCollection` (id FF4DCD8F..., already listed in our
  Collections~iphone.plist): 7920 Lavender, 7930 Sage, 7940 Mist Blue, 7950 White, 7960 Black; type ParameterizedCA
  (main.caml + HEIC layers, same path as the working iOS 17 wallpaper), `productTypes: ['iPhone18,3']`.
- `build/a71-ios26-marble.payload` (`756a8992...`, 82/82): research/ios26/iphone18-3/marble-a71 (Apple files, only the five
  Wallpaper.plist productTypes += iPhone12,1) to /Library/Wallpaper/Collections/Marble-V57.wallpaperCollection; CollectionsPoster
  ProviderInfo.plist renamed `.a71-backup-1122` (forces descriptor refresh: it is keyed by LS identity + build). Descriptor
  appeared as 7920 (PosterBoard names a collection after order[0]). `a71-ios26-marble-mistblue.payload` (`b9936547...`):
  WallpaperCollection.plist order [7940,...], previewWallpaperMatchesDeviceTraits false, ProviderInfo renamed `.a71-backup-1122b`
  -> descriptor 7940.
- Selecting it failed: **PosterBoard aborts (nil object in dictionary) right after "SweetNativeMetal[PosterBoard]: native A618
  backend unavailable ... no msm device to open"** while making the 276x597 snapshot. The kernel GPU allowlist had only
  backboardd, AegirPoster, MercuryPosterExtension. **xnu 2124** (`591d715`) adds PosterBoard (SpringBoard is refused too but does
  not abort; kept off to save the 3 extra slots). Kernel CI `45038208172` building. Owner's own Settings change selected
  space.dynamic (black).
- Dynamic Island: MobileGestalt keys are base64(md5("MGCopyAnswer"+name)) (checked: arm64e -> li+w2foswFu0srn5UxdOug).
  The 11-19 test used a plain key (useless). Real key DeviceSupportsDynamicIsland = `YlEtTtHlNesRBMal1CqRaA`; artwork subtype
  lives in `oPeik/9e8lQWMszEjbPzng`.ArtworkDeviceSubType (1792). Phone cache unchanged since 11-19 (research/mg/1122/).
  Step 1 (`a71-ios26-island-1122.payload`, key only): persisted, no island. Step 2 (`island2556`, + subtype 2556): no island,
  red status bar "rdar:45025538", grey placeholder icons (Settings, Wallet, Health, Maps), widgets "Waiting..." (owner,
  2026-11-22: the icons and widgets were not caused by this build). **Restored the
  original cache** (`a71-ios26-island-1122-restore.payload` `5cd50f06...`, 7/7). Original also at /var/local/mg-backup/
  MobileGestalt.plist.before-island-1122.
- Kernel CI `45038208172` (591d715, 2124) succeeded, kernel `6ce810fc...bf27` (matches SHA256SUMS, contains "PosterBoard").
  `build/a71-ios26-2124.img` = 2123 image options with that kernel (dtlog Mercury+PosterBoard), readback VERIFY OK
  `1d33fe0fd37e3dd3294cf398d8259223d48e2553b14d7a84ce095138a57ea810`. Booted first try; no PosterBoard abort; poster job created
  `CollectionsPoster:configuration:7940` (Marble Mist Blue) and it became the active poster.
- **Owner photo: Marble draws, but as straight-edged light-blue rectangles in blocks (symmetric), black gaps.** Cause found:
  every Marble layer HEIC (Fix-Seam, Level-1..4) carries an alpha auxiliary image (`urn:mpeg:hevc:2015:auxid:1`, 512x512 grid
  tiles, strips e.g. 670x2705); the working iOS 17 wallpaper HEIC has no alpha. The disc outlines come from that alpha, so the
  phone decodes the colour plane and drops alpha (decoder process not logged; no HEIC/CMPhoto lines on USB). The scene
  (main.caml) is 35 CATransformLayers rotated around Y (-11.5..-75.4 deg) with x-scale compensation, perspective ~ orthographic;
  filters bias/colorBrightness/colorSaturate/multiplyColor; CA never asked for MTLDepthClipModeClamp.
- Planned workaround: decode the HEICs with alpha on the PC and store lossless PNG bytes under the same .HEIC names (ImageIO
  sniffs content), caml untouched. Blocked: `pip install pillow-heif` into a user venv in the VM was refused by the session safety
  check (like sudo apt / apt-get download before). Needs the owner's permission rule, or another decoder.
- Owner approved package installs. VM: `~/heifenv` (python venv) with pillow-heif 1.8.1 / Pillow 13.0.0. Decoded all 30 Marble
  HEICs with alpha (e.g. Fix-Seam 95% non-opaque, Level-3 36%), ICC kept, lossless PNG: `research/ios26/iphone18-3/png/`.
  The 7940 (Mist Blue) layers in `marble-a71` now hold PNG bytes under the original .HEIC names (ImageIO sniffs content).
- PosterBoard keeps a copy of the wallpaper inside the configuration (`CollectionsPoster/configurations/9A17E80D.../versions/0/
  contents/7940.Marble-Three-V57.wallpaper`) plus RuntimeSnapshot-home.atx and scratch/SnapshotCache.cachedb.
  `build/a71-ios26-marble-png7940.payload` (`32aaab72...`, 37/37): PNG layers into the collection AND the configuration copy;
  snapshot and cache renamed `*.a71-old`. Visual result pending.
- **PNG layers work:** owner photo shows Marble Mist Blue petals with correct shape, transparency and gradients — but only the
  left half; the right half (the mirrored layers: `rotate(-180deg,1,0,0) scale(-1)`) is black, and parts flicker black.
  The scene sets no doubleSided, yet backboardd's log shows rasterizer variants `cull 1 (front) winding 0 -> front_ccw 1`.
  Guess: my Metal->Gallium winding mapping (79c3dfb, reasoned, never measured) is inverted, so CoreAnimation's own front-face
  culling removes the wrong side of mirrored layers. Test installed: `build/a71-ios26-cull-flip.payload` (`1e8d55ac...`,
  /var/local/sweet-mtl-cull = "flip"), backboardd logs "winding flipped", boot OK, no crashes. **Visual result pending.**
  If flip fixes it: make it the default in make-image-level-patch.py (front_ccw = winding ? 1 : 0) and remove the file.
  If it breaks other UI (vanishing icons/text): `rm:/var/local/sweet-mtl-cull`.

## 2026-11-22 ~21:00 — HANDOFF

Phone state: boot `build/a71-ios26-2124.img` (`1d33fe0f...`, xnu 2124 PosterBoard GPU, dtlog Mercury+PosterBoard), Metal bundle
CI 45031476531 (2b1af7f: cull/winding/fill, bicubic, trace, resolve trace). Root: Marble collection (5 colours, productTypes
+iPhone12,1; order [7940,...]); 7940 layers are PNG (collection + configuration 9A17E80D copy); CollectionsPoster ProviderInfo
renamed twice (`.a71-backup-1122`, `-1122b`); poster.want = "com.apple.WallpaperKit.CollectionsPoster 7940";
/var/local/sweet-mtl-trace = "MercuryPosterExtension PosterBoard"; drawlog-every "10 800 MercuryPosterExtension";
/var/local/sweet-mtl-cull = "flip" (test); MobileGestalt cache = original (island attempts reverted).
Next: (1) owner's verdict on the flip; (2) PNG for the other four Marble colours (decoded in research/ios26/iphone18-3/png/);
(3) why the phone's HEIC decoder drops the alpha auxiliary image (fixes all such images, not only Marble);
(4) Dynamic Island: island flag alone does nothing; subtype 2556 gave red status bar "rdar:45025538"; the island needs a
sensor-region frame for a 414x896 screen (SystemApertureUI `_frameForSensorRegionInBounds:`; no MobileGestalt key found;
likely from the device tree we generate); (5) PosterBoard/backboardd OGL-path crashes on live poster switches.
VM: ~/i18/mini2.ipsw (iPhone 17 OS image), ~/heifenv; decrypted container on the PC: research/ios26/iphone18-3/094-96558-090.apfs
(9.76 GB, 7-Zip reads it). USB logger running into logs/usb-ios26-1122.txt.
- **Flip result (owner):** with /var/local/sweet-mtl-cull = flip the whole Marble picture is sometimes correct (both halves),
  but it flickers: some frames lose parts (black). So the winding mapping was inverted at least for these draws -> next agent:
  make `front_ccw = winding ? 1 : 0` the default in the generator, then chase the flicker separately (candidates, unverified:
  frames composited before the GPU write of the IOSurface retires (see "publication without GPU drain" options in the
  SweetNativeMetal banner: /var/local/sweet-native-strict-publish, sweet-native-always-clean), or rasterizer variant reuse).
  Flip file left installed.
- **Flicker analysis (owner video 20261122_204934.mp4, 194 frames @30 fps, OpenCV on the PC):** brightness collapses in bursts at
  frames ~19-31, 67-80, 116-129, 164-167 — every ~48 frames (~1.6 s), ~0.4 s each. Normal frames: whole Marble + icons, correct.
  Flicker frames: entire screen black INCLUDING icons/dock, only a central wedge of the wallpaper visible. So whole composited
  frames reach the panel incomplete, not just the wallpaper layer. backboardd logged no failWith / draw failure / GPU timeout /
  MESA error in this boot. Interpretation (unverified): the panel copy (sweet_fb copy mode) or IOSurface publication takes the
  frame before backboardd's GPU work for it retires ("IOSurface publication without GPU drain", "skips the clean while the
  surface seed is unchanged"). First tests, no rebuild needed: touch /var/local/sweet-native-strict-publish, then
  /var/local/sweet-native-always-clean (each restores the conservative behaviour; package `text:` items), and watch for the
  1.6 s period (likely the wallpaper's own animation/parallax cycle loading the GPU enough to expose the race).
- **Owner: Marble is NOT the wallpaper they want.** Their reference (official iOS 26 stock picture: two large overlapping discs,
  blue and green, grainy surface; a purple variant exists) differs from Marble (petal/fan shapes in iPhone 17 colours). The
  iPhone18,3 image's /Library/Wallpaper has only Marble beyond the iPhone 11 set. Not yet searched: the rest of that image
  (posters/appexes, Mercury resources, CollectionsPoster bundle) and the other iOS 26 IPSWs (iPhone18,1/18,2 Pro, 18,4 Air,
  iPad), where the disc wallpaper may live. A first extension-list diff failed: `7z l -ba -slt img "System/Library/
  ExtensionKit/Extensions/*"` listed nothing (path filter/separator issue), so no conclusion from it. Next: full `7z l -slt`
  listing of the iPhone 17 image to a file, diff against the iPhone 11 catalog (hfsread walk), grep for wallpaper/poster names.

## 2026-11-22 — A618 winding, stock wallpaper identification, publication test

- Commit `39cb2e1` makes the A618 winding mapping used by the successful Marble `flip` test the default.
  All three Metal patches applied in CI order against an LF donor copy. Pushed and verified on `codex/a71-settings`.
  Metal Actions `45040888105` started for this commit. The phone still runs the earlier bundle `45031476531`.
  When installing the new bundle, move the existing `sweet-mtl-cull` flag to a backup in the same mount-time
  package, so it does not invert the corrected default again.
- **Stock wallpaper identified directly from the iPhone12,1 23G90 root.** MercuryPosterExtension's English
  `Localizable.loctable` names `SPACE_DISPLAY_NAME_IPHONE` as `iOS 26`: `space.one` Shadow, `space.two` Sky,
  `space.three` Halo, `space.four` Dusk. `FLUIDITY_DISPLAY_NAME_IPHONE` is `iOS 18`. The root already contains
  `Space.metallib` (2,880,432 bytes). Earlier black `space.dynamic` runs were attempts to render the wanted
  stock wallpaper. Try `space.two` (Sky) as a fixed variant once the UI is stable and verify the screen.
  Full 7-Zip vs HFS catalog diff is ignored under `research/ios26/iphone18-3/poster-catalog-diff.txt`.
- On A71, TWRP readback confirmed boot `a71-ios26-2124.img` SHA-256
  `1d33fe0fd37e3dd3294cf398d8259223d48e2553b14d7a84ce095138a57ea810`. With that boot image and old bundle,
  installed `a71-ios26-strict-publish.payload` SHA-256 `6d303a88b7fafda379315ca882a844bad4750e30e672fdf28462f623c8776e8d`.
  Readback matched; iOS booted, payload 3/3, and backboardd printed `strict IOSurface publication`.
  **Owner observed continued flicker and icons disappearing.** Staged the rollback package
  `a71-ios26-strict-publish-rollback.payload` SHA-256 `2683331ac5db3b7a360674a9328e06f79f0177775fe94fc613dea2e933f47993`.
  TWRP readback matched and system reboot requested. Rollback moves the test flag to
  `/var/local/sweet-native-strict-publish.a71-test-1122`; USB verification starts at byte 49570630.
  USB confirmed rollback 1/1 and backboardd reverted to publication without GPU drain. Owner still saw flicker.
- Tested only `always-clean` using `a71-ios26-always-clean-only.payload` SHA-256
  `e544a3c13cccdfd57c4dd63d6c32ffbe78c6d58104d55fcf1a9893efc07a49bf`. TWRP readback verified,
  payload 3/3, and the backboardd banner confirmed always-clean was enabled with strict-publish disabled.
  Owner reported worse flicker. Reverted always-clean in the bundle update, preserving its marker with
  the `.a71-test-1122` suffix outside the active path.
- CI `45040888105` succeeded. Verified all six files in artifact `14760864296` against `build.json`.
  TWRP readback for `a71-ios26-metal-winding-rollback-clean.payload` matched SHA-256
  `290d1741fabd194d85d810553e4c5828888f1506ef09eb32af451be4da8c0a8a`.
  iOS booted on 2124, applied 11/11, backboardd confirmed both publication tests disabled and the old
  `sweet-mtl-cull` flag absent. Owner still saw Marble flicker and intermittent missing icons.
- Owner wants the iOS 26 stock wallpaper instead of Marble. `a71-ios26-stock-sky-preserve.payload`
  moves the previous `/var/local/poster.want` to `.a71-marble-1122` and requests `space.two` (Sky).
  TWRP readback matched `98cd939c6f2a5e0ef126c03508736e24aeedaa15defe17107bf1291134fdcbd3`.
  USB from byte 53589506 confirms 4/4 and normal boot. The owner first looked while Marble was still
  active. Once the delayed job ran, PosterBoard created and made `space.two` the active LockScreen
  configuration and notified observers for both active paths (`al` and `ah`). Mercury compiled `space::`
  shaders. Visual confirmation of the lock and home screens is pending. The repo's poster script now
  defaults to `space.dynamic` if there is no explicit poster.want override.

- Owner confirmed Sky is black. The 20:49 video shows the separate Marble flicker, with intermittent
  missing icons. For Sky, Mercury logged all four Space draws and successful resolve submissions from
  4x MSAA into a single-sample IOSurface. The existing `TEXSTAT` values of 238 were the `0xee` sentinel:
  `getBytes` rejected the 4x MSAA source and did not read its pixels. The new trace (`63a1bc8`, Metal
  Actions `45042508339`) reads only a bounded number of single-sample resolve destinations, keeping
  internal textures and visible IOSurfaces identifiable in the log.

### Dynamic Island follow-up

- Confirmed in 23G90 local disassembly: `SBSystemApertureViewController._frameForSensorRegionInBounds:`
  takes `sensorRegionSize` and `minimumScreenEdgeInsets` from `SBUISystemApertureLayoutMetrics`, centers
  the frame in the display, and rounds to display scale. `sensorRegionSize` is a built-in size selected
  by screen-pixel-width parity. The minimum inset uses `SBFEffectiveArtworkSubtype`.
- `SBFEffectiveArtworkSubtype` reads MobileGestalt `ArtworkDeviceSubType` and can also read a positive
  `FBSEmulatedArtworkSubtype` from `com.apple.frontboardservices.device_emulation` when
  `FBSEnableDeviceEmulation` is enabled. The same domain controls `FBSEmulatedDisplayWidth` and
  `FBSEmulatedDisplayHeight`. The built-in emulation path changes more than the aperture metrics.
  No new MobileGestalt change or emulation preferences were installed.
- UIKit's phone status-bar provider uses `UIScreen._exclusionArea` via `_displayInfoProvider` and checks
  the exclusion rectangle before choosing the DynamicSplit provider. Trace construction of that object and
  SpringBoard's activation gate. The red bar from the earlier full subtype change coincided with different
  screen and artwork metrics; the geometry reads traced here did not query a physical camera.
- The published Nugget XR/11 RDAR workaround uses a managed `IOMobileGraphicsFamily` preference with
  828×1791. Prepared `a71-ios26-island-canvas-pref.payload` with that preference and the 2556 subtype
  plus the numeric MobileGestalt island flag. TWRP read the current original MG (`e9759d28...`), found
  no existing resolution preference, and verified the staged package SHA-256
  `957dd89c872ff40719bac02483b68fb8bbdfaf7f36447c6d4e9fdb13fcb32c56`.
  System reboot requested. USB verification starts at offset 56094672. Rollback is prepared in
  `build/a71-ios26-island-canvas-pref-rollback.payload` (`ef0bcada...`), which restores the exact MG
  bytes and archives the test preference outside its active filename. Boot image remains 2124.
- iOS subsequently booted, package 10/10. `backboardd` submitted 828×1791 IOSurfaces while the kernel
  framebuffer still presented a destination of 828×1792. The owner reported no visible Dynamic Island.
- Disassembly of `SBSIsSystemApertureAvailable` confirmed an independent route through the FrontBoard
  emulation domain: with emulation enabled it recognizes subtype 2556 without changing MobileGestalt.
  The SpringBoard display-context emulation routine changes the mode only when emulated bounds are set.
  It does not synthesize an exclusion area. The next test unsets the prior canvas preference, restores
  the exact original MG, and sets only the FrontBoard emulation flag and aperture subtype.
- Diagnostic Metal CI `45042508339` succeeded and artifact `14762034740` matched all six manifest hashes.
  Combined package with the FrontBoard test is `a71-ios26-resolve-frontboard-island.payload`, SHA-256
  `32fb612b1c3d61a946c9e576f72539643d272dc6b45daffe98d4accc13d2a1c0`. The companion rollback
  `a71-ios26-frontboard-island-rollback.payload` (`fd384e13...`) archives the test preferences.
- Combined package readback matched, iOS booted and applied 21/21. Restored the original MG and archived
  the managed canvas plist. Actual compositor surfaces still measured 828×1791 after removal. The local
  IOMobileFramebuffer code reads app preferences and has a setter that persists `canvas_width` and
  `canvas_height`; check ordinary preference domains before restoring 828×1792. Owner reported a slight
  status-bar shift and no visible Island after the FrontBoard test. No verified Island fix is installed.
- The diagnostic Sky run measured nonzero BGRA in its 414×895 private resolve (132,138,135,145 on the first
  sample) and all-zero RGBA in two 828×1791 IOSurface resolves. This establishes that visible surfaces were
  already transparent before compositor sampling; it does not identify why the full-frame resolve is zero.
  Commit `fa7d9ca` stages Mercury's same-format multisample IOSurface resolves in a private same-size
  single-sample texture and copies it on the GPU. All three donor Metal patches apply in order. Metal CI
  `45043830425` building; verify its six files, install, and compare the same logged texel measurements.

### 2026-11-22 — Android-port references and current device state

- Staged-resolve CI `45043830425` succeeded; all six files in artifact `14762064090` matched. TWRP
  verified `a71-ios26-metal-resolve-stage.payload` SHA-256
  `b94f1f1930c8c6e6c56651d7875daadd5186aea37c51afdc9b0566cab032fb00`.
  On the 2124 boot, payload 13/13 archived the FrontBoard test preferences and set an explicit managed
  828×1792 canvas. The original MobileGestalt was already restored. Framebuffer source and destination
  are both 828×1792 again. USB for this boot starts at byte 59863947.
- `space.two` Sky is active and still black. Staged GPU copying did not change the two measured shared
  textures (100% alpha zero at 828×1792). The 414×896 private resolve contained color. Do not treat a
  CPU read of an IOSurface as proof of its GPU contents without a coherency check. The private-stage
  readback in `816d5ec` was built successfully by `45044698212`, artifact `14762874564`, and has not been
  installed. A missing homeScreenConfiguration supplement was also logged at startup.
- **Relevant iOS 26 wallpaper success on Android:** Bergamota's A630 port rendered `space.dynamic` in
  Chlorophyll after correcting AIR image-store operand types and runtime null texture tests, and
  moving aside a stale home-screen snapshot. Their diagnostic fill showed that stale IOSurface CPU
  reads could be misleading. They also fixed a stale PosterBoard process after a SpringBoard restart.
  Source: https://github.com/ry-diffusion/Bergamota/blob/develop/NOTES.md#L303-L310 and #L424-L427.
  A71 `2cba538` changes AIR image-store typing; Metal Actions `45045101450` was dispatched.
  The pending texture-presence change sends per-stage bound-texture state to `air.is_null_texture`.
  Recheck both renders and the home snapshot if the renderer starts producing visible output. No
  snapshot was removed or moved in this session.
- **Relevant Island ports:** Redmi Note 11 Pro 4G (Viva) positions the real SystemAperture with a
  SpringBoard tweak that publishes the exclusion rectangle and adapts the safe area and sensor region.
  Sources: https://www.reddit.com/r/hackios/comments/1xzoo79/native_resolution_and_adjusted_dynamic_island/
  and https://github.com/nik300/viva-gpu/blob/main/app/tweak/VivaDisplay.m. Galaxy S20 shows an island
  around the punch hole that expands for Live Activities per its author; the post does not include a
  source implementation. https://www.reddit.com/r/hackios/comments/1xv72jn/poll_the_all_new_dynamic_hole/.
  On the A71, the 1791 and FrontBoard tests were ineffective (timer produced no pill) and were rolled
  back. 23G90 SpringBoard calls `sb_thisDeviceDisplayShape` then `setExclusionArea:` when constructing
  the display context; the shape comes from `SBHScreenTypeForCurrentDevice` and `sb_displayShapeForScreenType:`.
  Need an A71-specific SpringBoard geometry test for this build. A separate matched 1179×2556 @3×
  candidate `build/a71-ios26-island-canvas-2556.img` (`0122ffc20d328198a5f1d2b766e316cde5ad35ee4c22e2a3c136973d64729586`)
  was built from the existing 2124 kernel; it was not written to the phone. The working rollback image
  remains `build/a71-ios26-2124.img`.

Handoff: combined AIR image typing and runtime texture-presence commit `697ccfd` is on GitHub.
Metal CI `45045408902` was running when work stopped. The superseded type-only run `45045101450`
was sent a cancellation request. Neither combined build nor hardware behavior has been verified.

## 2026-11-22 ~22:30 — combined AIR bundle on the phone; MSAA resolves were dropped (storage samples)

- Metal CI `45045408902` (697ccfd: AIR image-store typing + runtime texture presence) succeeded; artifact
  `14763343353` matched all six `build.json` hashes. Sent the phone to TWRP from the PC (`a71:recovery`, TWRP ADB in
  30 s), confirmed boot `1d33fe0f...` (2124), wrote `build/a71-ios26-metal-air-null.payload` (9 entries) VERIFY OK
  `38929e9ab816dc4166cf54b6a9448dda62c45c4464b3d83e6368a06721c89c0f`. iOS booted: `finished 9/9 errno=0`, Metal
  published on A618. USB from byte 64038271 of `logs/usb-ios26-1122.txt` (copy in ignored `research/air-null-boot.txt`).
- Observed: texture presence works (`reads texture 3 and nothing is bound there: a zero texel`). The 414x896 Space
  pass reads color (`TEXSTAT 9001 mean 132,138,135,145`), but the 828x1792 4x pass's **private** resolve stage reads
  `mean 0,0,0,0 clear 100%` (TEXSTAT 9003/9004). So the full-size output is empty before any IOSurface; CPU coherency
  is not the cause. No GPU fault/hang lines.
- Cause (from Mesa 25.0.7 source): `fd6 can_do_blit` refuses `src nr_samples > 1`; the fallback
  `util_blitter_is_blit_supported` calls `is_format_supported(nr_samples=4, nr_storage_samples=0)` and fd6_screen
  refuses `MAX2(1,4) != MAX2(1,0)`, so `pipe->blit` (void) drops every MSAA resolve silently. `air_metal.c` never set
  `nr_storage_samples`. Bergamota NOTES line 122 records the same bug on A630; their wallpaper showed after fixing it.
  Not explained: where the 414x896 resolve target's color comes from if its resolve is also dropped (guess: other
  writes to that 10-level texture).
- Fix `9252b8c`: template sets `.nr_storage_samples = query_samples` (generator `make-image-level-patch.py`,
  patch regenerated; the three-patch series applies in CI order on an LF donor copy). Metal CI `45050202196` building.
  Next: verify six hashes, install, expect nonzero TEXSTAT 9003+ and a visible Sky (`space.two` still active).

## 2026-11-22 ~23:00 — storage-samples Metal installed (full-size Space now has colour); Dynamic Island tweak installed

- Metal CI `45050202196` (9252b8c) succeeded; artifact `14764519549` matched all six hashes. TWRP: boot still
  `1d33fe0f...` (2124); `build/a71-ios26-metal-storage-samples.payload` VERIFY OK
  `ffeaf4cfa3c93f85a63856e8eb8100ddee64a80d610d4275752377d21d8fcba5`, applied 9/9. USB from byte 66171936:
  **TEXSTAT 9003/9004 private resolve stage 828x1792 mean 204,168,110,119 clear 39%** and the IOSurface resolve the same
  (was 0,0,0,0 / 100%). The storage-samples fix is verified in the log. Owner's visual verdict on Sky is pending.
- Dynamic Island, new approach (after Viva's SpringBoard display hooks, github.com/nik300/viva-gpu `app/tweak/VivaDisplay.m`,
  `docs/DYNAMIC-ISLAND.md`): `SBSIsSystemApertureAvailable` is only MGGetBoolAnswer(DeviceSupportsDynamicIsland) (or FBS
  emulation), so MobileGestalt keeps subtype 1792 and gets only the island key (correction from the owner: the grey icons and
  "Waiting..." widgets seen during the 2556 test were NOT caused by subtype 2556; 2556 is not ruled out); SpringBoard
  gets geometry from `userspace/island26/A71Island.m` (exclusion area via `sb_displayShapeForScreenType:`, pill 125x36.67 at
  11.33 pt, privacy dot, logs the SBH home screen type; prefs `/var/mobile/Library/Preferences/org.a71.island.plist`).
  Built by workflow `island26.yml` (push trigger), run `45050666013`, artifact `14765715183`, dylib SHA256SUMS ok.
- SpringBoard (23G90, 115,456 bytes, `30e77024...`) has 16 bytes of header slack: `tools/a71-addweak.py` drops
  LC_SOURCE_VERSION/FUNCTION_STARTS/DATA_IN_CODE and adds LC_LOAD_WEAK_DYLIB /usr/local/lib/A71Island.dylib (weak: a
  missing dylib = stock behaviour). Run it with MSYS_NO_PATHCONV=1. Re-signed in the VM with pinned ldid
  (v2.1.5-procursus7 linux x86_64, hash checked) via Bergamota pacstrip.sign: identifier com.apple.springboard, flags 2,
  506 entitlements identical. Result `cd3003d5...` (ignored research/island/; Apple binary, never in git or CI).
- TWRP check: live SpringBoard `30e77024...` and MG `e9759d28...` = originals. `build/a71-ios26-island-tweak.payload`
  (16 entries) VERIFY OK `9a9f9613256b65d81c9626118e4bfe72aa408a68cdfd62ee8f8c2ce372e26f9f`: dylib, SpringBoard moved to
  `SpringBoard.a71-orig-1122`, patched one installed, MG moved to /var/local/mg-backup/...before-island-tweak, key-only MG
  (`research/mg/1122/MobileGestalt.plist.island`) installed. Boot: 16/16 errno=0, SpringBoard exec once, no restarts in 75 s.
  USB from byte 67881790. Tweak os_log is not on the console (boot dtlog has no SpringBoard). Island visibility: owner to check.
- Rollback: `build/a71-ios26-island-tweak-rollback.payload` `9d477edc3f14823bfcd7200c05c7f853b5c74242c509816c110c3550f3e90dae`
  (restores SpringBoard and the original MG; patched SB kept as `.a71island-1122`). Not written.
- Owner (23:05): **Sky wallpaper visible, but very bright.** No Dynamic Island seen (whether with an activity such as a
  timer or charging is not yet known: an idle island is the black camera area and is not drawn by SpringBoard).
  Mercury renders to fmt 81 (BGRA8Unorm_sRGB), 4x; full-size mean BGR 204,168,110 (R110 G168 B204), half-size 224,199,121.
  Bergamota saw the same overexposure on A630 (its cause: AIR image stores typed as uint, fixed here in 2cba538) and still
  had "some areas very light" afterwards. Cause of the brightness here not identified yet.
- Owner photo + report (23:15): **Dynamic Island appears with an activity (timer)** and goes away when it ends (idle
  island is not drawn, as on an iPhone). Owner wants it higher. Status bar icons sit slightly lower than before (DynamicSplit
  layout centred on the exclusion rect). `build/a71-ios26-island-prefs-top5.payload` `45060be2...` writes
  /private/var/mobile/Library/Preferences/org.a71.island.plist {IslandTop 5, IslandHeight 34} (was 11.33/36.67): 4/4,
  SpringBoard started. Result pending.
- Wallpaper photo: Sky shapes are recognisable (blue/green discs) but large areas are washed out to pinkish white,
  with speckle noise and blocky edges between regions: clipped/overflowing values, not a uniform gamma offset.
- 23:35: island CI `45052293336` (124c7e0: permanent black pill window one level under SpringBoard's SystemAperture
  window; file log /var/mobile/Library/Caches/a71island.log) + backboardd draw trace installed
  (`a71-ios26-pill-bbtrace.payload` `cc20e969...`, 7/7; old drawlog-every moved to `.a71-mercury-1122`).
  Owner says the wallpaper colours are right but about twice too bright. Trace (`research/bbtrace-boot.txt`): backboardd
  draws Mercury's 828x1792 surface with `PBGRABsovXm_TimgA2Xhf_Isrc` = source-over; Mercury's resolve is 39% alpha 0
  (mean A 119), so whatever is beneath (placeholder fill, maybe a stale snapshot) is added. Also seen: a full-screen
  `luma_boost_lph` pass with a 128x1 R8 LUT (not investigated). Test `1bb7cc4`: file /var/local/sweet-mtl-opaque-resolve
  (process list or "*") makes external resolves blit with alpha forced to 1. Metal CI `45052627600` building.
- Owner: the permanent pill is visible. SpringBoard restarted once in the pill boot: cause is backboardd[206] SIGSEGV
  (far 0x18, pc in libSweetNativeBackend +0x2593ec) after 93 "GPU driver would not allocate" refusals, which began after
  794 backboardd TEXSTAT readbacks of my draw trace (no refusals in the 4 earlier boots without it). Don't leave the
  backboardd drawlog on; readbacks appear to exhaust GPU allocations (leak not located).
- a71island.log (TWRP): all 5 hooks, screen type 7 (iPhone 11 own), shape {{132,5},{150,34}}, pill {{144.5,5},{125,34}} at
  level -1 under SBSystemApertureWindow.
- Metal CI `45052627600` (1bb7cc4) succeeded, artifact `14766143447` six hashes ok. `a71-ios26-metal-opaque.payload`
  `e7c0c925...`: bundle, drawlog-every moved to `.a71-bbtrace-1122`, /var/local/sweet-mtl-opaque-resolve =
  MercuryPosterExtension. 12/12; Mercury logs "external resolves written with alpha 1". USB from byte 79377913.
  Visual result pending. To undo: move that flag file aside (no rebuild).
- 2026-11-23 ~00:00: luma boost. backboardd runs QuartzCore `luma_boost_lph` (LLVM dump in VM: out.rgb = d0.rgb +
  u.scale*u.edr*LUT(dot(d0.rgb, Rec.709)*u.inv_edr), framebuffer fetch, LumaBoostUniforms {scale, inv_edr, edr}) over
  the frame. `a0653d1`: /var/local/sweet-mtl-skip-luma-boost present = skip those draws. Metal CI `45053717824`, artifact
  `14766473790` six ok. Island tweak `4898c11` (CI `45053876062`): black iPhone 11 corners (CornerRadius 41.5) above all
  SpringBoard windows, status bar exclusion rect separate (ShapeTop 8.5, ShapeHeight 36; pill stays 5/34), stale
  PosterBoard SIGTERM. Package `a71-ios26-lumaboost-corners.payload` `757abcdd...` 19/19; backboardd logs
  "luma_boost draws skipped". USB from byte 82413857. Visual results pending.
- Glass research (other ports): Bergamota A630 found CA itself sets glass blur radius/gate 0 every frame
  (GlassBackgroundUniforms fields 14/25) while building the pyramid; cause not found there. IOS-26-Hot-raphael
  docs/prior-art.md lists UniXNU kernel 0242 "GPU cache invalidate before every submit", 0244 "drawables released 3
  vsyncs after the flip", AdrenoMetal 51b7003 "supportsTileShaders NO -> QuartzCore non-tile path". Same-GPU port:
  marnov999/ios26-sweet (SM7150, A618), README only.
- Owner after the luma-boost boot: status bar position OK; wallpaper "was OK, then very bright again" (guess: correct
  snapshot first, then the live Mercury render); blur inside the wallpaper is pixelated. luma_boost skip did NOT fix
  the brightness. Checked and ruled out: sRGB formats (Mercury passes fmt 81 -> B8G8R8A8_SRGB, resolves 81), constant
  sampler of the arc/downsample (linear min/mag, mip nearest: as Apple), texel offsets (translated), dispatch barriers
  (PIPE_BARRIER_ALL after each launch_grid). Space uniforms have no EDR field; no core-brightness node in Apple's
  N104AP tree either.
- Found: run-time mip level writes got at most 8 image aliases; Mercury's VariableBlurrer pyramid on the 414x896
  target has 10 levels, so levels 8/9 were written into level 7. `ac0856c` allows up to 15 (16 slots, RWA_MAX_TEXTURES
  16, fd a6xx bindless images). Metal CI `45054780677` building. Expected to affect the pixelated blur.
- **Brightness cause found** (owner: holding the torch button on the lock screen makes the wallpaper normal). In the
  backboardd trace (`research/bbtrace-boot.txt`, draws 451-452) backboardd draws the SAME Mercury surface (#d9f0,
  828x1792) twice per frame: `PBGRAXm_TimgA2Xhf_Ixrg` (opaque, no blend) then `PBGRABsovXm_TimgA2Xhf_Isrc`
  (source-over). With Mercury's alpha ~0.47 (39% zero) the second pass adds the image to itself (~2x). On Apple the
  surface is opaque. The alpha-1 swizzle blit of 1bb7cc4 never worked: freedreno's fd_blitter_blit makes its own
  identity-swizzle source view (freedreno_blitter.c 55-58). `49b0302`: clear the IOSurface to (0,0,0,1) and blit RGB
  only. Includes the 15-alias fix (ac0856c; its CI 45054780677 superseded). Metal CI `45055258661` building.
  Open: why Mercury's alpha is < 1 at all (true fix would be there).
- mip15 bundle (ac0856c, CI 45054780677, `a71-ios26-metal-mip15.payload` `a98a8186...`, 9/9): owner: blur still
  pixelated (fix kept). CI 45055258661 failed (PIPE_MASK_RGB does not exist; dd11844 uses R|G|B, CI cancelled).
- **Pixelated blur cause (owner pointed to the iOS 16 port):** ios-a71 effefe8 found A6XX_TEX_SAMP_1_MAX_LOD is 4.8
  fixed point. air_metal.c passed lod_max unclamped; Metal's default lodMaxClamp (constexpr word 0x7bff = 65504) packs
  as 0xFFE000 -> low 12 bits 0 -> max LOD 0: every sample at level 0, the VariableBlurrer pyramid built from level 0.
  Applies to every default sampler (CoreAnimation blur/glass too). `6fe189c` clamps min/max LOD to [0, 15].
  Metal CI `45055892280` = storage samples + luma skip + 15 aliases + clear/RGB opaque resolve + LOD clamp.
- Reviewed ../ios-a71 for applicable fixes: summary in `docs/ported-lessons.md`. Main open item: frame pacing (iOS 16
  0226/0229, fb at 60 Hz). `build/a71-ios26-2124-60hz.img` SHA-256
  `6ef02e97ee0d0eca9174c59712b6071d258738e539a0ad188367c7be6f7c84ce` = the 2124 image with only `sweetfb_hz=60`
  (cmdline diffed against the running boot). Not flashed yet.
- 2026-11-23: LOD-clamp bundle (`45055892280`, `a71-ios26-metal-lodclamp.payload` `b230d319...`) + 60 Hz boot
  (`a71-ios26-2124-60hz.img`, readback VERIFY OK; flushticks=1) installed. Owner: NO wallpaper. Mercury ran, no crash:
  the clear + RGB opaque path is at fault (fd6 2D blit ignores the mask, so ordering of clear vs blit is suspect).
  `a71-ios26-opaque-off.payload` moved /var/local/sweet-mtl-opaque-resolve to `.a71-off-1123`: wallpaper back,
  bright again. Owner: home screen sometimes normal, pulling the notification shade (cover sheet) -> bright; the
  glass element INSIDE the wallpaper (Space arc) is now a flat gradient (was pixelated before the LOD clamp); UI glass
  still vanishes.
- Next proper fix `8ea1ee3`: MTLTextureSwizzleChannels kept per texture (newTextureViewWithPixelFormat:...swizzle:
  and IOSurface descriptor swizzle; logged as "texture view swizzle" / "IOSurface texture swizzle"), composed into
  the sampler view. Hypothesis: CA views opaque layers with alpha->one. Also DRAWLOG reads all levels (<=10) of the
  Mercury arc's blurredBackground (texture 7): arm with drawlog-every "10 800 MercuryPosterExtension". CI `45057128881`.
- 2026-11-23 swizzle build (`8ea1ee3`, CI 45057128881, `a71-ios26-swizzle-trace.payload` `bc780ced...`, sweet-mtl-trace
  += backboardd, drawlog-every = Mercury): owner: still very bright; NO "swizzle" log line: CA does not request alpha->one.
  Mercury pyramid (TEXSTAT 7, blurredBackground 414x896 fmt 81): L0/L1 A=120, L2-L8 near-white A=0, L9 never written.
- `7d574e8` (sRGB image view -> linear twin, CI 45057822718, `a71-ios26-metal-srgbimg.payload` `16189e71...`): L1
  194,159,90 A120; L2 208,196,141 A0; then darker each level (162, 88, 25, 2, 0): linear stores decoded again on read.
  Owner: wallpaper glass element drawn wrong. `7bea1cc`: shader-written (explicit ShaderWrite usage, not IOSurface)
  sRGB textures are created with the linear format. Metal CI `45058643638`. Open: A=0 from L2 (downsample is a plain
  4-tap * 0.25 on all four channels).
- Glass: owner video (20261123, Unigram 5195228476017258615.mp4, 345 frames): dock glass + search pill present frames
  0-27, gone 28-87 after a home-page swipe, back after App Library -> home (120+). Control Center after a tap: module
  platters lose fill outside rectangular patches (frame 216). Owner: glass survives App Library -> home (even slowly),
  lost after a later home-page swipe. backboardd trace: 69 of 75 full-screen passes use loadAction Load (partial
  updates). QuartzCore has CA_DISABLE_DIRTY_REGIONS and CA_DISABLE_BACKDROP_CACHE. Prepared
  `a71-ios26-ca-nodirty.payload` `7bdb9c6f...` (launchd.plist live `261eae97...` -> backboardd
  EnvironmentVariables CA_DISABLE_DIRTY_REGIONS=1, original kept as .a71-before-nodirty) and rollback `bf945e44...`.
- 2026-11-23 later: CA_DISABLE_DIRTY_REGIONS for backboardd (launchd.plist, `a71-ios26-ca-nodirty.payload`): glass
  behaviour unchanged. CA_DISABLE_BACKDROP_CACHE (`a71-ios26-ca-nobdcache.payload` `21bf30f5...`): no wallpaper at all,
  glass unchanged. Restored the original launchd.plist (`261eae97...`, test files kept as .a71-nodirty-test /
  .a71-nobdcache-test). After that the wallpaper stayed black on two boots (PosterBoard logged "data could not be
  written" for CollectionsPoster ProviderInfo, "Bailed; Will not transition Active poster"); a plain reboot by the
  owner brought it back. Phone now: Metal `srgbimg` (16189e71), boot 60 Hz.
- Linear-write build (7bea1cc/38427a4) pyramid: L1 194,159,90 A120 (= linear of L0), L2-L8 all 232,226,195 A0:
  identical means at every level => levels >= 2 are most likely never written (earlier 245,242,226,0 likewise).
  Owner: wallpaper glass too dark and the background inside it "rotated" (photo vs reference).
- Kernel lead for UI glass: copy-mode gate (takeFrame) shows a swap unfinished after 100 ms (gpu_hold_timeouts: 22 in
  the video boot) and never copies it again; a static screen keeps the half-drawn frame. Compared with iOS 16: our
  SwapWait in copy mode waits for the copy of swap N (iOS 16 0229 waits for N-1: FPS item, not ported).
- `814474e`: xnu 2125 (recopy of frames shown unfinished, sweetfb_recopy, stats recopies=N; applies after 2115) and
  Metal DISPATCH trace (grid, tex0/tex1 size/levels/usage, buffer 0 first 8 bytes, same-texture flag). Kernel CI
  `45060395051`, Metal CI `45060392095`.

## 2026-11-23 — 2125 boot and Mercury dispatch trace verified

- Kernel CI 45060395051 failed at 814474e. The newline fix at af8fcac built
  successfully in 45061326006 (artifact 14770491306). Metal CI 45060392095
  succeeded at 814474e (artifact 14769511870).
- Phone found in TWRP. Its boot prefix matches the full 22,478,848-byte
  build/a71-ios26-2125.img (SHA-256
  4f4b8b4a70d249e7d0bf6bef478e45111f64bdd438a33417652df71614d327c5).
  The preceding USB log shows 2125 enabling recopy, backboardd running and
  11 recopies by the last sample (57 gate timeouts, 28 old frames).
  The visual result for dock/search glass and Control Center is unverified.
- Mercury dispatch trace is present in logs/usb-ios26-1122.txt (lines
  1212057-1212064). The eight dispatches alternate between single-level
  intermediates and the same-size 414x896 ten-level pyramid binding. Grid
  dimensions shrink with the expected destination. TEXSTAT for textures
  116, 123 and 170 shows alpha 120 at L1 and zero at L2-L8, with RGB
  changing across some of those upper levels. The readbacks alone cannot
  establish that every upper-level store was skipped. Next isolate the
  first read from the mipmapped binding and the first write to it, with
  actual sampler/image levels and resource formats in the dispatch log.
- This session read boot and existing logs. Phone remains in TWRP.

## 2026-11-23 — two wallpaper variants after manual selection

- Owner saw both blue and purple variants after manually switching from blue
  to purple. The installed poster probe is a concrete source of forced
  selection: its recorded launchd job runs at load without arguments,
  sleeps 120 seconds and invokes sweetposterset with /var/local/poster.want.
  The last Sky package set that file to com.apple.MercuryPoster space.two;
  the later USB log still identifies a space.two lock-screen configuration.
  This does not identify the colour of that configuration or establish that
  the probe rewrote the selection during the owner's switch. Role-specific
  home/lock configurations and stale snapshots are also possible.
- Made the poster probe list-only at launch. Manual selection requires
  --select PROVIDER DESCRIPTOR. Bash syntax and mocked argument paths passed.
  Prepared build/a71-ios26-poster-probe-readonly.payload, SHA-256
  6b60096c4cabb40e370167df615f7ae7cfc74e6cbbd506f5fe84f5e114efeb72.
  It replaces only /private/var/local/poster.sh. Applying it to userdata
  awaits authorization. Keep current poster files and caches for comparison.
- The earlier backboardd trace repeatedly uses the same surface in an opaque
  draw followed by a source-over draw. That capture supports the brightness
  hypothesis but cannot account for two variant identities on its own.
  After isolating the probe, correlate role/configuration/variant and runtime
  snapshot versus live surface at the switch and at a cover-sheet swipe.
- For UI glass, correlate a reproduced home-page swipe and App Library
  return with GLASSSTAT and 2125 recopy counters. If glass draws disappear
  while frame publication continues, inspect CA backdrop/layer state; if
  draws continue with a missing effect, inspect backdrop inputs and which
  completed frame was published. The existing counter totals do not tie
  the reported visual transition to a particular swap.

## 2026-11-23 — poster probe deployed, editor watchdog captured

- With owner authorization, wrote poster-probe-readonly (16,384 bytes,
  SHA-256 6b60096c4cabb40e370167df615f7ae7cfc74e6cbbd506f5fe84f5e114efeb72);
  TWRP readback VERIFY OK. Running 2125 applied it (2/2, errno/sync/clear
  all zero) and booted SpringBoard. New USB log:
  logs/usb-ios26-poster-readonly.txt.
- Owner reported the chooser would not open. PosterBoard requested two
  editor scenes. MercuryPosterExtension PID 366 activated scenes, compiled
  shaders and armed DRAWLOG (800 draws). PosterBoard then terminated it
  at its 10 s scene-create watchdog deadline (0x8BADF00D, lines 28333-28373).
  Verbose tracing and shader compilation are suspects. Timing evidence
  does not yet establish which cost pushes the editor past the deadline.
- Rebooted to TWRP from USB and wrote quiet-poster-editor (12,288 bytes,
  SHA-256 3b8c2c3fabec3ce0e96416f94219436efee6d41db202057567692c266999e01c).
  TWRP readback VERIFY OK. This renames only sweet-mtl-trace and
  sweet-native-drawlog-every to .a71-before-editor-test. Requested system
  reboot on the same 2125 image. Retest the editor on this boot.
- Quiet-editor payload applied 2/2 with errno/sync/clear all zero at lines
  31501-31507 of the USB log. User reported wallpaper missing on that boot.
  PosterBoard still selected the same space.two lock configuration and
  Mercury ran. Its missing texture slot 3 message also occurs in the old
  capture, so that message alone does not explain the new symptom.
- A normal USB reboot was requested and confirmed at line 50169. The next
  2125 boot reached SpringBoard and Mercury, with the same selected lock
  configuration and working framebuffer copies. Wallpaper visibility and
  chooser still need visual confirmation. The owner said they will do
  any next reboot themselves. Logger remains running.
- Owner confirms wallpaper returned after reboot. Pulling down Notification
  Center visibly overlays another wallpaper. Settings chooser still fails.
  Without the verbose flags, Mercury PID 373 again hit the 10 s scene-create
  watchdog (lines 90032-90066), even though both Logical Activate actions
  reported success earlier. CoverSheet subscribed to al|ah and received the
  same space.two lock path for those locations (lines 77616-77621). That
  identifies the poster configuration, not which textures were composited.
- Added opt-in metadata-only draw logging (flag
  /var/local/sweet-native-drawlog-metadata-only) to keep draw and render-target
  IDs and report full-screen slot 3 IOSurface IDs without per-draw GPU
  readbacks. Intended capture: home -> partially lowered cover sheet ->
  fully lowered -> dismiss, then home-page swipe -> App Library return.
  This distinguishes repeat sampling of one surface from two surface IDs
  while providing glass draw counts. Generated patch applies to the local
  mip/blur base. Device still uses the quiet editor build.
- Metadata-only Metal CI 45187863848 at 73037cc dispatched (ios26=true).
  Offline count of the earlier backboardd trace: 16 adjacent opaque then
  source-over full-screen draw pairs into the same render target; all 16
  used the same source texture within each pair. This predates the current
  Notification Center gesture, so confirm in a timed capture. Owner is
  handling phone reboots. No device changes in this follow-up.
- Owner clarified the second wallpaper appears across the entire physical
  display when lowering Notification Center. Treat this as a full-screen
  compositor symptom. The prior two-pass capture is a lead, not a capture
  of that exact gesture. Distinguish a repeated IOSurface ID from two IDs.
- Owner also confirms the glass arc within the wallpaper is wrong. Old USB
  capture lines 1210785-1210795 show arc nominal drawing with slot 7 bound
  to 414x896 fmt 81, ten levels. L0/L1 mean A=120; L2-L8 have different
  nonzero RGB values with 100% zero alpha, and L9 reads back zero. The
  compute dispatches alternate pyramid and intermediate textures; their
  trace shows no actual mip binding or kernel name. Next inspect the L1
  input to the first dispatch generating L2, the intermediate output from
  it, and the actual image-view mip of the copy back into the pyramid.
  The latest quiet USB log confirms both compute pipelines were created
  and the arc stages linked, with no new per-mip readback.
- Owner clarified the full-screen overlap is consistently reproducible;
  a long wait or a volume marker is unnecessary. Metal CI 45187863848
  succeeded (artifact 14823904335). All six bundle hashes matched the
  manifest; SweetMetal2 contains the expected trace string. Built
  build/a71-ios26-cover-sheet-metadata.payload (9,043,968 bytes; SHA-256
  bf9daccec4521121fbb26072d84d415e68fcdbfbef179072bc9e5eef5631e123).
  This enables metadata-only draw logging for backboardd. Awaiting TWRP;
  the owner handles reboots. Capture home, fully open Cover Sheet for
  several seconds, then home again. No writes to the phone yet.

## 2026-11-23 — metadata capture and recovery pending

- Searched bytes of all 71 text log files under logs plus latest_log.txt
  and research/bbtrace-boot.txt for wallpaper passes, chooser watchdog,
  CoverSheet transitions, and glass arc. Older captures contain repeated
  opaque/source-over pairs using the same texture (e.g. bbtrace 14115-14116).
- Owner authorized autonomous reboot. USB -> TWRP succeeded and
  cover-sheet-metadata package readback matched bf9daccec4521121fbb26072d84d415e68fcdbfbef179072bc9e5eef5631e123.
  Boot on 2125 applied 13/13, errno/sync/clear all zero. Capture in
  logs/usb-ios26-poster-readonly.txt, starting at line 123485.
- New capture 139051-139054: draws 1263 and 1264 both source-over
  to the same 828x1792 render target, sampling distinct 828x1792
  texture wrappers (#5c08 and #5c00). The former wraps IOSurface 31,
  imported by Mercury and backboardd (138757, 138944). The latter reports
  no IOSurface ID. Its content and relation to the visible overlap
  remain to be established. Draws 1266-1270 then use the composited
  target in a backdrop blur and issue a glass background draw.
- Owner reported UI frozen. Kernel console remained alive with 149 swaps
  unchanged; no new panic observed. USB recovery command was accepted
  at 139893 but did not complete within a minute and ADB never saw TWRP.
  Requested physical restart into TWRP. Once it appears, write the ready
  build/a71-ios26-stop-cover-sheet-metadata.payload, SHA-256
  3f5b3171d436d0deb0f199057218cb99eefbeb164bb4e0698584e7e0a09d8f97.
  It moves the drawlog trigger aside. Reboot and verify applied 1/1 and
  normal frame swaps. This rollback payload has not been written yet.
- After the owner entered TWRP, adb confirmed recovery and the rollback
  write matched SHA-256 3f5b3171d436d0deb0f199057218cb99eefbeb164bb4e0698584e7e0a09d8f97.
  Boot 2125 applied 1/1 with errno/sync/clear all zero (USB line 142170).
  SpringBoard and Mercury started. Framebuffer swaps rose from 14 at
  uptime 48 s to 127 at 88 s (USB line 154934). No new DRAWLOG armed
  in this boot. Physical display responsiveness remains unconfirmed.
- Same two input wrappers and IOSurface IDs repeat at draw pairs
  1138/1139, 1257/1258, 1263/1264, 1395/1396 and 1506/1507 in the
  captured diagnostic boot. The 0 value is no reported IOSurface ID,
  not a second shared IOSurface identifier.
- Follow-up search of the diagnostic boot finds #5c00 only as a sampled
  texture, never as a recorded render target. Its provenance is unresolved
  because the draw windows do not cover every operation. A revised
  metadata-only trace emits just the opaque/source-over full-size wallpaper
  candidates, with complete source, parent and target identities and usage.
  It skips general draw formatting and logging in that mode and does not
  read back pixels. No phone changes in this follow-up.
- Focused trace build queued as Metal CI 45190631078 at 785f8a5. The
  regenerated patch passed git apply --check on the mip/blur base.
  Boot-side trace remains disabled pending validation.
- Focused CI 45190631078 succeeded, artifact 14826346604. All six file
  hashes and the WALLDRAW signature verified. TWRP readback for the
  9,043,968-byte focused-wallpaper payload matched SHA-256
  7c8bb61f54fc6bfe2a9f7af03190a396983e59d7f0cbfd194379d28e2046f976.
  Boot 2125 applied 13/13 with errno/sync/clear zero (USB line 166430).
  Owner confirmed performing the gesture. At 78 s the frame count was
  423 (~31 swaps/s in the sampled second), then 465 at 88 s.
- In this capture, adjacent draws to the same target included 13
  source-over/source-over pairs with distinct full pointers, each
  sampling Mercury IOSurface 31 and the same second shader-read
  texture with no IOSurface ID or parent. Example draws 832/833.
  Also counted 31 opaque/source-over pairs reusing the same full
  pointer and IOSurface (24/25/26/29 depending on the frame).
  This confirms both compositor paths across two builds. The second
  texture content and creation/transfer path are still unverified.

## 2026-11-23 — trace second wallpaper texture to producer

- Added capped WALLTEX tracing in backboardd for creation and CPU upload
  of full-size shader-read textures. It logs the exact object pointer
  and caller image plus image-relative offset. Match that pointer to
  the second WALLDRAW source. Trace does not read pixels or alter draws.
  Patch applied in local verification. Metal CI 45192830597 at 493616d.
- Symbolicated the quiet Mercury chooser watchdogs against the 23G90
  shared cache (slide 0x15590000). PID 373 stopped in __psynch_mutexwait;
  PID 671 stopped in __semwait_signal via nanosleep/usleep. These are
  observed wait sites, not yet the bottleneck. Keep editor investigation
  independent of the full-screen wallpaper producer trace.

- Origin CI 45192830597 succeeded (artifact 14826443938); six hashes and
  WALLTEX signature verified. TWRP readback matched the 9,019,392-byte
  wallpaper-origin payload SHA-256
  09c2bdd4c7c325fcb9f7557e771049def82cd970710e6a4d57fb101394445a26.
  On 2125 it applied 9/9 with errno/sync/clear zero (USB line 206278).
  Framebuffer reached 263 swaps at 72 s.
- Second source pointer 0x13bcb8a00 in WALLDRAW 1606 also appears in
  WALLTEX allocate and upload (USB lines 228293-228294, 228396-228397).
  The preceding WALLDRAW 1605 samples IOSurface 33 into the same target.
  QuartzCore called newTextureWithDescriptor at +0x10adc8 and
  replaceRegion at +0x10af34, both in unslid func_183fddbf0 (23G90).
  Local disassembly shows that helper receives an image label, can
  upload a mip chain, and is called by multiple image binding paths
  including create_image_binding in ogl-metal.mm. The source file or
  snapshot identity is not established. This is a CPU image upload
  separate from the live Mercury IOSurface.
- Added opt-in 23G90 A/B test (8843434, CI 45195263691). With
  sweet-native-wallpaper-single-layer-test and metadata tracing enabled,
  only skip a source-over draw of the tracked 828x1792 image uploaded by
  QuartzCore+0x10af34, immediately following a live IOSurface source-over
  draw to the same target in the same command buffer. Logs explicit skips.
  Generated patch applies locally; no hardware result yet. Remove the
  test flag to restore unmodified compositing.
- Glass investigation during A/B build: the arcs use Mercury's slot-7
  blur pyramid. The first anomalous level is L2. The captured passes
  alternate between writing a single-level intermediate and copying
  back into a mipmapped texture. The old DISPATCH log relies on the
  optional pipeline label (always '?' for these passes) and only logs
  buffer 0. To separate source sampling from destination binding, carry
  the real compute function name into the trace, identify the first L2
  intermediate and record the concrete Gallium image slot/level on the
  copy. If the intermediate has zero alpha, inspect source sampling/
  constants; if it has valid alpha but L2 loses it, inspect the image
  alias and write/store path. Do not infer that sRGB math removes alpha.
- UI glass is a different pipeline. Previous physical marker at
  usb-ios26-drawable.txt:19995 showed glass gone while CA continued
  submitting glass passes at 130-330/s. Another run read nonempty dark
  gray blur input with alpha 255. A capture around 229177-230186 in the
  latest USB log likewise shows glass submissions near gate timeouts,
  but no visual marker for those specific frames. Check backdrop color
  and which completed frame is presented before changing the frame gate.
- Overlay A/B CI 45195263691 succeeded, artifact 14827448695. Six
  hashes and test signature verified. Installed 9,043,968-byte
  wallpaper-overlay-ab, TWRP readback SHA-256
  ba9aa310b1742655c9039c6b51652da2625cdb6640c8b32a085add0d5c8c37f7.
  Requested 2125 system reboot. Verify application and search for
  "skipped uploaded wallpaper test layer". Rollback package
  build/a71-ios26-stop-wallpaper-overlay-ab.payload moves the opt-in flag.
- Commit e3be5d8 adds actual compute entry names to DISPATCH and a
  separate opt-in ARCBIND trace (first eight VariableBlurrer bindings,
  sampler view ranges and image slots/levels/format, no pixel readback).
  Metal CI 45196487100 started. The trace records bound slots, not the
  shader-selected slot for each invocation.
- Overlay A/B boot applied 13/13 with errno/sync/clear zero (USB line
  252852). Eight logged skips followed live IOSurface 60 (270831-270903),
  proving the narrow flag reached the observed second-layer sequence.
  Framebuffer reached 888 swaps at 157 s. In the same boot, remaining
  adjacent same-source opaque/source-over pairs used surfaces 55/56/57.
  The skip experiment addresses the distinct CPU-upload sequence only.
  Other non-adjacent CPU texture draws remain, e.g. 1839/1870. Visual
  comparison is still unavailable. Legacy HFS allocation warnings
  occur in this boot and in the pre-test logs (see 2026-11-19 survey).
- Glass CI 45196487100 succeeded (artifact 14828243003). Six hashes
  and ARCBIND signature verified. TWRP readback SHA-256 for the
  9,039,872-byte arc-bindings payload:
  1d33225ca7d29e7d17cdedba963fbdf180afa7ba2f6eae8a25dcf0fca41569c3.
  On 2125 it applied 12/12 with errno/sync/clear zero (USB 287536).
- USB 301460-301467: all eight alternating passes are
  VariableBlurrer::downsample. The full pyramid sampler exposes L0-L9,
  its writable image aliases include i3=L1 and i4=L2. L1/L2 resource
  views are present, so missing host bindings alone do not explain
  alpha loss. Need distinguish source LOD/value from runtime image
  slot actually selected by the shader. The first L2 intermediate is
  a single-level output separate from the pyramid, useful as a
  diagnostic boundary. No per-dispatch pixel readback in this build.
- User stepped away and asked for autonomous verification. Commit
  4a6f960 adds opt-in ARCTEX for the first four Mercury downsample
  destinations (intermediate L0, pyramid L1, intermediate L0, pyramid L2).
  It maps at most four BGRA8 textures and samples an 8x8 grid after each
  dispatch. The mapping is synchronous and may alter timings, so use it
  for texel contents only. Patch applies locally. Metal CI 45198864092
  started. No need for a gesture to generate these dispatches on boot.
- ARCTEX CI 45198864092 succeeded (artifact 14830467420). Verified six
  file hashes and ARCTEX signature. TWRP readback matched the 9,043,968
  byte arc-texels payload SHA-256
  352428eee649012a7123213595ce202252c703e66cd700af452cc904ed523852.
  Applied 13/13 (USB line 331617), including moving the overlay test
  flag aside. Owner saw black on Earth, then changed selection and
  reported yellow. The USB log also recorded repeated Mercury SIGSEGV
  immediately after the first instrumented dispatch. Discard ARCTEX
  readings (the two zeros in lines 370999-371001 are inconclusive).
- Wrote the 8,192-byte stop-arc-texels package, verified readback
  d6176370a1842288ebeb164501c2cd8fcb685400fcb156f6d6335262baa6ca09,
  and requested system reboot. Owner said the reboot interrupted
  wallpaper selection. Pause device commands while the owner
  selects the wallpaper. Passive USB observation only until they
  finish. Do not re-enable the synchronous ARCTEX measurement.
- Owner reported all wallpaper symptoms persisted and asked for advance
  notice of changes and autonomous screenshots. Repeat-pass test at
  2c5aa18 is independent of the negative uploaded-overlay test. Guarded by
  sweet-native-wallpaper-repeat-test. It skips the exact same IOSurface
  source-over draw immediately after an opaque fixed-shader draw with the
  same two render targets and command buffer, full viewport/scissor
  where explicit, no depth, and six vertices. Does not prove vertex
  coordinates match or establish a production compositor fix.
- CI 45201385171 passed, artifact 14832920148. Six hashes, repeat
  signature, and removal of ARCTEX verified. TWRP readback of
  wallpaper-repeat-ab (9,039,872 bytes) matched
  d0da34f792fe3e2c1df80c4283d5d1448cb462635be406556e4032692af34a62.
  Requested system reboot. Confirm application and matched passes.
- USB screenshot work cde252a (xnu 2126, CI 45202143188). Existing
  sweetdbg screenshot client has no reachable phone service in this
  setup. Added opt-in ACM command a71:shot, downscaled read of panel
  scanout, and shot-log decoder. Patch applies on staged sweet_usb.c;
  synthetic decoder test passed. Kernel and device tests pending.
- Repeat test on boot 2125 applied 12/12 with errno/sync/clear zero
  (USB 418765). Eight bounded "skipped repeated wallpaper IOSurface"
  confirmations at 435729-435806 (surface IDs 32, 34, 35) show that
  the duplicate live-surface path was exercised. Frame copies continued
  (22.83/s in the 94 s window, USB 436680). No visual confirmation.
  2126 screenshot build continues separately (CI 45202143188).
- Owner confirmed repeat-pass test moved the visible overbrightness
  off the ordinary screen; still visible while lowering Cover Sheet.
  The same boot shows two distinct source-over inputs (Mercury
  IOSurface 39 + CPU-uploaded texture 0x14d050500, USB 436408-436409,
  437299-437300 and 437311-437318). Keep the repeat test enabled for
  comparison. The old uploaded-overlay flag had tested only the most
  recently uploaded object. Commit 8d3d9d7 keeps the matching upload
  identity on each texture instead. Metal CI 45203006744. Evaluate
  when available, coordinating any next reboot with a progress message.
- Per-texture CI 45203006744 succeeded (artifact 14832856935). All
  six hashes and both test signatures verified. Wrote
  build/a71-ios26-cover-sheet-per-texture.payload (9,039,872 bytes);
  TWRP readback SHA-256
  f1c71a2ab52493befa9785c721b32bb33b5a0d7c09085b752f3021485b4cbe4f.
  Booted into iOS with both repeat and per-texture overlay tests.
  USB 512868 and 512901 show the CPU-uploaded layer was skipped after
  IOSurface 39. Framebuffer continued (604 swaps by 148 s, USB 523484).
  Visual result for Cover Sheet is pending. 2126 screenshot CI
  45202143188 still building XNU; ramdisk artifact exists.
- Owner's visual result for the per-texture Cover Sheet test: unchanged.
  They also see the second wallpaper appear briefly during app launches.
  Logs confirm the A/B skipped some candidate passes, so that alone is
  insufficient. Do not attribute the symptom only to Cover Sheet.
  Compare transitions and check premultiplied color and blend inputs.

## 2026-11-23 — USB screenshot verified; owner handles Cover Sheet

- XNU CI 45202143188 succeeded (kernel artifact 14833750517).
  kernel.development.sweet matched
  83ff16dffb78e927310421140ee42bb30679a7ceb4b1c273dcd384da5bacddc6.
  Packed build/a71-ios26-2126-usb-shot.img, 22,478,848 bytes, SHA-256
  8f1d44cf2457f0e60df38e3edadbfc491859493e4f513b42033e2d376953932b.
  Boot args matched 2125 with only sweetusbshot=1 added. TWRP verified
  old 2125 prefix then wrote only boot and matched the new readback.
  Booted to iOS and reached 479 swaps at 89 s (USB log).
- Sent a71:shot using the USB logger. Complete 180x400 RGB capture
  extracted and visually inspected at build/a71-2126-first-screen.png
  (ignored). It shows the home screen with wallpaper visible.
  Use the same command to take the Cover Sheet screenshot after the
  owner opens it. The owner explicitly said they can open it themselves
  and asked to stop. No further device actions.
- Optional 2127 gesture commits aa20183/2b90329 remain in Git but were
  never flashed. CI 45205742994 for the earlier post-release variant
  was dispatched before the owner narrowed scope. The working device
  uses 2126; no gesture build is needed to capture the owner-opened
  Cover Sheet. Repeat-pass Metal test remains enabled; the per-texture
  Cover Sheet test was visually negative. App-launch overlay and both
  glass defects remain open.

## 2026-11-23 20:31 — new session; device still on 2126

- Remote Control on. USB logger PID 1960 still appending to `logs/usb-ios26-poster-readonly.txt`; COM7 present.
- Sent `a71:shot`; new 180x400 frame `build/a71-2126-now.png` (ignored) shows the home screen with wallpaper,
  phone clock 7:30. Waiting for the owner to open Cover Sheet, then repeat `a71:shot` to capture it.
- Owner opened Cover Sheet; `a71:shot` captured it as `build/a71-2126-cover-sheet.png` (ignored, SHA-256
  4137d2ce..., phone clock 7:31). Observed: lock-screen date/clock, flashlight and camera buttons are drawn; the
  right part of the frame, from the clock to the bottom, is washed out near-white/pale blue over the Mercury
  wallpaper's curved edge. The home-screen shot a minute earlier shows the same curve with a much paler wash.
  The repeat-pass and per-texture Metal tests are both still installed. This is the first captured frame of the
  overbright symptom; it is not yet matched to USB draw lines.
- Matched the Cover Sheet shot to `logs/usb-ios26-poster-readonly.txt` (boot from line 541048, shot frame at
  571689). Observed:
  - The screen was static when captured: `SWEET FB` swaps stayed at 1580 from up_s 349 to 359 (571412, 571586).
  - During the slide (570351-570424) backboardd drew source-over IOSurface 40 and the CPU-uploaded texture
    (src 0x135278980, "IOSurface 0") into all three render targets. They do not appear after 570424.
  - The last wallpaper draws before the screen went static: opaque `Ixrg` + source-over `Isrc` pairs of the
    same surface into the same target (IOSurface 30/29/28, 570645-570810), ending with 10966 Ixrg 28 -> 11082
    Bsov 28 (rt e80) and 11112 Ixrg 30 (rt e00). The repeat-pass test is active in this boot ("skipped repeated
    wallpaper IOSurface 28" x3, "... 30" x5), but its log is capped at 8 lines, so whether 11082 was skipped is
    not shown.
  - Surfaces 28/29/30/40 are `BGRA` 828x1792: Mercury renders them as Metal format 81 (sRGB), backboardd samples
    format 80 (unorm). Luma-boost draws are skipped in both processes (`/var/local/sweet-mtl-skip-luma-boost`).
    No Mercury shader compile errors in this boot.
  - DRAWLOG reports "armed for 800 draws" every 10 s but no `DRAW` lines appear anywhere in this boot, so the
    non-wallpaper passes of the final frame (where glass/dim layers would show) are not in the log.
- Guess (not proven): with the Cover Sheet layers gone from the final frame and the repeated pass skipped, the
  remaining wash is either already in the Mercury surface content or comes from a non-wallpaper pass that
  WALLDRAW does not log. Next: fix why DRAWLOG prints nothing on this build, or read back IOSurface 28/30
  pixel stats (left planet area vs washed right side) at the Ixrg draw, then compare with the screenshot.
- Why DRAWLOG printed nothing: `/var/local/sweet-native-drawlog-metadata-only` (installed for the Cover Sheet
  trace) made `native_drawlog_draw` return after WALLDRAW. `5f19bbf` keeps the DRAW line in that mode and skips
  only the GPU readbacks (TEXSTAT), and adds opt-in WALLREGION (`/var/local/sweet-native-wall-regions`,
  backboardd): 3x4 grid of mean BGRA and alpha-0 share of each full-size wallpaper source at WALLDRAW, at most
  every 5 s and 40 in total. Series checked on an LF donor copy (mip-views -R, then all three). Metal CI
  `45207554477` building. Plan: package bundle + wall-regions flag, keep metadata-only, drawlog-every and the
  repeat/single-layer tests as they are; then screenshot Cover Sheet and compare grid cells with the shot.
- CI `45207554477` succeeded (artifact `14835232068`); six hashes match build.json; WALLREGION strings in
  SweetMetal2. `build/a71-ios26-wallregion.payload` (bundle + `/var/local/sweet-native-wall-regions`), TWRP
  VERIFY OK `4d13ff4bb3798dc4bc0b6eec2ad99af595c2d6d8ee3079e5aad8a9e24567efdd`, boot still 2126 (`8f1d44cf...`).
  Sent to TWRP with `a71:recovery`, rebooted with `twrp reboot system`; `SWEET PAYLOAD: finished 12/12 errno=0`.
  This boot starts at USB log line 594274. DRAW lines are printed again (metadata-only, no readbacks).
- WALLREGION (3 cols x 4 rows, mean B,G,R,A / % alpha-0), observed:
  - Mercury live surfaces 34 and 35 (drawn `Ixrg` then `Isrc`): RGB normal, alpha low and uneven: row 0 cols 0-1
    A=0 (100% clear), r0c2 A~55 (52-59% clear), r1c1 A=23-56 (77-90% clear), r1c0 A~119-159, row 2 A 235-255
    except r2c2 ~99-117, row 3 A 128-214.
  - Surfaces 39 and 42 (`Isrc` only, same RGB as 35/34) are A=255 everywhere: opaque snapshots.
  - So the earlier finding holds per region: the source-over pass of a live Mercury surface over its own opaque
    pass gives src*(2-a); the top and the right side, where alpha is lowest, wash out most, as in the screenshot.
- Second Cover Sheet shot on the WALLREGION boot: `build/a71-2126-cover-sheet-2.png` (USB line 633740), same wash.
  Frames kept swapping (~10/s). DRAW window 632355-633739, observed per frame on the 828x1792 targets: `Ixrg` of
  live Mercury IOSurface 35 (11227, 11324), then NOT a source-over repeat but `PBGRAXm_TimgBdsoA2Xhfn_Isrc` with
  a 256x1 RGBA16F texture (11228, 11325), then Cover Sheet's blur/glass and text draws. Snapshot IOSurface 32
  (A=255) is drawn `Ixrg` on the other targets. So the repeat-skip test cannot apply on Cover Sheet.
- Guess (not proven): the Ixrg pass writes Mercury's alpha into the frame (CoreAnimation expects alpha ignored),
  and the `Bdso` pass blends by destination alpha, so the gradient shows where Mercury alpha is low (top, right),
  which is the washed shape. `a213472`: opt-in `/var/local/sweet-native-xrg-alpha-one` (backboardd) gives an
  IOSurface texture the swizzle (r,g,b,one) the first time CA draws it with an `_Ixrg` shader; logs `XRGALPHA`.
  Series check passed. Metal CI `45210012076` building. Expect: Cover Sheet and home screen not washed.
- Owner said "kernel ready": XNU CI `45205742994` (aa20183, 2127 gesture, capture after release) succeeded.
  2b90329 (capture before release) was never built. Not packed or flashed; the owner opens Cover Sheet by hand.
- **Brightness fixed (owner confirmed).** Metal CI `45210012076` (a213472) succeeded; six hashes match build.json.
  `build/a71-ios26-xrg-alpha.payload` (bundle + `/var/local/sweet-native-xrg-alpha-one`), TWRP VERIFY OK
  `176a26f07692cafc2bc41f881384bd7a3686e30209854aa2e1a8ca3ae7c08322`, boot still 2126; applied 12/12 errno=0
  (boot from USB line 654840). Log: `XRGALPHA enabled`, then IOSurfaces 25, 26, 27 (828x1792) set to alpha one
  (rc 0). Owner: "brightness is normal". No backboardd/SpringBoard crash or panic seen at 80 s.
- Still installed and now probably unnecessary: wallpaper repeat-skip test, single-layer test, luma-boost skip,
  drawlog-every + metadata-only, wall-regions. Next: confirm Cover Sheet and app launches by screenshot, then
  remove the A/B test flags one at a time and make the Ixrg alpha-one behaviour default (no flag).
- After the Ixrg fix (owner + shot `build/a71-xrg-home.png`, USB line 680297, Cover Sheet): wallpaper no longer
  washed, but **the lock-screen date and clock are not visible**. The clock glyph draws are still issued
  (`PBGRAXm_TimgBvcmA2Xhf_Ialp`, A8 glyphs 1xx x112, plus `TkfhBvcm`/`TdfgBvcm`/`TcimBvcm` passes with RGBA16F
  backdrops; 90 Bvcm draws in window 678709-680296 vs 121 before), so they render but produce no visible change.
  Guess (not proven): the vibrant colour-matrix (`Bvcm`) result depends on backdrop/frame alpha, which was low
  before the fix and is 1 now; or the text was visible only through the old alpha holes. Needs the Bvcm shader
  (LLVM dump of the QuartzCore metallib in the VM) and its uniforms before changing anything.
- Owner: glass inside the wallpaper still wrong and colours slightly off; sent the reference Sky wallpaper
  (light cyan top-left, mint disc, blue disc, the big glass arc refracting deep blue at the bottom right). On the
  phone the area under the arc is flat pale lavender/grey and the top-left is beige. Link to an older finding:
  Mercury's blur pyramid (blurredBackground, 414x896 fmt 81) had L2-L8 near-white with A=0 — that matches both
  the flat pale arc and the low alpha WALLREGION found exactly in that area. Next real fix is in Mercury's
  VariableBlurrer downsample chain (why levels >= 2 are white and transparent), not in backboardd.
- Clock fix attempt `a9b6ab0`: the alpha-one swizzle is now per draw. Frontend marks the slot-3 IOSurface texture
  of each `_Ixrg` draw with `rwa_texture_mark_opaque` (thread-local, cleared after `mesa.render_draw`); the
  backend binds a separate `view_opaque` (alpha = 1) for that draw only, so every other pass (clock vibrancy,
  `Tbds`, blur) sees Mercury's real alpha again, as before the fix. Same flag file
  (`/var/local/sweet-native-xrg-alpha-one`). Backend draws bind synchronously (bind_stage in render_draw).
  Known leak: `view_opaque` is not released when the texture is destroyed (one view per Mercury surface).
  Series check passed. Metal CI `45212718081` building. Expect: normal brightness AND visible clock.
- **Wallpaper glass cause found (offline, not yet verified on the phone).** `air2nir --ll` of Mercury's
  `VariableBlurrer::downsample` (VM, `research/metallibs/0018.metallib`): uv = (gid + 0.5) /
  (get_width/get_height(target, lods.y)), sample source at lods.x, write target at lods.y. For an image
  (written texture) `query_texture` called `nir_image_size(binding, lod)` on the single-level view of level 0,
  so the size was always level 0's: each pyramid level was built from the top-left corner of the previous one,
  and L2..L9 converged to the top-left corner texel (pale, alpha 0). That explains the identical L2-L8 means
  (232,226,195,0), the "rotated/zoomed" background in the arc, the flat pale arc and the low alpha WALLREGION
  saw in the arc area. Fix: size at level k = max(1, size0 >> k) (array layer count kept). air2nir rebuilt in
  the VM with the patched AIR sources: downsample emits ushr/umax; Mercury metallib 29 ok / 15 fail (as before).
  Commit after `05ac94e`; Metal CI dispatched (carries the per-draw Ixrg clock fix too).
- **Wi-Fi reset cause (iOS 26, found from logs + iOS 16 history):** the 2026-11-20 Wi-Fi boots had
  `sweetsmmuwlan=1` but no `sweetsmmuprobe=1`, and zero `SWEET SMMU` lines. In the kernel (sweet_rpmh.c, also
  2126) `sweet_smmu_wlan_stream()` runs only inside the sweetsmmuprobe thread, so WLAN stream 0x240 had no
  SMR when the firmware started DMA after "12 rings programmed" -> SoC reset. Same as iOS 16 wave5 -> wave6
  (docs/ios16-notes.md). Packer `--wifi` now adds `sweetsmmuprobe=1` (this also runs the ADSP audio bank
  setup, default sweetsmmuadsp=1, as on iOS 16).
- `build/a71-ios26-2126-wifi.img` (22,478,848 bytes, SHA-256
  `75ed4e9a4da024f7f5962115b8760f8c7b5e2d1a51f4e9a9b79834d5687f22c2`): 2126 kernel (83ff16df...), running
  2126 options + `--wifi`; left out `--usb-shot` and `--dtlog` (command line 593 of 607 bytes). Not flashed.
  Before flashing, in TWRP: check that live `/System/Library/xpc/launchd.plist` still has the wland job and
  that the wland/netsvc/firmware files from the wifi payload exist (launchd.plist was restored to the original
  once after the Wi-Fi payload, 2026-11-20). Expect `SWEET SMMU: WLAN 0x240/... -> CB.. via SMR.. -> ok`.
- Glass+clock build: Metal CI `45213963180` (d2a9846 = 328065b size fix + a9b6ab0 per-draw Ixrg) succeeded,
  six hashes ok. `build/a71-ios26-glass-clock.payload` (bundle only) TWRP VERIFY OK
  `95cf91416e3123f67e821f09e7fc150d728aced7549d8f65104e3882a73bf025`, boot unchanged 2126, applied 9/9
  (USB from line 727786). Owner: first boot had no wallpaper (no crash; backboardd drew no full-size wallpaper
  surface). After the owner's reboot (line 749492) the wallpaper is drawn: WALLREGION of IOSurface 26 is much
  darker in the arc/right cells (e.g. r0c1 53,25,18 vs 112,64,51 before; r1c2 78,40,25 vs 161,108,86), alpha
  pattern unchanged. Home shot `build/a71-glass-fix-1.png`. Owner's visual verdict and Cover Sheet clock pending.
- TWRP read-only check (same visit): live launchd.plist (693 jobs) has org.ios-sweet.wland (`/var/local/bin/wland
  auto`, RunAtLoad); /var/local/bin/{wland 250256, netsvc 88160}, /var/local/fw/{modem,rmtfs,rw}. Copy of the
  plist in ignored research/wifi26/.
- Owner: glass transparency is now right, but the double wallpaper is back on the home screen (Cover Sheet tones
  right, home wrong). Log of the current boot: IOSurface 25 drawn `Ixrg` then `PBGRABsovXm_TimgA2Xhf_Isrc` into
  the same targets (~10 pairs per window). `6e6b0fa`: a texture already drawn as `Ixrg` is also sampled alpha 1
  in that `Isrc` pass (per draw). Metal CI `45215868777`.
- Owner: long-press on the lock screen makes everything crash (cannot delete wallpaper presets). Not in the
  current boot's log. Known from 2026-11-22/23: PosterBoard terminates MercuryPosterExtension at its 10 s
  scene-create watchdog (0x8BADF00D) when the editor opens (Mercury blocked in mutex/usleep waits), and
  PosterBoard itself once aborted with NSInvalidArgumentException (nil object) after the snapshotter. Mercury
  command buffers complete in ~130-300 ms each (async completion latency_avg ~175 ms). Plan: next package also
  moves the backboardd diagnostics aside (drawlog-every, drawlog-metadata-only, wall-regions) to cut load,
  then the owner long-presses once while USB logs, and the fresh crash is diagnosed.
- Home-wall build (6e6b0fa, CI `45215868777`, six hashes ok): `build/a71-ios26-home-wall.payload` VERIFY OK
  `a672957d...`, applied 12/12 (USB from 827035), also moved drawlog-every, drawlog-metadata-only and
  wall-regions to `*.a71-off-1123b`. First boot black wallpaper again (owner rebooted; second boot 845849 drew).
  Owner: while lowering Cover Sheet the wallpaper is too bright for a second WITH the clock, then the clock
  disappears and the wallpaper is not bright; colours still wrong. Owner: stop the alpha hacks, fix the rendering.
- Interpretation (guess): the clock is visible while the opaque snapshot shows; when the live Mercury surfaces
  are composited (now forced opaque in Ixrg/Isrc passes) the clock is covered. The alpha-one compositor hacks
  are the wrong direction; the remaining wrong colours/alpha come from Mercury's own rendering.
- Mercury rendering lead: `space::rasterizeCylinderFragment` and `space::rasterizeBackgroundFragment` log
  "reads texture 3 and nothing is bound there: a zero texel is bound instead". In the cylinder shader texture 3
  is `secondaryGoboTexture` (light pattern; textures 0 albedo [fc spaceEnableAlbedoTexture], 1 normals, 2 gobo,
  3 secondaryGobo, 4/5 tertiary/quaternary [fc spaceEnableExtraGobos], 6 environmentDiffuse). Frontend binding
  (setFragmentTextures) loops correctly, so Mercury itself bound nil there; only one 512x512 R8Unorm_sRGB upload
  and one 512x256 f16 upload seen. Why the second gobo is nil is open (asset load or a texture creation path).
- Owner asked to delete their wallpaper presets (editor long-press crashes). Package
  `build/a71-ios26-presets-off.payload` (`034b3832...`, 1 entry): mv
  `/private/var/mobile/Library/Application Support/PRBPosterExtensionDataStore` ->
  `...PRBPosterExtensionDataStore.a71-backup-1123` (folder 61, Extensions, GalleryCache, the SQLite db). Written
  in TWRP (VERIFY OK), boot from USB line 877774. Restore = the reverse mv.
- Owner (important): do not reboot the phone while analysing another problem; work sequentially and announce
  every reboot first.
- **Presets: first attempt broke PosterBoard, fixed.** Moving `PRBPosterExtensionDataStore` away made PosterBoard
  (runs as mobile) fail to recreate it: `Application Support` is root 0755 (from the root build), error 513 on
  "59", then `PBFModalRootViewController initWithScene:dataStore:` assert -> SIGTRAP loop (no new wallpapers).
  Fix without chown: package `build/a71-ios26-presets-fresh.payload` (`321dd6ba...`) renamed an EMPTY mobile 0777
  folder from the backup (`.../61/Extensions/com.apple.Posters.LoadingPoster/staticdescriptors`) to
  `Application Support/PRBPosterExtensionDataStore`. PosterBoard migrated 59->60, no crash; owner: wallpaper
  "looks perfect", clock missing. Old presets: `PRBPosterExtensionDataStore.a71-backup-1123/61/...`.
  Lesson: never recreate mobile-owned dirs under root-owned parents with a package; rename an existing
  mobile-owned dir instead (the installer has no chown).
- Hacks off: package `build/a71-ios26-hacks-off.payload` (`db139684...`, 3/3) moved
  sweet-native-xrg-alpha-one, -wallpaper-repeat-test, -wallpaper-single-layer-test to `*.a71-off-1123`
  (sweet-mtl-skip-luma-boost still on). Owner: everything very bright again; shot `build/a71-hacks-off-2.png`.
- **Mercury alpha is by design.** `space::rasterizeBackgroundFragment` (air2nir --ll):
  `alpha = SpaceCommonUniforms.wantsOcclusion (byte 485) ? 0 : 1`, and `isBackgroundPass` (byte 484) applies
  pow(rgb, 1/2.2). Background rgb is NOT premultiplied (rgb kept, alpha 0). So the surface alpha is an
  occlusion mask for the iOS 26 depth effect: CA draws the surface opaque (`Ixrg`), then the clock, then the
  same surface `Isrc` so the discs cover the clock. Forcing alpha 1 hid the clock; without it the alpha-0
  background adds its rgb again (overbright). Open question = why on Apple the Isrc pass does not add the
  background rgb: either CA's shader premultiplies (function constant) and our driver drops that, or the
  occlusion render is a separate surface whose background rgb is 0. Next: compare surfaces 24/25/26 roles and
  the Isrc pipeline's function constants.
- WALLREGION data (boot 749492) settles the colour question: snapshot surfaces 29/36/67 (`Isrc`, A=255) carry
  exactly the same RGB as live surfaces 24/25 per cell; only alpha differs (live: 0 at the top background, 255 on
  the discs, partial on the arc). Owner: snapshot tones are right -> Mercury's RGB is right; the composite is
  wrong. Mercury's blend state is disabled for all its pipelines (logged), so (rgb, 0) background is by design.
- `5b102f2` (supersedes trace-only `39139d8`, its CI cancelled): flag `/var/local/sweet-native-wallpaper-depth`
  (replaces the xrg flag): Ixrg passes sample alpha 1 per draw; the following `Isrc` pass of the same live
  surface binds a straight-alpha variant of the pipeline blend state (rgb src factor SRC_ALPHA, backend
  `rwa_render_straight_alpha_next`, `render->blend_straight`) = rgb*a + dst*(1-a). Expect: right tones, no
  overbright, clock visible with discs in front (depth effect). Also carries MERCURYOCCL trace (flag
  `/var/local/sweet-native-mercury-occl`). Backend change syntax-checked in the VM (only the pre-existing
  DRM_FORMAT_MOD_LINEAR header error). Metal CI `45221227810`.
- Depth build installed: Metal CI `45221227810` (5b102f2), six hashes ok; `build/a71-ios26-depth.payload`
  (bundle + wallpaper-depth + mercury-occl flags) VERIFY OK `f29542be...`, 12/12 (USB from 964515).
  MERCURYOCCL: every Mercury render has wantsOcclusion=1 (828x1792 bg=0 and 414x896 bg=1 passes, 4x MSAA fmt
  81). backboardd: Ixrg IOSurface 26 alpha 1, "depth pass IOSurface 26 straight alpha" active. No crashes.
  Home screenshot `build/a71-depth-1.png`: not overexposed, tones close to the reference. Cover Sheet/clock
  check pending (owner must wake the screen with the button; it does not turn on by itself after boot).
- **Owner confirmed (2026-11-23): wallpaper, colours and the clock are right** with the depth build (5b102f2 +
  flag `/var/local/sweet-native-wallpaper-depth`). Still installed: sweet-native-mercury-occl (trace, 400 lines,
  can go), sweet-mtl-skip-luma-boost (old test, effect unknown now). The alpha-one/repeat/single-layer flags are
  `*.a71-off-1123`. To do: make the depth behaviour default (no flag) once stable; editor long-press watchdog.
- Owner (depth build): when lowering Cover Sheet, brightness doubles for about a second, then returns to normal.
  Recorded only; not investigated (likely a transition pass over the live surface that is neither the Ixrg nor
  the matched Isrc pass, e.g. the Bdso gradient or a snapshot cross-fade).
- **Wi-Fi test** `build/a71-ios26-2126-wifi.img` flashed in TWRP (readback VERIFY OK `75ed4e9a...`; fallback
  2126 `8f1d44cf...`), boot from USB line 995548. Observed: `SWEET SMMU: WLAN 0x240/0x1 -> CB4 via SMR6 ... ok`
  (missing in all earlier iOS 26 Wi-Fi boots), ADSP audio bank ok, `exec wifid`, `exec wland`.
- Wi-Fi boot result so far: NO reset (first time on iOS 26). wland radio up, scans 2.4/5 GHz channels (WMI
  event 0x4002 per channel), en0 present; wifid asks en0 SIOCGIFCLAT46ADDR (0xc02869c9) and two others
  repeatedly (logged, not answered; harmless so far). Owner: Wi-Fi first showed "unavailable", then appeared.
  Joining a network pending.
- Wi-Fi: Settings shows Wi-Fi on but no networks while wland hears 6 per scan. Cause in the log: `apple80211:
  wifid sets 10 (SCAN_REQ), 5528 bytes: error 22` x5. iOS 26 wifid's scan request is 5528 bytes; the kernel
  (redwood_apple80211.c set_scan) required exactly the iOS 16.5 size 5456. Also CURRENT_NETWORK (103) is asked
  with 2272 bytes (iOS 16.5 result layout 1164) -> the scan-result layout probably changed too (open).
  xnu 2128 (`30c828a`): accept longer scan requests, read the iOS 16.5 part, scan all channels if the channels
  do not decode, log size/version. Kernel CI `45224271413`. Next: pack 2126-wifi options with that kernel,
  flash boot, see whether wifid then asks SCAN_RESULT (11) and with what size.
- Owner's video (`20261123_220813.mp4`, 284 frames, studied frame by frame in scratch): (1) the brief ~20%
  brighter frames come during Cover Sheet slide/unlock zoom transitions: source-over passes of a live Mercury
  surface not yet seen in an Ixrg pass (per-texture rule missed it). `a039da5`: Mercury's driver tags every
  IOSurface it renders into (IOSurface value SweetA71StraightAlpha); backboardd uses straight alpha for any
  `PBGRABsovXm_Timg*_Isrc` pass of a tagged surface (tag cached per texture). Metal CI `45224924579`.
  (2) Flicker = torn frames (black bands, frames 64-65/240-244/256) and frames with only the wallpaper and no
  icons (53-54, 82-83): unfinished frames presented in copy mode (known frame-gate issue, xnu 2125 recopy did
  not cover these). Not addressed yet.
- Wi-Fi join prepared: xnu 2129 (`a5f0e9f`) re-reads iOS 26's 908-byte ASSOCIATE (mode/auth u32, SSID length
  .. key 4 bytes later than iOS 16.5; layout from Bergamota docs/WIFI_IOS26.md). Kernel CI `45225107525`
  (2128+2129) running alongside `45224271413` (2128 only).
- xnu 2130 (`514af8d`): frame-gate cap `sweetfb_gatems`, default 400 ms on the A71 (was fixed 100): frames of
  130-300 ms were copied half drawn (black bands, wallpaper-only frames in the owner's video). Also expected to
  reduce "glass vanishes after a swipe" (glass passes are the slowest part of a frame; see 2125 note).
  Kernel CI `45225448467` = 2128 + 2129 + 2130 (superseded runs 45224271413, 45225107525 cancelled).
- Lock-screen/system glass: CA glass shaders all translate (QuartzCore metallib, VM report: glass_background*,
  glass_foreground*, sdf_gen*, variable_blur*, narrow_blur* ok; only imageblock/tile compute variants fail, not
  used). `25667ee` adds GLASSU (flag `/var/local/sweet-native-glass-uniforms`): first 48 glass_* draws in
  backboardd log GlassBackgroundUniforms (fragment buffer 1, 272 bytes, 68 floats: blur_radius,
  refraction amounts, colour matrices face/bleed/shadow_cm*, opacities) and source/sdf texture sizes. Question
  to answer: does CA ask for glass with zero radius/opacity (Bergamota saw radius/gate 0 every frame), or
  normal values that we render wrong? Metal CI `45225763347` (with Mercury surface tagging a039da5).
- Next install plan (one TWRP visit): boot = 2126-wifi options with kernel 45225448467; package = Metal
  45225763347 + glass-uniforms flag, mercury-occl flag moved aside.
- The 2126-wifi image has no sweetusbshot (left out for the 607-byte limit): `SWEET USB: screenshot request
  disabled`; an extracted "shot" then is an OLD frame from the log. Room found: `sweetfb_hz=0` (kernel default is
  10; 0 and >=60 both give flushticks 1) is one byte shorter than `=60`, enough for `--usb-shot` (607/607).
  Next Wi-Fi image: `--fb-hz 0 --usb-shot --wifi`.
- Owner: blur has a hard edge at its top (lock screen and Settings). Not yet captured (no USB shots this boot).
- Owner photos (2026-11-23 22:20): the iOS 26 top scroll-edge blur (App Library under the search bar, Settings
  under the title) is uniformly strong and ends at a hard horizontal line instead of fading out.
  CA `variable_blur_frag` (pipeline PBGRAXm_TvrbA2Xhfn_Isrc_Isrc): per-pixel level =
  max(0, log2(f(max_blur * saturate(mask_texture.a)))) with mask_texture in slot 4 sampled at texcoord1, source
  sampled at that explicit level. A uniform strong blur means mask.a reads ~1 everywhere (or the level is not
  honoured). A8Unorm is mapped correctly (PIPE_FORMAT_A8_UNORM). Next: the DRAW lines in the log split slot 4's
  description across pieces; capture slot-4 format/size of these draws (GLASSU-style trace or DRAW with
  rejoined pieces) and the VariableBlurUniforms (fragment buffer 1: max_blur, noise, divide, offset, dx, dy,
  fade_mul, fade_add).
- Owner: Settings hangs when it is opened, sent to the background and opened again. Not investigated.
- Pending builds: kernel `45225448467` (2128+2129+2130), Metal `45225763347` (surface tagging + GLASSU). Next
  Wi-Fi image must be packed with `--fb-hz 0 --usb-shot --wifi` (607 bytes).
- Owner: the wallpaper editor shows no buttons at all; everything in it is broken. Not investigated.
- Metal CI `45225763347` succeeded (six hashes ok); package `build/a71-ios26-tag-glassu.payload` (bundle +
  glass-uniforms flag, mercury-occl moved aside) SHA-256 `f54dda8a...` built, not written yet.
- Owner: taking a screenshot on the phone (buttons) no longer shows the thumbnail in the bottom-left corner as it
  did before. Not investigated.
- **Installed (2026-11-23 ~22:40), not yet checked (owner asked to stop after the install):**
  - boot `build/a71-ios26-2130-wifi.img` SHA-256 `9753e65e8d3b04e918c2beb4e0871714ad6ddc9d81e785d22085cfd551a702ce`,
    TWRP readback VERIFY OK. Kernel CI `45225448467` (kernel `5ecd1521...`, matches SHA256SUMS) = 2128 scan
    request, 2129 ASSOCIATE layout, 2130 frame gate 400 ms. Options = 2126 options + `--wifi --usb-shot
    --fb-hz 0` (607/607 bytes; packer now accepts --fb-hz 0). Fallbacks: 2126-wifi `75ed4e9a...`,
    2126 `8f1d44cf...` (no Wi-Fi).
  - package `build/a71-ios26-tag-glassu.payload` `f54dda8a...` VERIFY OK: Metal CI `45225763347` (Mercury surface
    tagging + GLASSU), flag sweet-native-glass-uniforms, mercury-occl moved aside. Boot from USB line 1049600.
- **Check next session:** SWEET PAYLOAD finished 12/12; `XRGALPHA tagged IOSurface`; no brightness jump in Cover
  Sheet/unlock transitions; no torn/wallpaper-only frames (gate 400 ms); Wi-Fi: `apple80211 ... SCAN_REQ` now
  accepted (log line "a scan of 5528 bytes"), networks listed, then a join (ASSOCIATE 908 bytes -> wland join);
  GLASSU lines for the lock-screen glass; screenshots work again (sweetusbshot=1).
- Open items list: scroll-edge blur hard edge (variable_blur mask), Settings hang on reopen, wallpaper editor
  without buttons / long-press watchdog, no screenshot thumbnail, lock-screen glass, depth flag to become
  default, Wi-Fi join.

## 2026-11-24 — Wi-Fi works on iOS 26; Wi-Fi images lost backboardd stderr (fixed)

- New session; Remote Control on. Phone was in TWRP (adb `recovery`); no USB logger was running.
- **Wi-Fi works (observed, 2130-wifi boot in `logs/usb-ios26-poster-readonly.txt` from line 1049600):**
  `SWEET SMMU: WLAN 0x240/0x1 -> CB4 via SMR6 ... ok`, SCAN_REQ 5528 bytes "answered" (2128), ASSOCIATE 908 bytes
  "answered" (2129), wland `join ... WPA2 5220 MHz -71 dBm`, auth/assoc status 0, 4-way handshake, `*** joined`,
  `bridge: link up`, configd added an IPv4 address and a default route via the router (DHCP), and wland counted
  ~20,900 frames sent / ~31,400 received to the IP side by 450 s (41 tx failures). No reset. The network is the
  owner's own (SSID not recorded here: public repo). Still open: CURRENT_NETWORK (103, 2272 bytes) answers error 6,
  wifid ioctls 115/483/485 refused. Package `tag-glassu` applied 12/12 errno=0 in that boot.
- That boot printed no GLASSU / XRGALPHA / GLASSSTAT at all. Cause: the Metal driver writes to stderr, which the
  kernel mirrors to the console only for processes listed in `sweetnull` (default `backboardd,SpringBoard`) or
  `sweetdtlog`; `--wifi` set `sweetnull=wland`, replacing that default. So every Wi-Fi image so far hid the Metal
  driver's diagnostics. Packer now sets `sweetnull=wland,backboardd,SpringBoard` and drops two no-op arguments
  (`sweetfb_noconsole=0`, `sweetfb_direct=0`: both kernel defaults are 0).
- `build/a71-ios26-2130-wifi-bb.img` (22,478,848 bytes, SHA-256
  `cb6850e429fce4162251c865f5b2201122f898e50a9d2e663c0136a64d375de6`): same kernel CI `45225448467` and options as
  2130-wifi minus `sweetpayload=1` (nothing new to install), plus the sweetnull fix and `sweetdtlog=Preferences`
  (Settings reopen hang); 601/607 bytes. TWRP: old boot was 2130-wifi `9753e65e...`; wrote boot, readback VERIFY OK,
  `twrp reboot system`. USB log `logs/usb-ios26-wifi-bb.txt`. Fallback: 2130-wifi `9753e65e...`.
- **wifi-bb boot result (observed, `logs/usb-ios26-wifi-bb.txt`, through up_s 108):** booted on the first try,
  WLAN SMMU ok, Metal published on A618, Wi-Fi rejoined the remembered network by itself and got an address
  (`*** joined`, configd add address). Metal stderr is back: `GLASSU enabled`, 31+ GLASSU lines, GLASSSTAT
  (e.g. `draws 131 glass_bg 6 blur 14`), XRGALPHA depth pass on IOSurface 26. No backboardd/SpringBoard/Preferences
  crash, no panic; only MessagesBlastDoorService sig 5 x5 (seen before). `XRGALPHA tagged ...` (a039da5 surface
  tags) not seen in the first 108 s. `|Preferences|` lines 0 so far (Settings not opened yet).
- First GLASSU answer (lock-screen/home glass): CA does ask for real glass. Two pipelines repeat:
  `glass_background_lph` src 256x160 fmt 80, f0.. = 0.001953 0 0 0.003125 (1/512, 1/320) -71.63 0.1667 0 inf -1 10 6.2 ...;
  `glass_background_no_bleed_lph` src 224x88, f0.. = 0.002232 0 0 0.005682 -24 0.1157 9.6 0.1667 -1 -0.5 2 ...
  Fields f35/f37/f51/f52 read as denormals (~2e-41) and some as inf: those words are not floats (ints, halves or
  a different struct layout). Interpretation needs the GlassBackgroundUniforms layout from the QuartzCore metallib
  (`air2nir --ll` in the VM) before drawing any conclusion; not done yet.
- Next: owner opens Settings, sends it to the background, opens it again (reopen hang) while the USB logger runs;
  then decode GLASSU against the shader's uniform layout.
- **Settings reopen hang reproduced (owner, wifi-bb boot):** owner opened Settings, sent it to the background,
  reopened: hang. Preferences[396] os_log (sweetdtlog=Preferences) is normal through the backgrounding
  (06:43:03 local: `Deactivation reason added`, `invalidateConnection (appDidSuspend)`, `didEnterBackground`,
  RunningBoard `unknown-NotVisible`), last line 06:43:06.577 (an XPC connection cancelled). **Nothing at all is
  logged by Preferences on the reopen**: no crash, no scene activation. Guess (not proven): Preferences stays
  suspended (RunningBoard task hold never released) or is never told to foreground. SpringBoard's os_log is not on
  the console, and the kernel has no suspend/resume trace.
- xnu 2131 (`b9a79b6`): wraps place_task_hold/release_task_hold (task_suspend, task_suspend2, pid_suspend and
  resumes) and prints `SWEET TASKHOLD: hold|release NAME[pid] mode M -> kr: user_stop .. legacy .. pidsuspended ..
  by CALLER[pid]` for processes named in sweetdtlog (at most 400 lines, no new boot-arg). Applies to the staged
  task.c (no other patch touches it). Kernel CI `45417662219` (adreno=true). Plan: pack it with the wifi-bb
  options, flash boot, owner repeats open/background/reopen; expect a hold by runningboardd without a release.

## 2026-11-24 — Settings reopen: Preferences is never suspended; VBLUR first try

- Installed in TWRP (sent there with `a71:recovery`): package `build/a71-ios26-vblur.payload` (Metal CI
  `45419082614` = d1a1aa2 VBLUR logger + flag `/var/local/sweet-native-vblur`) VERIFY OK `fbddd6cc...`, and boot
  `build/a71-ios26-2131-wifi.img` (kernel CI `45417662219`, kernel `c0066ed6...` matches SHA256SUMS; wifi-bb options
  with `sweetpayload=1` instead of `sweetusbshot=1` for room, 601 bytes) VERIFY OK `752b2157...`. First boot after the
  flash did not reach USB for a few minutes, then booted; payload 11/11 errno=0, Metal up, VBLUR enabled.
- **Settings reopen hang, 2131 trace (owner repeated: hung):** the only TASKHOLD line for Preferences was
  `release Preferences[400] mode 1 -> 5: user_stop 0 legacy 0 pidsuspended 0 by runningboardd[27]`: on reopen
  runningboardd's pid_resume fails with KERN_FAILURE because Preferences was never pid-suspended, and no hold of any
  kind was placed on it when it went to the background. So either runningboardd never calls pid_suspend, or the
  call is refused before task_pidsuspend (posix/entitlement check, MAC check, or the macOS-config taskgated upcall
  in pid_suspend: this kernel is XNU_TARGET_OS_OSX). Guess (not proven): the failed resume makes RunningBoard /
  FrontBoard treat the process as broken and never foreground it.
- xnu 2132 (`69f9858`): logs `SWEET PIDSR: pid_suspend|pid_resume(NAME[pid]) -> errno by CALLER[pid] uid N` for
  sweetdtlog processes. Kernel CI `45422080312`.
- VBLUR first try: only `variable_blur_downsample_frag_lph` (PBGRAXm_TvrdA2Xhf_Isrc) draws on the lock screen,
  rendering into its own 256x160 (5 levels) or 224x88 (3 levels) BGRA texture (slot 3); they used up the shared
  64-line limit. `f763b05` gives the chain its own limit of 8; Metal CI `45421629584`.
- Next visit: boot with 2132 + package with the f763b05 bundle; owner opens the scroll-edge blur screen and repeats
  the Settings reopen.
- Owner (2026-11-24, 2131 boot): **flicker gone** (torn / wallpaper-only frames; xnu 2130 frame gate 400 ms works).
  Brightness flash when lowering Cover Sheet still there (a039da5 surface tagging did not fix it; low priority).
- Owner wants Apple ID and all Apple apps. Observed in the 2131 boot: mobileactivationd (root) finds no
  `.../Library/activation_records` (getattrlist e=2): the phone is NOT activated. akd, adid, apsd, identityservicesd,
  appstored, fairplaydeviceidentityd start; fairplayd.H2 is removed from launchd (since 2026-11-19). iOS 16 port:
  Apple ID sign-in failed with "MID is invalid" (anisette Machine ID from adid). Real activation, App Store
  downloads (FairPlay decryption), iMessage/FaceTime (IDS validation) depend on Apple-hardware identity this phone
  does not have; not investigated further yet.
- Owner: App Store downloads wanted; I declined to research FairPlay/activation bypasses (DRM circumvention).
  Owner chose third-party installers. Kernel check: sweet AMFI attaches the XML entitlements of any signature
  (ad-hoc included), so TrollStore needs no CoreTrust exploit here; it cannot decrypt App Store apps.
- Downloaded (owner OK) TrollStore 2.1.1 `TrollStore.tar` (2,429,438 bytes, SHA-256 144dc741...) from
  github.com/opa334/TrollStore releases into ignored `research/trollstore-2.1.1/` (extracted in `x/`).
- `userspace/trollstore/`: `add-root-once.py` adds launchd job org.a71.root-once (root, RunAtLoad, runs
  /private/var/local/root-once.sh, log /private/var/local/root-once.log); `root-once.sh` waits 90 s, then
  `trollstorehelper install-trollstore TrollStore.tar` (TrollStore's own installer path), marker
  /private/var/local/ts/installed.done on rc 0.
- Package `build/a71-ios26-vblur2-ts.payload` (19 entries, SHA-256 ff8d901a...): Metal f763b05 (CI 45421629584,
  six hashes ok) + vblur flag + launchd.plist with the job (694 jobs, from research/wifi26/launchd.plist 261eae97...,
  original copied to /private/var/local/apple-orig/launchd.plist.before-root-once) + root-once.sh + TrollStore.tar +
  trollstorehelper. Before writing: check in TWRP that the live launchd.plist is 261eae97... The job runs from
  the second boot after the install. Not written yet; waiting for kernel 2132.

## 2026-11-24 ~16:40 — Settings hang cause; blur shader read; TrollStore job installed

- TWRP visit: live launchd.plist was 261eae97... (checked with a71-hfs-get), package `a71-ios26-vblur2-ts.payload`
  VERIFY OK ff8d901a..., boot `a71-ios26-2132-wifi.img` (kernel CI 45422080312, 21dbb725...) VERIFY OK 2c01edcd...;
  applied 19/19 errno=0.
- **Settings reopen (2132 + sampling image `a71-ios26-2132-sample.img` ba268ce4..., sweetsample=Preferences
  sweetsamplems=9000, no payload/dtlog):** `SWEET PIDSR: pid_resume(Preferences[376]) -> 1 by runningboardd[27] uid 0`
  and NO pid_suspend call at all. The hung Preferences main thread (symbolicated with tools/sweet-crash.py,
  ipsw in research/ipsw-cli) sits idle: mach_msg2_trap <- CFRunLoop <- GSEventRunModal <- UIApplicationMain <-
  SwiftUI App.main. Then `CRASH Preferences sig 9 ... 0x8badf00d: RBSTerminateContext ... Failed to terminate
  gracefully after 5.0s`: RunningBoard terminated an idle, healthy app after its pid_resume failed.
  Conclusion (strong guess): the EPERM from pid_resume makes RunningBoard give up on the process.
  xnu 2133 (`3456654`): pid_resume of a task that is not pid-suspended returns success. Kernel CI `45428008215`.
  Why runningboardd never pid-suspends apps here is still open.
- **Scroll-edge blur:** VBLUR on the f763b05 bundle logged the main pass: `variable_blur_frag_lph`
  (PBGRAXm_TvrbA2Xhfn_Isrc_Isrc), rt 498x172, source slot 3 512x192 (3 levels), mask slot 4 1x244 BGRA whose alpha by
  16 bands is 255 x11 then 252 213 150 81 22 (a correct fade). Uniforms max_blur 3.84 noise 1 divide 1 offset 0
  dx 1/2048 dy 1/768 fade_mul 1 fade_add 2. Shader (air2nir --ll of QuartzCore default.metallib, VM):
  m = saturate(mask(texcoord1).a); b = max_blur*m; lod = max(0, log2(b<2 ? b/2+1 : b)); 4 taps at
  texcoord0 +- lod*(dx,dy) sampled at explicit lod (sampler mip LINEAR, decoded from the AIR word; mask sampler mip
  NEAREST). Vertex shader: texcoord1 = in.texcoord1 (attr 2) * texmat[1].xy + texmat[1].zw, where texmat is vertex
  buffer 3 declared `float4` (16 bytes) but read as two float4. Checked: the UBO extent prover gives 64 bytes and
  load_ubo range is ~0, so neither trims it. Guess: texcoord1 is constant (attr 2 not fed, or texmat[1] zero), so
  the mask is read at its opaque top everywhere = uniform strong blur with a hard edge. `98262d3` dumps vertex
  buffers 0-3 for the first 6 main-pass draws; Metal CI `45428159073`.
- TrollStore job: launchd now has org.a71.root-once (the plist from the package); this boot ran `exec sh` x5; the
  result is only in /private/var/local/root-once.log (read it in TWRP). Not verified yet.

## 2026-11-24 evening — results of the day (honest state)

- **Works:** Wi-Fi (join, DHCP, traffic; rejoins at boot), TrollStore 2.1.1 (installed by org.a71.root-once,
  opens; screenshot build/a71-ts-1.png), flicker gone (2130). LAN file server for the owner's folder (owner's
  private folder: never look into it).
- **Settings reopen hang: NOT fixed.** Chain of findings: runningboardd got EINVAL from memorystatus_control
  cmd 28 (CONVERT_MEMLIMIT_MB, ~300x) and cmd 18 (SET_PROCESS_IS_FREEZABLE) on this macOS-config kernel
  (no CONFIG_JETSAM / CONFIG_FREEZE) and treated apps as "not managed". xnu 2133 (pid_resume of a running task
  succeeds), 2134 (MEMSTAT log + jetsam setters no-op), 2135 (CONVERT_MEMLIMIT_MB answers, freezer commands
  answer) are in kernel CI 45442592756 (ab799608...), boot `build/a71-ios26-2135.img` a3a77174... on the phone.
  With 2135 runningboardd logs "This process will be managed", no memorystatus failures, cmd 25 accepted,
  pid_resume -> 0. Settings still freezes on reopen (owner). RunningBoard keeps it running-active
  (UserInteractiveFocal), never suspends it (no suspendable assertion), does not kill it. Earlier boots: the
  hung Preferences main thread idles in GSEventRunModal and Preferences logs NOTHING on the reopen = it never
  receives the scene activation. Next: SpringBoard/FrontBoard log on the reopen (sweetdtlog=SpringBoard,...;
  command line is at its 607-byte limit, drop something).
- **Safari crash at launch: cause found, not fixed.** `Safari received a nil container URL from
  LSApplicationRecord which must not happen unless Safari has been deleted` -> NSURL initFileURLWithPath nil.
  LaunchServices has no data container for com.apple.mobilesafari (crash reports exist from 2026-11-23, before
  TrollStore). /private/var/mobile/Containers/Data/Application has 236 dirs (Safari's not identified yet). Fix
  idea: re-register MobileSafari.app with LaunchServices (userspace/wallpaper/register.m registerApplication:)
  from org.a71.root-once (/private/var/local/root-once.sh can be replaced by a package).
- **Scroll-edge blur hard line: NOT fixed.** Verified correct: mask (CPU readback fades), vertices, texmat,
  vertex fetch (VDESC: texcoord1 off 24 stride 48), samplers (source mip LINEAR), shader math
  (QuartzCore variable_blur_frag/vert IR). Settings pass uniforms: max_blur 1.6, fade_mul 12.5, fade_add -0.25:
  the layer's opacity cuts off where the mask is ~0, where Apple's blur is ~0; ours is still strongly blurred
  there (USB shot build/a71-blur-line-2.png, App Library: icons uniformly blurred above a straight line).
  Mask-copy experiment: the 1x244 lock-screen mask was replaced, no visible change reported (Settings' 828x314
  mask was skipped by a 65536 limit, raised in 9eeada6). Sharpness per level (lock screen only):
  L0 512x192 ~1-2, L1 ~2-3, L2 ~3-6 mean |diff| (normal downsampling). Main suspect now: the shader samples a
  higher level than asked: a texture VIEW in slot 3 whose base level is applied twice (view first_level + LOD),
  or LOD ignored. Next: log slot 3 parentTexture/parentRelativeLevel/levelRange and measure on App Library
  (limit per render-target size, not first 4 draws).
- **Glass vanishing after a home-page swipe: not worked on today** beyond reading the old notes.
- Owner wants App Store apps; declined (FairPlay/activation bypass, decrypted IPAs). Telegram from source
  needs the owner's api_id/api_hash (not provided).
- Lessons: command-line budget (607 bytes) broke several test boots (lost sweetdtlog, payload). Trace limits
  on "first N draws" missed the screen under test twice. A `cmd | tail && reboot` chain rebooted after a failed
  pack: use `set -o pipefail`.
- Glass batch test (boot `build/a71-ios26-2135-pay.img` 492b73ec..., package `a71-ios26-glassbatch.payload`
  818d317f...: /var/local/sweet-native-env = `FD_MESA_DEBUG=sysmem,noubwc,nolrz` and
  `IR3_SHADER_DEBUG=nofp16,nouboopt,nopreamble`, both applied per the log): owner: NOTHING changed (blur line,
  glass). So UBWC, LRZ, fp16 precision, UBO push/preamble are ruled out together. Also checked in source: texture
  views pass first_level to Gallium (no double level offset); AIR sample lod-vs-bias maps correctly (is_level ->
  txl); view swizzle is supported by our patch and CoreAnimation never asked for one in the logs.
  The env file now has the batch; revert it to `FD_MESA_DEBUG=sysmem` (the donor default) at the next TWRP visit
  (the extra switches only cost speed).
- Remaining approach for the blur/glass: capture one variable_blur_frag draw's inputs (source chain levels, mask,
  uniforms, vertices) over USB and replay it offline with air_run on softpipe in the VM. Softpipe correct = a
  driver/state problem on the phone; softpipe also wrong = translation semantics.

## 2026-11-24 late — HANDOFF (credits running out): blur/glass capture + offline replay

Owner's only priority now: **glass** (scroll-edge blur hard line, Liquid Glass vanishing). Settings/Safari are
on hold (state above).

**Done and pushed:**
- `6fe80e1` Metal VBCAP: with flag `/var/local/sweet-native-vblur-capture` (backboardd), the first
  `variable_blur_frag*` draw with rt height >= 100 and mask width >= 2 (App Library / Settings scroll edge) writes
  its inputs to the PRE-CREATED `/var/local/vblur-capture.bin` (must exist, mode 0666; backboardd is mobile), then
  logs `SweetNativeMetal: VBCAP written ... N bytes`. Format (little-endian u32): magic "VBCAP1" + 2 zero bytes,
  rt w h fmt, primitive vstart vcount baseVertex indexType (0xffffffff = not indexed) nindices, index bytes;
  vertex buffers 1 (48-byte vertices: float4 pos @0, float2 texcoord0 @16, float2 texcoord1 @24), 2 (mvp
  float4x4), 3 (texmat, 2x float4) as index,len,bytes; fragment buffers 1 (VariableBlurUniforms 32 B), 5
  (noise_scale half), 6 (edr_scale half) as index,len,bytes; textures slot 3 (source chain) and 4 (mask): slot w h
  fmt levels, then each level (w>>l)*(h>>l)*4 BGRA bytes. Metal CI `45448890404` (dispatched, not checked).
- VM: `~/w/work/mesa-25.0.7` now has donor `air-ir3.patch` + `air-metal.patch` applied (meson targets
  libredwoodair / air_metal_test); new build dir `~/w/work/build-sw` configured with
  `-Dgallium-drivers=freedreno,softpipe`. First ninja failed only because the venv was not on PATH (ir3-isa
  generation needs Mako); rebuild started with
  `export PATH=$HOME/w/venv/bin:$PATH; ninja -C build-sw src/gallium/drivers/freedreno/air_metal_test`
  (result unknown). air_metal_test `--draw-vertex FILE.metallib VFUNC FFUNC ...` drives our backend (air_metal.c:
  rwa_render_create / rwa_texture_create / rwa_texture_write / rwa_render_draw / rwa_texture_read) on softpipe
  with RWA_SOFTWARE=1; see run_draw() in air_metal_test.c around line 640.

**Next steps (in order):**
1. CI 45448890404: fetch the artifact into research/ci-RUN, check the 6 hashes against build.json.
2. Package (one TWRP visit via `a71:recovery`): bundle + `text:/private/var/local/sweet-native-vblur-capture=1` +
   an empty file `file:EMPTY=/private/var/local/vblur-capture.bin@0666` + restore the env file to the donor
   default `FD_MESA_DEBUG=sysmem` (the glass batch changed nothing and only costs speed). Boot image
   `build/a71-ios26-2135-pay.img` (492b73ec..., sweetpayload=1, usb-shot, kernel 2135) is fine.
3. Owner opens App Library (scroll a little). The log must show `VBCAP written`. Go to TWRP with `a71:recovery`
   (clean UFS flush) and read the file with `tools/a71-hfs-get.py ADB /private/var/local/vblur-capture.bin`.
4. Write a small replay mode (a new file next to air_metal_test.c, or a mode in it): parse the capture, create
   the source texture with all levels (rwa_texture_create mip_levels=N, rwa_texture_write per level), the mask,
   the 3 vertex buffers with the vertex descriptor above, fragment buffers 1/5/6, render variable_blur_vert_lph +
   variable_blur_frag_lph (QuartzCore default.metallib = research/metallibs-wrapped/w0000_0.metallib, copied to
   VM /tmp/qc.metallib) into an rt of the captured size/format, read it back, write a PNG. Compare rows:
   softpipe gives a smooth fade -> phone driver/state bug; softpipe also shows the hard line -> translation.
5. Phone screenshot to compare: build/a71-blur-line-2.png (App Library, 180x400): icons uniformly blurred above
   a straight horizontal cut.
- VM build-sw second attempt: fails on `xf86drm.h: No such file or directory` (freedreno drm). Fix: in the VM
  `sudo apt-get install -y libdrm-dev`, then rerun the ninja command above with the venv on PATH.

## 2026-11-24 — VBCAP package prepared and host replay smoke test

- Metal CI `45448890404` passed at `6fe80e1`. Artifact `14948301117`, ZIP digest and all six bundle file
  hashes verified. Files are under ignored `research/ci-45448890404/`. Built
  `build/a71-ios26-vbcap.payload`, 13 entries, 9,064,448 bytes, SHA-256
  `882173b9588a14342591277cd69a82f3cbaedda3b9e928fcaf99fd92451d2720`. It contains the bundle, capture flag,
  empty 0666 capture file, and `FD_MESA_DEBUG=sysmem`. Local 2135-pay boot image SHA-256
  `492b73ecf4def762fb4d90ebb95cbb43ab333adbfc6d20ca8718c1acbbe2a203` verified.
- A71 was present on COM7, with no ADB device. Recent USB output shows 2/2 payload entries from the preceding
  boot and repeated iOSRoot HFS inconsistency messages at `hfs_cnode.c:946`. The same warning occurs early in
  this log, before VBCAP. The code detects an invalid vnode type or inconsistent fork/block metadata there.
  The affected files and the state of the volume are unknown. No reboot, flash, VBCAP package install or
  filesystem repair in this session. Before replacing the live bundle, check iOSRoot read-only in TWRP and
  confirm the on-device boot hash. A repair or root replacement requires owner approval.
- VM: installed libdrm-dev and reconfigured Meson so it picks up the include path for drm.h. The host-only
  installer in `tools/install-vbcap-replay.py` enables softpipe, handles the arm64-only CPU counter and
  supplies link stubs for the A71 transport. Ninja built the harness with `tools/vbcap-replay.inc`.
- Smoke test with synthetic VBCAP1 and local QuartzCore metallib: real `_lph` shader links, then softpipe
  aborts in `nir_to_tgsi.c:2864` because the sampled result type is float16. The `_lpf` control with float32
  scalar buffers draws and yields a 16x16 PAM with opaque black under a forced fade factor of 1. This
  confirms geometry and readback but not correct sampling. The runtime reports missing texture 9, the
  optional noise texture, which VBCAP1 does not capture. Next host work is to get a nonzero synthetic
  sample and run the half-float shader on a software backend that supports its texture results. No
  conclusion about the cause of the phone's blur line from these results.
- At session start `codex remote-control start` failed because the installed CLI reports an incomplete
  local package.

## 2026-11-24 — VBCAP installed and armed

- Used `a71:recovery` to enter TWRP. The first 22,478,848 bytes of on-device boot matched 2135-pay
  (`492b73ecf4def762fb4d90ebb95cbb43ab333adbfc6d20ca8718c1acbbe2a203`). TWRP had no HFS fsck.
  Read only, with userdata unmounted: local scratch checker `research/check-live-hfs-catalog.py`
  walked all 31,946 catalog leaves. Volume attributes `0x80004000` included the HFS inconsistent bit.
  Leaf links and record offsets passed. Walked 1,020,392 records versus 1,020,431 in the tree header and
  found 11 data forks whose logical size exceeded their allocated blocks. This was a catalog check,
  not a full volume check. No filesystem repair.
- Owner explicitly authorized VBCAP installation after the scan. Saved the six live bundle files and
  env file in ignored `research/pre-vbcap/`. Local rollback package
  `build/a71-ios26-vbcap-rollback.payload` SHA-256
  `ca60680fd98fa53ec79d3dc78ed3b24be9bbb5cb2deec45ad22f2a580b489343` restores those files and
  removes the capture flag. Rollback package was not used.
- In TWRP the VBCAP payload readback SHA-256 matched
  `882173b9588a14342591277cd69a82f3cbaedda3b9e928fcaf99fd92451d2720`. Reboot reached iOS on USB.
  The active log `logs/usb-ios26-wifi-bb.txt` showed `finished 13/13 errno=0 sync=0 clear=0` and
  `backboardd ... VBCAP armed`. 1x244 mask draws happened and are excluded by the capture filter.
  Waiting for the owner to open and scroll App Library. Check for `VBCAP written` before rebooting
  back to TWRP. Read the capture into ignored storage using `a71-hfs-get.py`.
- VM: built the same harness against LLVMpipe with LLVM 18. LLVMpipe needs plain `load_input` instead
  of the explicit barycentric intrinsics used by freedreno. With that change, FP32 synthetic source
  mips of red/green/blue produced red with the gradient mask and blue with a solid opaque mask.
  This verifies a change in selected mip for the solid mask but does not demonstrate correct
  interpolated mask coordinates. The actual FP16 shader segfaults in LLVM 18 at
  `llvm::Type::getPrimitiveSizeInBits()` after stage link. Both software tests are synthetic.

## 2026-11-24 — owner reports unresponsive touchscreen after VBCAP install

- Before restarting, the USB log showed S6SY771 detected, SweetHIDTouch opened by BackBoard, hardware
  power-button events, and continuing compositor submissions. These logs do not establish that touch
  reports reached BackBoard. No `VBCAP written` or crash of SpringBoard/BackBoard observed.
- Sent `a71:reboot` over COM7. iOS came back on USB with the same boot and bundle. XNU again detected
  S6SY771 and BackBoard armed VBCAP. Waiting for the owner to test touch after the restart. No partition
  write or rollback during this check. If still unresponsive, compare touch in TWRP before changing the
  Metal bundle, and use the saved pre-VBCAP package for a controlled comparison if needed.

## 2026-11-24 — why the first VBCAP did not trigger

- Owner completed the requested App Library interaction. Post-reboot USB trace shows main
  `variable_blur_frag_lph` draws with a 498x172 target and a valid 1x244 gradient mask.
  VBCAP was armed but explicitly rejected every mask narrower than 2 pixels, so the
  recorded draws could not trigger a write. Repeating the interaction with this build
  does not address the filter.
- `8c20816` replaces that mask-width constraint with minimum target dimensions of 100x100.
  Regenerated the Metal patch and checked it applies against the staged mip/blur base.
  Metal CI `45453584064` dispatched from that commit, queued at last check. The updated
  bundle is not on the phone yet. Next fetch and verify the six artifact hashes, rebuild
  the VBCAP package, and test the new capture gate.

## 2026-11-24 — Liquid Glass page-swipe investigation resumed

- Owner prioritizes Liquid Glass disappearing during home-page swipes. The scroll-edge VBCAP
  capture covers a different pass. Earlier visible-state marker on the drawable boot established
  that CoreAnimation continued sending glass draws while the effect was invisible. A later run
  confirmed a populated blur input (dark grey, alpha 255). Those observations do not determine
  whether the glass output or which frame was presented caused the disappearance.
- On 2135-pay after the restart, USB lines around 745048–745674 show glass backgrounds during
  interaction, zero foreground in several windows, and the last visible recopy counter at zero.
  No physical marker aligns those windows with the actual disappearance. Old GLASSU exhausted its
  48-draw budget by line 742482, missing those transitions entirely.
- `5dc8957` keeps GLASSU enabled for later transitions when its flag is present, samples background
  and foreground separately at up to one draw per second each, and adds render-target format,
  dimensions and attachment count. The generated patch passed `git apply --check`. Metal CI
  `45453903456` was in progress and includes the one-column VBCAP fix. Sent cancellation of the
  superseded `45453584064`. No device writes or visual fix verified in this step.

## 2026-11-24 — Liquid Glass transition instrumentation installed

- Metal CI `45453903456` succeeded at `5dc8957`. Artifact `14951265525`, ZIP digest and all six
  file hashes verified. Installed `build/a71-ios26-glass-transition.payload` through TWRP,
  9,056,256 bytes with verified readback SHA-256
  `9cf4a5e32ac86c7f2a11c82e6a0e205d38102ccc32f226085ffc857ced31720b`.
  Package replaces SweetMetal2, enables GLASSU, and renames the VBCAP flag to
  `sweet-native-vblur-capture.paused-45453903456` so blur readback cannot disturb this test.
  Boot stayed 2135-pay and matched its existing hash before installation.
- USB line 759602 confirms `finished 12/12 errno=0 sync=0 clear=0`. BackBoard announced GLASSU
  enabled at 760583. Asked the owner to swipe between home pages and press volume-up once
  when glass disappears. Inspect the new GLASSU records and compositor stats around that marker.

## 2026-11-24 — first marked Liquid Glass disappearance

- Owner's volume-up marker is USB line 769612 on the GLASSU transition build. The window at
  the marker still had 52 glass background draws and zero foreground draws. The
  `glass_background_no_bleed_lph` samples 16 and 17 both targeted 828x1792 with two color
  attachments, source 432x912 BGRA8 with three levels, and 192x128 RGBA16F SDF. Neighboring
  presentation samples kept `gpu_old=3 recopies=0`; swap wait timeouts rose from 53 to 67.
  These are window counters and cannot identify the displayed frame at the button press.
- Verified the 23G90 AIR metadata locally. `GlassBackgroundUniforms` for this shader is
  224 bytes, `blur_radius` at byte 40, `face_opacity` half at 182, `refraction_opacity`
  half at 192. At samples 13, 15, 16, 17 these decode to 3.2, about 1 and about 0.277.
  Half values were recovered approximately from legacy float-formatted words. Do not use
  the words beyond 224 bytes to compare these background uniforms. The marked data shows
  that CA still asks for a glass background with nonzero blur and opacity.
- An USB shot requested after reviewing the marker shows the Home Screen with a dark
  backdrop and barely visible dock outline. Saved locally as `build/a71-glass-after-marker.png`.
  This is a later screenshot, not a capture of the marked frame.
- `1409025` adds optional GLASSPX under `/var/local/sweet-native-glass-pixels`.
  It samples a small region of the source and SDF, then both color attachments immediately
  before and after the sampled draw. Only `glass_background_no_bleed_lph`, at most once
  per three-second bucket. Readback can force synchronization, so compare the visible
  behavior with the preceding no-readback run. Generated patch passed apply check.
  Metal CI `45456029495` dispatched, queued at last check. No new device write or fix verified.

## 2026-11-24 — GLASSPX build installed

- Metal CI `45456029495` passed at `1409025`, artifact `14949729174`. Checked the ZIP
  digest and all six manifest file hashes. TWRP verified the existing 2135-pay boot hash,
  then the write/readback of `build/a71-ios26-glass-pixels.payload` (9,052,160 bytes,
  SHA-256 `5ac1bd6f3949e0ea6de03405f6555c5c02c6969f2d6f05658fb91e7e299ca3a7`).
- iOS returned on USB. Line 784665 reports `finished 11/11 errno=0 sync=0 clear=0`; BackBoard
  reported `GLASSU enabled` at 785718. GLASSPX is additionally enabled by the package. Waiting
  for a home page swipe and either a failure marker or an owner report that the readback
  build changes the visual behavior. No rendering fix verified yet.
- Local rollback to the GLASSU-only bundle is prepared, SHA-256
  `2cd5944eacb6ce355572a3e1629e754b971e8bfbbab21cb203f92ba1bf280886`
  (`build/a71-ios26-glass-pixels-rollback.payload`). It also pauses the GLASSPX flag by rename.
- GLASSPX logs at 790028–790033, 791714–791719 and 791761–791766 show successful reads.
  Source and destination color0 values vary between samples, but neither sampled destination tile
  changes across the corresponding draw. The center SDF tile is all zero in all three samples.
  These are only 16x16 regions and none yet has a disappearance marker on this boot. They do not
  show whether the full SDF or actual glass coverage is empty.

## 2026-11-24 — marked GLASSPX repro

- Owner marked disappearance at USB line 793167 on the readback build. GLASSU 15 and 16
  surround the marker and both request the same glass background with radius 3.2. The
  nearest sampled draw after the marker (793388–793393) had nonblack source data and
  nonzero SDF center data (first RGBA16F texel includes distance -3.25 and alpha 1).
  Both destination 16x16 tile hashes were identical before/after this draw, repeated
  at 794140–794145. This rules out a completely empty SDF for those draws, but the SDF
  center is not necessarily the location sampled by that target tile.
- `a4c9cbd` expands the optional probe to the full clipped render region and logs the
  count of negative-distance, positive-alpha SDF texels. The probe retains its
  three-second sampling buckets and bounds each read to 1.5 Mi texels. The generated patch
  passed apply check. Metal CI `45457948390` was in progress. The new build has not been
  installed, and no visual fix was verified.
- Rechecked all 18 complete before/after GLASSPX groups recorded so far. None changed the
  sampled color0 tile. Eight groups had nonzero SDF center texels with alpha 1. AIR metadata
  for both `glass_background_no_bleed_lph` and `glass_background_sdf_no_bleed_lph` declares
  only render target 0. An unchanged color1 attachment is therefore expected and provides
  no evidence of a failed write. GLASSPX currently samples only the first variant.

## 2026-11-24 — positive control for glass rasterization and presentation

- In the QuartzCore AIR for `glass_background_no_bleed_lph`, the mask is sampled using
  interpolated `texcoord1`. Face coverage multiplies the sampled alpha by a function of
  the sampled distance and its screen-space derivative. A populated CPU-read SDF center and
  nonzero face opacity do not establish what this shader actually sampled.
- `4f6bcea` adds an opt-in positive control. With
  `/var/local/sweet-native-glass-control`, only BackBoard's exact
  `glass_background_no_bleed_lph` color0 store writes opaque magenta. The vertex shader,
  render targets and fixed draw state are unchanged, and the normal shader remains the
  default. If the expected geometry turns magenta, the actual color/coverage computation
  is implicated. If the readback sees magenta but the display does not, follow compositing
  after this pass. If there is no magenta in the expected render region, check geometry,
  rasterization and attachment state. The control has not been installed or validated on A71.
- Direct control CI `45459177121` was in progress. The earlier full-region-only CI
  `45457948390` passed at `a4c9cbd`, artifact `14950648362`, ZIP digest and six file hashes
  checked. Its local bundle-only payload SHA-256 is
  `cd6524fda45b79a920fbe5b9623c307220dc00fb8a4e28ec037ebfe5d3e0c90b`.
  The phone is still on the first GLASSPX build, with no device writes during this review.

## 2026-11-24 — screenshots across glass surfaces

- On the first GLASSPX build, owner opened Control Center, woke the lock screen, and then opened
  App Library. Fresh USB screenshots are kept locally in ignored build files
  `a71-glass-cc-baseline.png`, `a71-glass-lock-baseline.png`, and `a71-glass-library-baseline.png`.
  The corresponding log shot lines are 809941, 810931, and 811735.
- Control Center shows a softened background and some color through controls, with broken bright
  contours and weak fills on several platters. Immediately before the shot BackBoard registered
  98–345 background glass draws per second and the sampled variant was `glass_background_no_bleed_lph`.
- Lock screen shows the wallpaper, visible clock digits, and outline-like flashlight and camera
  controls. Neighboring traces show `glass_background_lph` and other glass draws. Scene-level
  traces do not assign any specific sampled draw to the clock glyphs. Owner explicitly wants the
  lock-screen clock included in visual glass verification.
- App Library shows blurred wallpaper, a visible search pill, and thin contours around the app
  category groups with little discernible glass fill. Owner asks for glass on every category
  group. Nearby BackBoard traces include `glass_background_no_bleed_lph`, with 56 background
  draws in one second, and another sample with a 768x1216 SDF. Blur visible in the wallpaper does
  not establish functioning glass on those groups.
- Positive-control CI `45459177121` passed (artifact `14952576493`, digest and six hashes verified).
  Local control package `build/a71-ios26-glass-control.payload`, SHA-256
  `2b4a0c68fa57c08cc63f1fe14d54032af933af8d75fb456a3611c6998e67e2a8`, activates the exact
  `glass_background_no_bleed_lph` control. The predominantly different lock-screen variant
  requires its own control or trace correlation. No device writes in this screenshot pass.

## 2026-11-24 — positive-control package staged on A71

- `7786a5b` reached the remote branch on retry after GitHub's previous internal errors.
- Entered TWRP via USB; active boot still matched 2135-pay. Wrote the 9,052,160-byte
  `a71-ios26-glass-control.payload` and verified readback SHA-256
  `2b4a0c68fa57c08cc63f1fe14d54032af933af8d75fb456a3611c6998e67e2a8`. Requested system
  reboot. No new USB console or recovery ADB yet at checkpoint; kernel application
  and visible magenta are still unverified. Asked owner to restart if the first
  post-TWRP boot is stuck.
- Prepared `build/a71-ios26-glass-control-off.payload` to pause the control flag with
  a reversible rename, SHA-256 `1489769434569f4a333754d4269518fcc6a21f0274f7e44266d2da5f39b1df85`.
  It has not been written. Check CC and App Library for the control, then disable it.

- A71 subsequently booted by itself. USB line 821391 confirms payload 11/11 with
  errno/sync/clear all zero. BackBoard reported the replacement color0 store at 827455.
  Initial full-scissor GLASSPX samples at 827498–828498 retain the same color0 hash
  before and after the draw, including the sample at 827498 with a populated SDF
  (25,784 inside texels). The USB screenshot taken while waiting was of Home, with
  no magenta visible. No matched CC or Library control screenshot yet. The log
  confirms shader compilation but does not separately tag the shader instance used
  by each sampled draw; still need to verify the target draw and its raster state.

## 2026-11-24 — App Library opaque control result

- Captured App Library with the control flag active (USB shot line 831724,
  `build/a71-glass-library-control.png`). The categories show thin outlines and no visible
  magenta. A nearby full color0 scissor, 828x1462 at 0,85, was unchanged across its sampled
  draw (lines 831550/831552, hash `02de2911`). The small sampled scissors near the search
  pill also stayed unchanged. The compiler acknowledged the diagnostic shader, but the
  existing readback does not tag that exact compiled render instance.
- `cd31387` records exact control draws with color0 write mask, blend enable, depth/stencil,
  viewport, scissor, cull, and geometry count. It also adds a separate opt-in flag
  `sweet-native-glass-control-no-tests` to bypass depth/stencil only on the isolated
  control draw. First compare with normal tests active. Generated patch passed apply check.
  Metal CI `45461712359` was in progress. No further device writes in this check.

## 2026-11-24 — raster-state build passed and ran on A71

- Watched Metal CI `45461712359` through success at `cd31387`, artifact `14954270946`.
  ZIP digest and all six file hashes verified. TWRP verified the 2135-pay boot prefix
  and wrote/read back `build/a71-ios26-glass-raster-state.payload` (9,039,872 bytes,
  SHA-256 `e299eea7c14d810256019fd08a842139cc5f414b4526b78b3567ed85f0395839`).
  USB line 842699 reports 9/9 applied with errno/sync/clear all zero.
- The log now verifies the readback samples actually surround a control draw. At
  847049–847052 and 847080–847083, color0 stayed black with identical hashes across the
  full 256x234 scissor. The marked draw had all four color channels writable (0xf),
  blending enabled, no depth attachment or custom depth/stencil state, no culling,
  six vertices, and a nonempty scissor in the 828x1792 viewport. The depth/stencil
  bypass flag was not used; these samples already had no such test to bypass.
  Check fixed-function blend equations and actual vertex/raster coverage next.

## 2026-11-24 — owner sees a brief pink flash in the control

- Owner reported a small pink flash, then no persistent effect. Exact frame and surface
  of the flash were not marked. On the same boot the log shows two distinct control
  pipelines: initial 828x1792 target draws with blend enabled and unchanged readbacks,
  and a second pipeline at 852848–852868 targeting several smaller textures with blend
  disabled. The second pipeline is a plausible source of the flash; the lines alone
  cannot establish which frame the owner saw.
- `6587fa1` splits the GLASSPX sampling budget between full-size and smaller targets.
  It logs color0's original blend equations and adds a separate opt-in
  `sweet-native-glass-control-no-blend` bypass of blending on color0 for the exact
  diagnostic shader only. No default blend behavior changed. Generated patch applied
  cleanly. Metal CI `45463281101` started, and the local watcher is set to verify and
  package its output. No new patch installed at this checkpoint.

- CI `45463281101` passed at `6587fa1`, artifact `14953064298`, ZIP and six file hashes
  verified. TWRP wrote and verified `build/a71-ios26-glass-no-blend.payload` (9,068,544 bytes,
  SHA-256 `fc910e9b313e96f542a12411497e7c7e3c82dfaed70f3c85885fb29715b1adac`).
  It retains the earlier control and GLASSPX flags and adds the no-blend flag. The 2135-pay
  boot was verified and unchanged. USB line 865718 reports 11/11 applied with errno/sync/clear zero.
- At 871899 the fullscreen control originally had RGB/alpha factors 1/19, add; the
  opt-in bypass was 1. At 871984 its draw showed blend0=0, write0=0xf, no depth/stencil
  or culling. The entire 256x234 color0 scissor stayed unchanged (871982/871985), again
  with nonblack background later (872499/872501). Disabling blending did not restore
  this draw. Next determine actual transformed vertex coverage and output-store execution,
  separately from the small offscreen passes. No fresh owner screenshot yet on the bypass build.
- Local `build/a71-ios26-glass-no-blend-off.payload` pauses just the no-blend flag by rename,
  SHA-256 `dee5c2ffbc2cffe1bdb5c9c04deaf2c67d255d180c01911aee20821b1ce166cc`.

## 2026-11-24 — full-register color exports for Liquid Glass

- The opaque-color control still used the original FP16 fragment export. Disabling
  blending did not change the full-size result. `b2160ae` widens the floating-point
  color output stores of `glass_*` fragment functions to FP32 after the shader's own
  FP16 arithmetic. It does not widen vertex values, depth outputs, or other shaders.
  The generated patch passed apply check. This tests an A618 export-path hypothesis,
  rather than treating the lack of change in the scissor as proof of a specific cause.
- Metal CI `45465178604` started. The watcher is set to verify the artifact and build
  a package that also pauses the opaque-color control, blend bypass, and GLASSPX flags
  so the next visual test uses the normal Glass shader and its normal blend state.

## 2026-11-25 — handoff at owner stop

- Full-register export CI `45465178604` succeeded at `b2160ae`, artifact `14954997992`.
  Verified the ZIP digest and all six bundle hashes. TWRP wrote and read back
  `build/a71-ios26-glass-full-export.payload`, 9,068,544 bytes, SHA-256
  `7e2190a59807a12a3e8bb083d7d51359159cf0dbc46fd049eba297f9c3a67e08`. The active 2135-pay
  boot hash matched before installation and boot was not rewritten.
- This is the currently installed build. USB line 887177 shows 12/12 applied, errno/sync/clear all
  zero. The package paused the magenta control, blend bypass, and GLASSPX readback flags.
  GLASSU still runs (line 888215). Fresh USB shots on this boot are in ignored build files
  `a71-glass-library-full-export-first.png` and `a71-glass-home-full-export.png`.
  App Library categories still look outline-like in the captured frame and the backdrop was
  black. The Home capture also had a black backdrop. A working Glass fix was not verified.
- Follow-up `bad3a9b` retains the full-register exports and disables near/far Z clipping only
  for color-only Glass pipelines. XY clipping and scissor are unchanged. This is a candidate
  for incorrectly clipped compositor vertices, not a proven cause. Regenerated patch passed
  apply check. Metal CI `45466466276` was still running in the bundle build step at stop.
  Local CI watcher was stopped at the owner's request. The remote run and existing USB
  logger were left active. No follow-up artifact was downloaded and no further device writes.

## 2026-11-27 — hackiosx.dev / HackiOS Liquid Glass research (no device or code changes)

- hackiosx.dev is a docs hub (HackiOS, ios-sweet, UniXNU, community ports). Mostly already known here.
  The new part is `Documentation/metal-glass.md` in `oosexgang/hackios-xnu-kernel` (branch `common`,
  read through `gh api` since github.com returned 503). It reports Liquid Glass, the glass clock, the dock
  and search field glass, and blurred alerts drawn on an Adreno 642L (A6xx) via AIR -> NIR -> ir3.
  Their Metal work moved to `components/metal/` in that repo (7–16 Nov, Mesa 26.2.5,
  `components/metal/tools/mesa26/darwin.patch`). Our `userspace/native-metal` is pinned to the older
  `hackios-xnu-userland` `a79ff07` (2026-10-22) and Mesa 25.0.7, so none of that work is in our build.
- Observed: Mesa 25.0.7 `src/freedreno/ir3/ir3_compiler_nir.c:3608` sets the fragment prefetch
  `info.samp_idx = tex->texture_index`. HackiOS's patch changes it to `tex->sampler_index`, because
  QuartzCore samples, for example, texture 3 with sampler 0. Nothing in our tree patches this.
- Guess, not tested: a wrong sampler on prefetched samples in glass/backdrop shaders could explain the
  black backdrop or outline-only glass. Other items in the doc to compare: varyings linked by name and
  packed, constant tables at computed indices reading zeros (now `load_constant`), raster state
  (cull/winding/depth clip) passed through, no Apple4 or tile shading claimed, a mip level taken from a
  constant buffer (VariableBlurrer), and vector shapes (path_rect/path_cubic R32F coverage with one+one
  blending, then path_blit framebuffer fetch `[[color(2)]]`).
- Next: add the one-line ir3 fix to the native-metal Mesa patches, then do a Metal CI build and an A71 Glass test.
- Earlier Z-clip run `45466466276` at `bad3a9b` finished with success (not downloaded or installed).
- `f07378e` adds `userspace/native-metal/mesa-ir3-sampler-index.patch`. Applied by hand with
  `patch --fuzz=0 -p1`, it went cleanly onto stock Mesa 25.0.7. The pinned donor's
  `ir3-round-default.patch` touches the same file only at line 408, so the hunk just shifts. The iOS 26 job
  copies the patch into the prepared donor's `tools/mesa` and adds it to the donor build script's Mesa
  patch list, asserting that list is unchanged. Metal CI `45965091440` (ios26=true) was started
  on `codex/a71-settings`.
- CI `45965091440` succeeded at `f07378e`. Its log shows `ir3_compiler_nir.c` patched twice (donor
  round-default, then ours). Artifact `15182875708` (ZIP SHA-256
  `99d5ff0594fa3a265c2d467eae61feff0eb8eaad97a3cf7ca0519e652068de99`) is in ignored
  `build/ci-45965091440/`, with all six bundle hashes matching `build.json`. It also contains the `bad3a9b`
  Z-clip change. Not packaged or installed yet; the phone is untouched.
- Guess: the sampler fix could cut down on the black backdrop or outline-only glass. Test with the normal Glass
  package flags, matching the full-export package with the magenta control, blend bypass and GLASSPX paused.
- Installed: package `build/a71-ios26-glass-ir3-sampler.payload` (bundle only, 9 entries; the three
  diagnostic flags were already paused by the full-export package), 9,056,256 bytes, SHA-256
  `c6e780c3ef84f29202e2d35da2aa4098da329d0e675c687f70e3a88d6d888fab`, written from TWRP with readback
  `VERIFY OK`. `boot` matched 2135-pay `492b73ec...` beforehand and was not rewritten. Next boot USB log
  `logs/usb-ios26-glass-ir3-sampler.txt`: `SWEET PAYLOAD: finished 9/9 errno=0`, Metal discovery
  published on A618, SpringBoard exec, GLASSU enabled, no panic so far.
- **Owner (2026-11-27): Liquid Glass now works on this build ("ДА!!!"), but there is no wallpaper.** This is
  the first visual Glass success. The build also includes `b2160ae` (FP32 glass exports) and `bad3a9b`
  (no Z clip for color-only glass); which change mattered is not isolated. Strongest candidate: the ir3 sampler fix.
- Wallpaper: on the Nov 24 builds the lock screen and App Library still showed the wallpaper, but the Nov 25
  full-export captures already had a black backdrop. So the missing wallpaper predates this build.
  `b2160ae` and `bad3a9b` touch only `glass_*` fragment pipelines. In this boot PosterBoard starts after the
  Metal backboardd/SpringBoard restart. MercuryPosterExtension opens the GPU (`open type=0x4147`) and creates
  828x1792 surfaces. No Mercury crash or shader refusal is logged. Owner rebooted once afterwards; that
  boot's result is pending. Cause not found yet.
- Also looked at the Galaxy A51 ports (`AnkitChoudhary-1/hakios-SM-A515F`, iOS 16.5, Exynos 9611/Mali).
  Different SoC, touch, Wi-Fi and PMIC, so nothing carries over directly. Possibly useful later: their
  IPv4 DNS fallback for WebKit IPv6 stalls, and their `.ipa` injection (`inject_app.c`, `app_reg.m`).
- Owner after the reboot: **wallpaper is back, everything fine**. So the missing wallpaper was only on the
  first boot after the install and went away after one reboot (cause unknown). Calendar: after reopening it, the
  glass at the top was broken once, then fixed itself before a screenshot could be taken (USB had dropped:
  COM7 and ADB both gone from Windows, so `a71:shot` was not delivered).
- **Settings reopen hang still present** (owner). Next step from the 2026-11-24 analysis: SpringBoard/FrontBoard
  os_log on the reopen. The boot line had 593 of 607 bytes. Built `build/a71-ios26-2135-sbdtlog.img` (22,478,848
  bytes, SHA-256 `5ce03d15ae99b62ab65659b29944b3c8de0dae9f3de1b9e2f70ee3ca672ba7e1`): same kernel 2135
  (`ab799608...`, CI 45442592756) and options as 2135-pay, minus `sweetusbshot=1`, plus `sweetdtlog=SpringBoard`
  (601 bytes). Not flashed yet; waiting for the phone's USB to come back. The current boot is still 2135-pay `492b73ec...`.

## 2026-11-27 — Settings reopen hang: SpringBoard side (sbdtlog boot)

- Flashed `build/a71-ios26-2135-sbdtlog.img` from TWRP. Owner entered TWRP by keys after USB had dropped. Before
  the write, `boot` was 2135-pay `492b73ec...`. Readback VERIFY OK `5ce03d15...`. The bundle with the ir3 sampler fix
  stays installed. Log `logs/usb-ios26-sbdtlog-settings.txt` (SpringBoard os_log from line ~3900; owner
  repro after line 132678). Owner: hung again.
- Observed (SpringBoard, Preferences pid 362): the first launch is normal. Logical Activate completes, the
  Forward Event actions complete, and SBAppToAppWorkspaceTransaction completes after 3.89 s. On home: scene goes Background /
  FG-Active[90] and SpringBoard sends `Logical Deactivate` [0x97a1] (watchdog 10 s). **Neither it nor any later scene
  action is ever completed by Preferences**: Forward Event [0x2891] (watchdog 30 s; then
  `FBSceneSnapshotAction ... anulled`, "Reaping invalid snapshot"), and on the reopen `Logical Activate` [0x2797]
  plus two Forward Events. Then `Process declined watchdog termination with reason: override default is set` and
  `Provision violated for watchdog scene-update` (10 s). Every action sent before the background transition
  was completed. The connection Preferences cancels at background is UIKit KeyboardManagement (normal).
  No backboardd/SweetNativeMetal error, refusal or CRASH in that window.
- Together with the earlier Preferences-side log (it logged didEnterBackground and `invalidateConnection
  (appDidSuspend)`, then nothing, with its main thread idle in the run loop): Preferences handles the deactivation
  but SpringBoard never receives the action replies. Guess, not proven: either the replies are lost in IPC, or
  UIKit holds the deactivate reply until its own background snapshot finishes, and that snapshot never finishes.
  Calendar reopens fine, so this is not general to every app.
- Next: log both sides in one boot (`sweetdtlog=SpringBoard,Preferences` needs 12 more bytes: e.g. drop
  `-noprogress`, which does nothing with `-v`). Check whether Preferences logs its action responses or a snapshot step.
- 2026-11-27 stop: phone sent to TWRP with `a71:recovery` (ADB `recovery`), PC shut down at the owner's request. `boot` = `a71-ios26-2135-sbdtlog.img` (5ce03d15...); for normal use reflash 2135-pay `492b73ec...` (same kernel, with usb-shot). Installed Metal bundle = CI 45965091440 (ir3 sampler fix). Open: Settings reopen hang (next: SpringBoard+Preferences dtlog), Wi-Fi status bar bars missing (not investigated).

## 2026-11-27 evening — SpringBoard+Preferences dtlog boot; corrupt catalog records found

- `11c5450` adds `--no-noprogress` to the packer (drops `-noprogress`, 12 bytes). Built
  `build/a71-ios26-2135-sbprefdtlog.img` (22,478,848 bytes, SHA-256
  `04c875792c5411228eeeaf0f0d9f4df28b563e1adeb3aa796124704be8260bd7`): kernel 2135 `ab799608...`, same options
  as sbdtlog with `sweetdtlog=SpringBoard,Preferences` (boot line 601 bytes). Flashed from TWRP over sbdtlog
  `5ce03d15...`, readback VERIFY OK. Booted, no panic. USB log `logs/usb-ios26-sbprefdtlog-settings.txt`.
  Waiting for the owner's Settings reopen repro.
- Observed, new: SpringBoard's BSSqlite store (FrontBoard application state: `kvs`, `application_identifier_tab`)
  gets `disk I/O error` (Code=10) ~2,400–2,700 times per boot, in this boot and in the earlier sbdtlog boot. The same
  boots show ~2,250 `SWEET HFSINC ... hfs_cnode.c:946` lines (mostly pid 64, 124, 140). That check in
  `hfs_getnewvnode` rejects a catalog file record whose fork size needs more blocks than it has (or a symlink
  longer than 1024): EINVAL on every open, volume marked inconsistent.
- `9b79033` adds `tools/a71-hfs-scan.py` (read only, from TWRP or `--image`). On the original root
  `build/ios26-root-a71-23G90.img`: 239,347 file records, 0 bad. So the bad records appeared on the phone.
- Guess, not proven: FrontBoard keeps app snapshot manifests in that application-state store, so failed writes
  could relate to the Settings snapshot never finishing on deactivate. Next: run the scanner on the phone in TWRP,
  see which files are bad (expect `applicationState.db` / `-wal` / `-shm` under
  `/private/var/mobile/Library/FrontBoard`), then decide on a fix (delete or replace those files by package; owner OK).
- **Owner repro on this boot: Settings hung again.** SpringBoard side as before: Logical Activate [0x7cf2] completed,
  then Logical Deactivate [0xd3c6] (10 s), Forward Event [0xbd73] (30 s), reopen Logical Activate [0x962] never
  completed; `Provision violated for watchdog scene-update`, `override default is set`. Preferences side (pid 615,
  first dtlog of it): at 09:04:17.638 its main thread 7877 logs `Received action(s) in scene-update:
  <FBSceneSnapshotAction>`, SwiftUI state restoration activity, keyboard XPC cancel, `invalidateConnection
  (appDidSuspend)`, background tasks, and at 09:04:17.672 `[automatic cooldown] immediately cooling down due to
  didEnterBackground`. **After that thread 7877 never logs again** (no reaction to the reopen Logical Activate);
  only monitor threads log `unknown-NotVisible` state updates. So the main thread stops handling scene actions
  right after the snapshot action / didEnterBackground. The earlier stack sample had it idle in the run loop, which
  fits a lost reply/main-queue block rather than a busy loop. Still a guess.
- Phone sent to TWRP with `a71:recovery`. Shutdown log: `syncing disks...`, processes killed, `vfs_unmountall(system)`
  `unmount(0) /`, and HFSINC keeps firing during shutdown.
- **HFS root is damaged and not journaled.** `tools/a71-hfs-journal.py` (new): phone root attributes `0x80004000`
  = not journaled, not cleanly unmounted, kHFSVolumeInconsistent set. Original image `0x80000100` (clean, not
  journaled). `tools/a71-hfs-scan.py` (extended: extent map vs totalBlocks, cross-linked extents), output in ignored
  `build/hfs-scan-2026-11-27c.txt`, per-file counts in `build/hfs-overlap-files.txt`:
  - 273,429 file records; 14 records with size > allocated blocks (these are the HFSINC/EINVAL files: e.g.
    `/private/var/db/prng.seed`, several `-wal` files, `linkd.metadatastore.sqlite3-wal` 8.5 MB with 0 blocks);
    22 records whose extents do not add up to totalBlocks, including FrontBoard `applicationState.db-wal`
    (81 blocks declared, 74 mapped; the .db itself passes `pragma integrity_check`).
  - **153 cross-linked extents (~9,500 blocks) shared by two files**, 132 files involved, all under `/private/var`
    (WALs, tracev3, CloudKit, knowledgeC, poster.log, mg-backup, cc-backup, two orphan cnids 469898/506243).
    None in `/System`, the B-trees or the allocation file. Original image: 0 overlaps. Writes to one of these files
    overwrite the other, so damage spreads. Likely mechanism (guess): allocation bitmap not on disk at a hard reset,
    blocks reused after reboot. Fits the earlier sweet history (HFS corruption after unclean panics, journaling planned).
  - Not shown to be the cause of the Settings hang; it can explain the SpringBoard BSSqlite I/O errors and random
    state loss.
- Proposed (needs owner OK, destructive): back up the HFS volume (first 6,291,456 x 4 KiB of userdata) to the PC,
  build static aarch64 `fsck.hfsplus` in the VM, run `-n` from TWRP to see the report, then repair with `-y` if
  acceptable. Long term: journal on the root (mkfs `-J` worked on sweet v4) or at least avoid hard resets.
- Owner OK'd backup + check, then said no backup: the PC backup was stopped at 8.7 GB and deleted. Phone-side SHA-256
  of the first 25,769,803,776 bytes of userdata (the HFS volume) before any repair:
  `14378120c9eb62ef79b0fb9d2588981f7aafce8d70ad9f5a0a069c7978becab1`.
- `fsck.hfsplus` for TWRP: Ubuntu noble arm64 `hfsprogs_540.1.linux3-5build3`, `libc6_2.39-0ubuntu8.12`,
  `libssl3t64_3.0.13-0ubuntu3.16` from ports.ubuntu.com (SHA-256 checked against the Packages index), fetched by
  `research/root-vm/get-fsck-arm64.sh`. Bundle `build/fsck-arm64/fsck-arm64.tgz` (`3d3d38f6...`). Run in TWRP:
  `/tmp/fsck/lib/ld-linux-aarch64.so.1 --library-path /tmp/fsck/lib /tmp/fsck/fsck.hfsplus -f -n /dev/block/sda32`.
- **`fsck -f -n` result (read only, exit 8, "found corrupt and needs to be repaired"):** the same 23 wrong block
  counts / sizes as `a71-hfs-scan.py` (incl. FrontBoard `applicationState.db-wal` 81 -> 74), then
  `Keys out of order (4, 29591)`, where it stopped (bitmap and cross-links not reached). `tools/a71-hfs-node.py`:
  catalog leaf 29591 has thread records in the wrong order (594297 before 594132). `tools/a71-hfs-cnid.py`: those
  thread records are orphans (no file record), left from deleted/renamed files: plists in parent 444564
  (`com.apple.fitcored.plist`, StickerKit, inputAnalytics), `IconState.plist`, MobileAsset analytics, temp `0`
  files. The node also holds the SplashBoard snapshot folder of com.apple.PridePoster.
- Next (needs owner OK, destructive, no backup): `fsck.hfsplus -f -y /dev/block/sda32` in TWRP, rerun `-n` until
  clean, rescan, boot. If repair fails, the fallback is reinstalling the root from `build/ios26-root-a71-23G90.img`
  plus packages (all phone state lost).
- Owner OK'd repair without backup. **`fsck.hfsplus -f -y /dev/block/sda32` failed** ("could not be repaired"):
  it reached `Rebuilding catalog B-tree` and stopped on `Invalid node structure (4, 179)`. Debug rerun shows the
  failure is while writing the *new* tree (`hfs_UNswap_BTNode: invalid node height (1)`, `offsets 1534 and 1535 out
  of order`); the existing node 179 reads fine. Looks like a rebuild bug in the Linux fsck port. The catalog itself
  is unchanged (a following `-n` reports the same 22 block/size errors and the same keys out of order).
- Side effects of the first `-y` run: volume hash changed to `16f59684...` (primary VHB lastMountedVersion now `fsck`;
  any other rebuild writes into free space unknown). Because it was run on the whole 117 GB partition it also wrote an
  alternate VHB at partition sector 229947126 (last 1 KiB of userdata = inside the persistent log ring, not the
  package area). Later runs use a size-limited loop device instead:
  `losetup -S 25769803776 /dev/block/loop1 /dev/block/sda32` (alternate VHB then at volume end, sector 50331646).
- Prepared surgical fix `tools/a71-hfs-sortleaf.py`: permutes only the offset table of leaf 29591 so its keys ascend
  (record bytes and free offset unchanged; first key unchanged; fits between leaf 29585 last key (594000, ...) and
  leaf 29365 first key (594446, '')). Node at volume byte 19248574464, 8192 bytes. Original saved in ignored
  `build/hfs-fix-2026-11-27/catalog-node-29591.orig` (`e6148a88...`), sorted copy `947b6074...`. Dry run OK;
  **not written** (needs owner OK for a hand edit). After writing: `fsck -f -y` on loop1, expected to fix the 22 block
  counts and delete the orphan thread records without a catalog rebuild.
- Node fix: writing only a permuted offset table was wrong (fsck: `Invalid node structure (4, 29591)`; records must
  also be physically in key order). Rewrote leaf 29591 with the record bytes repacked in key order from the saved
  original (`95a12e82...`, readback OK). Then **`fsck -f -y` on loop1 succeeded** ("repaired successfully", exit 0):
  fixed 22 block counts, missing/orphan thread records, directory counts, hard links (dropbear host keys
  469027/469030 and their iNodes), 68 files with overlapped extents (links in `/DamagedFiles`), bitmap and free
  count. `fsck -n` afterwards: "appears to be OK"; header `0x80000100` (clean). `a71-hfs-scan.py` (fixed to ignore
  overflow records past a fork's end) now: 0 bad, 0 overlapping, on both the image and the phone.
- **Then iOS panicked on every boot** (owner photo): `SWEET EARLY PANIC: initproc failed to start -- exit reason
  namespace 2 subcode 0xa` right after launchd maps the dyld cache (the "not in trust cache" lines are normal).
  Persistent log: `CRASH launchd[1] sig 10 ... pc 0x10e00000001 lr 0x1ac46e610` = jump to a garbage pointer from
  shared cache data.
- `tools/a71-hfs-diffmap.py` (4 MiB chunk hashes, phone vs `build/ios26-root-a71-23G90.img`; 1480 of 6144 chunks
  differ) + `tools/a71-hfs-filecmp.py` (per-extent hashes of candidate files): 199 candidate system files are
  identical; **7 dyld cache subfiles differ**: `dyld_shared_cache_arm64e.21`, `.29`, `.31`, `.33.dylddata`,
  `.34.dyldreadonly`, `.35.dyldlinkedit`, `.64` (one extent each, same location and size as in the image).
  Likely the first failed `-y` rebuild wrote new catalog nodes into blocks the under-allocated bitmap showed as free.
  (Guess: the bitmap may already have shown these blocks free before; then iOS itself could have written over them.)
- Fix ready, not run (auto mode needs the owner's OK): `tools/a71-hfs-restore-extents.py ADB IMAGE PATHS --write`
  copies each file's extent from the image back to the same blocks (~0.97 GB) and verifies by hash.
- Owner OK'd the restore. `a71-hfs-restore-extents.py --write` rewrote the 7 dyld cache subfiles from the image,
  each extent VERIFY OK. Recheck: all 206 candidate system files SAME as the image; `fsck -n` (loop1) "appears to
  be OK".
- **Boot after the repair works.** Same boot image (sbprefdtlog `04c87579...`), log continues in
  `logs/usb-ios26-sbprefdtlog-settings.txt` from line 201085: `mounting dirty non-journaled root read-write`
  (the kernel's usual message), launchd up, SpringBoard running (42,843 SpringBoard lines), **0 HFSINC, 0 BSSqlite
  `disk I/O error` (was ~2,400 per boot), 0 CRASH lines, no panic** in the first 55,653 lines.
- Still open: owner check of the UI and the Settings reopen hang on the repaired volume; `/DamagedFiles` holds links
  to the 68 files whose overlapped blocks fsck copied (contents of those /private/var files may be mixed);
  root is still non-journaled, so hard resets can damage it again (rerun `a71-hfs-scan.py` + `fsck -n` from TWRP
  after crashes; never run fsck on the whole sda32 or with a bitmap that is under-allocated before a rebuild).
- **Owner: Settings still hangs on the repaired volume** (so the HFS damage was not its cause). Timing in every
  captured repro: the reopen `Logical Activate` is sent 0.6–0.75 s after `Logical Deactivate` (sbdtlog 00:45:53.00
  -> 53.74; sbprefdtlog 09:04:17.6 -> 18.27; post-repair boot 09:48:51.87 -> next activate), i.e. during the
  background transition. The `FBSceneSnapshotAction` sent at the move to background is annulled by SpringBoard when
  the scene is re-foregrounded (09:04:18.263, "anulled"). The deactivate itself is never answered either.
  Next test asked of the owner: home, wait ~10 s, reopen (and a quick reopen of Calendar for comparison).

## 2026-11-27 late — Settings hang: the app's scene snapshot never finishes

- `tools/a71-scene-timeline.py LOG BUNDLE --from N` (new): SpringBoard/app scene action timeline from dtlog.
- Owner reports: reopen after 5 s worked, then a later reopen hung. Log `logs/usb-ios26-sbprefdtlog-settings.txt`:
  - Working (pid 441, 09:52:09): SpringBoard sends `FBSceneSnapshotAction` + `Logical Deactivate`; the app logs
    `invalidateConnection (appDidSuspend)` and `didEnterBackground`; **snapshot response success after 1.04 s**,
    and only then (1.6 s) `Logical Deactivate completed`. The deactivate reply waits for the snapshot.
  - Hung (pid 441, 09:52:45): snapshot action received, `invalidateConnection (appDidSuspend)` logged, then the main
    thread logs nothing (no didEnterBackground); SpringBoard gets **snapshot `timeout` (code 2) after 5 s** with no
    reopen in between; the later Logical Activate is never answered. Earlier hangs: the reopen came 0.6 s in and
    annulled the pending snapshot; same end state.
  - So the hang = the app-side scene snapshot never completes (and on real iPhones it takes tens of ms, here ~1 s).
    Guess: the snapshot render through backboardd/our Metal driver sometimes never returns. No driver error logged.
- Built `build/a71-ios26-2135-prefsample.img` (`591c63ef...`, kernel 2135, no Wi-Fi to free 88 bytes, usb-shot,
  payload, rtcoff, `sweetdtlog=SpringBoard,Preferences`, `sweetsample=Preferences sweetsamplems=5000`, 587 bytes);
  flashed VERIFY OK; log `logs/usb-ios26-prefsample.txt`. Sampler: from 90 s, every 5 s, 40 samples, all threads.
- **New HFS damage after a clean (synced, unmounted) reboot:** `knowledgeC.db-wal` record says 535 blocks but its
  extents (incl. overflow) map 725; the extra extents overlap 8 tracev3 files that got those blocks. Looks like the
  kernel's HFS truncate leaves overflow extent records past EOF after freeing the blocks (sweet_hfs bug, not a hard
  reset). Not fixed; separate task.
- **Root cause found (sampling boot, owner repro: hung on the first reopen).** `tools/a71-smp-symbolicate.py`
  (new) on `logs/usb-ios26-prefsample.txt` sample 0, Preferences[330] t0 (main thread):
  `semaphore_wait_trap` <- libdispatch semaphore wait <- **CoreBluetooth** `func_1c382102c+188` <- `__CFXNotificationPost`
  <- UIKitCore ... `__UIScenePerformActionsWithLifecycleActionMask`. So on the move to background a CoreBluetooth
  notification observer (CBManager, enter-background handling) waits synchronously and is never signalled; the main
  thread is blocked for good, so the snapshot and every later scene action never complete. (The 24 Nov sample that
  showed an idle run loop was a different case.) Calendar has no CoreBluetooth client.
- `bluetoothd` was exec'd 15 times in this boot (crash/exit loop, exit reason not logged; there is no Bluetooth
  driver on the A71 port). Guess: CoreBluetooth's background call waits for a bluetoothd that keeps dying.
- Options: (a) quick test: drop the com.apple.bluetoothd launchd job (as with fairplayd) so CoreBluetooth gets an
  immediate XPC error, see if the hang is gone; (b) real Bluetooth port (kernel UART + firmware for WCN3990 BT +
  bluetoothd bridge), as the SM7150 donors (ios-flame, DC28088 ios-sweet) did; see docs/a71-radio-port.md.

## 2026-11-27 night — Bluetooth port started (owner: "Full Bluetooth port")

- Already in kernel 2135: `bsd/dev/sweet_bt.c` + `sweet_bt_hci.c` (ios-sweet/Bergamota: QUP0 SE3 UART, rails, QCA
  rampatch+NVM download, H4 kernel control `com.apple.uart.bluetooth`, Broadcom-VSC compat), off unless `sweetbt=1`.
  Root already has the BlueTool stub (`/usr/sbin/BlueTool`, original `.orig`) and launchd sets
  `BT_HCI_TRANSPORT=H4BC:POSIX:com.apple.uart.bluetooth,3000000` for bluetoothd. Missing were firmware + ADT + boot-arg.
- Firmware: stock `A715FXXSBDXB1` AP `super.img.lz4` -> VM (lz4, simg2img) -> `tools/lp-extract.py` (new, LP metadata
  parser) `vendor` (ext4) -> debugfs: `/firmware/apbtfw11.tlv` (214,324 B, `9f56643e...`) and `apnv11.bin` (4,912 B,
  `d5642939...`). "ap" names = WCN3988 in Linux btqca. Copied to ignored `build/a71-bt-fw/` also as the driver's fallback
  names `crbtfw21.tlv`/`crnv21.bin`.
- Packer: `--bluetooth FWDIR` (ADT /arm-io/bluetooth via adt-add-bluetooth.py with those two files, `sweetbt=1`),
  `--arg NAME=VALUE` (extra boot-args).
- Boot `build/a71-ios26-2135-bt.img` (`dee92647...`, no Wi-Fi, dtlog bluetoothd,BlueTool,Preferences), log
  `logs/usb-ios26-bt.txt`: **controller up.** HCI Reset ok, QCA version product 0xa, ROM 0x0201, SoC 0x40020140, patch
  0x0001 -> rampatch (882 segments) + NVM (21) downloaded, patch 0x0002 after, 3,000,000 baud, BD_ADDR set to
  02:53:57:42:4c:31, kernel control registered. bluetoothd connects, its HCI init (Reset, Read Local Version/Commands/
  BD_ADDR/Features, LE setup, event masks...) is answered.
- bluetoothd still restarts: (1) before the controller is up (BT stage starts 30 s after boot + ~31 s download):
  `ioctl(CTLIOCGINFO, com.apple.uart.bluetooth) failed`, fatal reason 1201; (2) after it is up: when scanning starts,
  `AssertFail bcm_vsc.c:1021 : ByteStream_NumReadBytesAvail(*pBs) >= 4` (SIGABRT). Guess: a Broadcom vendor command
  that the QCA controller accepts with status 0 and a short reply is passed through unmodified (compat only rewrites
  status 0x01). Owner: Settings > Bluetooth shows On briefly, list empty; Settings hangs while bluetoothd restarts.
- Next boot `build/a71-ios26-2135-bt2.img` (`97b75ea8...`): same + `sweetbtlog=600 sweetwlandelay=5` to catch the
  failing vendor command in the HCI trace.
- Owner also reports no wallpaper on these boots (not investigated beyond: Mercury and PosterBoard run, no crash;
  in the no-wallpaper boot SpringBoard connects two MercuryPoster scenes and Mercury creates 414x896/456x196 surfaces;
  the good boot logged `Created new lock poster scene`).
- bt3 boot (`build/a71-ios26-2135-bt3.img` `e7eaa5d6...`: bt + `sweetbtlog=600 sweetwlandelay=5`,
  dtlog bluetoothd,MercuryPosterExtension; log `logs/usb-ios26-bt3.txt`). **bluetoothd abort cause:** the WCN3988 sends a
  QCA vendor event `04 ff 05 00 00 10 0a 03` with every "Unknown HCI Command" reply to Broadcom VSCs (0xfce9, 0xfce2,
  0xfe37, 0xfe29, 0xfe3b...; 64 such events); bluetoothd parses 0xff events as Broadcom ones -> `bcm_vsc.c:1021` assert.
  **xnu 2136** (`956ba46`) drops 0xff events in `sweet_bt_hci_rx_packet` when compat is on. Kernel CI `46047765766`
  (dispatched with new `tools/flow/dispatch.py`).
- Wallpaper (owner: none again on bt3): MercuryPosterExtension os_log shows it launching, getting its scene, compiling
  its Space.metallib pipelines, uploading textures and submitting GPU work (20 submits/8 s, 56/10 s, all command
  buffers completed, no errors; HangTracer logged one 0.64 s launch hang). So Mercury renders; the missing wallpaper is
  on the presentation/composition side or in which poster scene SpringBoard shows. Not solved.
- Home screen USB shot on bt3 (`build/shot-home-nowall.png`): black backdrop, dock glass and icons fine, **both top
  widgets are blank white tiles**: widgets do not render either. Process start order (SpringBoard/backboardd Metal
  restart, then PosterBoard, 2x MercuryPosterExtension, WidgetRenderer) is the same in boots with and without
  wallpaper; the two Mercury instances start close together in both kinds. No crash of chronod/WidgetRenderer/
  PosterBoard/Mercury. Next: a good/bad pair on the same image with Mercury os_log (bt3 logs it): reboot until the
  wallpaper shows, then diff.
- **Wallpaper good/bad pair on one kernel** (bt3 log): first boot no wallpaper; owner then restarted iOS from the UI
  (userspace reboot at line 137867, same kernel) -> **wallpaper present**. Both had the SpringBoard/backboardd Metal
  restart and the same start order. Mercury os_log diff (`build/merc-diff.txt`): only the bad one logged
  `[S:N] Error received: Connection invalidated` / "client process either cancelled the connection or exited" and
  `submit backed off (job slots held by other clients)`; VMPROT refusals for Mercury occur in good and bad boots alike
  (not the cause). No discriminator found yet. A userspace restart is a working way to get the wallpaper back.
- Owner: "fix the wallpaper so it always loads". In the bad bt3 boot, PosterBoard (pid 250, alive afterwards) cancelled its
  connection to its MercuryPoster instance 298 at 10:10:39; SpringBoard's lock/home poster scenes are created the same
  way in good and bad boots; Metal client slots identical (backboardd 0, Mercury 1). Leading guess (unproven): a
  first-frame/startup timing race (cold boot, GPU busy) leaves the poster without content and it is never redrawn;
  widgets (also out-of-process content) blank the same way.
- **xnu 2137** (`ea3f81d`): USB command `a71:kill:NAME` (SIGKILL to processes whose p_comm is NAME; launchd relaunches).
  Kernel CI `46049039273` (2136 + 2137; 2136-only run 46047765766 cancelled). Plan: on a boot without wallpaper, kill
  MercuryPosterExt, then PosterBoard, then WidgetRenderer_Default one at a time with USB shots in between, to find the
  restart that brings it back; then make that automatic (kernel or launchd job), and keep looking for the root cause.
- Owner: "Clear" icon style shows empty glass tiles (USB shot `build/shot-icons.png`, wallpaper present after the userspace
  reboot; both widgets still blank white). Only backboardd and MercuryPosterExtension opened the GPU in this boot; the
  kernel allows extra Metal clients only for AegirPoster/MercuryPosterExtension/PosterBoard (3 slots of 256 MiB at
  0x80000000; 0xb0000000.. is the framebuffer present-copy range) and refused others silently. SpringBoard logs
  "native A618 backend unavailable". Guess: Clear-icon generation and widget rendering need a Metal device they are
  denied. **xnu 2138** (`88c677f`): logs refused clients, `sweetmtlextra=NAME,...` adds names, `sweetm2window=128`
  allows 6 slots of 128 MiB. Kernel CI `46049510634` = 2136+2137+2138 (2137-only run cancelled).
- Next boot plan: new kernel, bt, `sweetm2window=128`, read the refused-client lines, then add the icon/widget
  renderers with sweetmtlextra; use `a71:kill:` for the wallpaper experiment; check bluetoothd no longer aborts.

## 2026-11-27 night — kernels 2136-2140, GPU refusals, wallpaper kill test

- Kernel CI `46049510634` (2136+2137+2138) success, artifact `15225031517`, kernel `3caee045...` (SHA256SUMS ok) in
  `research/ci-46049510634/`. Boot `build/a71-ios26-2138-all.img` (`012e660a...`): Wi-Fi back on (bt images had dropped
  `--wifi` for boot-line room: owner noticed no Wi-Fi), bt, usb-shot, `sweetm2window=128`, no payload/dtlog. Log
  `logs/usb-ios26-2138-all.txt`.
- **2138 refusal log:** `SpringBoard`, `WidgetRenderer_Default`, `chronod`, `iconservicesagent` were refused a Metal
  device. Matches the broken parts (Clear icons, widgets). Next: `sweetmtlextra=SpringBoard,WidgetRenderer_Default,
  chronod,iconservicesagent` with 6 slots of 128 MiB.
- **2136 works** (QCA vendor events dropped) but bluetoothd still aborts (9x SIGABRT, 5x reason 1201 before the
  controller is up); its os_log is needed (no room on the boot line).
- **a71:kill (2137) works.** No wallpaper on this boot. `a71:kill:MercuryPosterExt` killed 2 instances; afterwards the
  home screen shows a flat light-blue backdrop (shots `build/kill1-mercury.png`, `kill2-mercury-later.png`) instead of
  black, not the real poster. `a71:kill:PosterBoard` (pid 256): PosterBoard is launched on demand and did not come
  back by itself; backdrop unchanged (`kill3-posterboard.png`).
- Boot-line limit: 607 bytes is our shim payload format (`cmdline[608]`), not XNU (12377 arm64 boot_args has 1024).
  **xnu 2140** (`1810e64`): PE_init_platform appends ADT `/chosen sweet-boot-args` to the kernel's own boot_args copy
  right after SecureDTInit; the packer moves the tail of a too-long line there (up to 1023 bytes total). Kernel CI
  `46052288068` (2136-2140). 2139 run `46050814319` (2136-2139) also in progress.
- Kernel CI `46050814319` (2136-2139) success, kernel `a1d93e18...` in `research/ci-46050814319/`. Boot
  `build/a71-ios26-2139-all.img` (`0f7b0f5a...`, same args as 2138-all) flashed VERIFY OK, booted (log
  `logs/usb-ios26-2139-all.txt`, 6 slots of 128 MiB). To test: long press on the lock-screen wallpaper (2139 job slots).
- Render resolution (owner asked): the native-width option is the iPhone 12/13 mini class 1080x2340 @3x (375x812 pt):
  width 1:1 with the panel, ~1.7x today's pixels (1242x2688 would be 2.25x). Needs canvas + display-scale in mkadt and a
  MobileGestalt package (userdata write: owner OK). Planned after the current round. Not started.
- Kernel CI `46052288068` (2136-2140) success, kernel `f8109d72...` in `research/ci-46052288068/`. **2140 works**: packer
  split 590 bytes (shim) + 182 bytes (ADT `sweet-boot-args`), all extra args seen by the kernel.
- `build/a71-ios26-2140-all.img` (`c929fba2...`, sweetmtlextra=SpringBoard,WidgetRenderer_Default,chronod,iconservicesagent):
  **boot loop** (owner: does not boot). SpringBoard got a Metal slot and aborted 6x: `_MTLReportFailure` <- MPSCore <-
  MPSImage <- SiriUICore (Siri blur/sphere setup at SpringBoard start). Our device reports only family Apple1
  (`supportsFamily 1002..1010 -> NO`), MPS validation fails and aborts. Without a device Siri skips this path.
  Sent to TWRP with a71:recovery during the loop, flashed `build/a71-ios26-2140-nosb.img` (`475ab0ad...`: same minus
  SpringBoard in sweetmtlextra, dtlog bluetoothd,MobileSafari,MessagesBlastDoorService,SpringBoard): boots, SpringBoard
  refused (as before), no SpringBoard crash. HFS scan before boot: 2 bad records, 9 overlaps (truncate bug again).
- SpringBoard with Metal needs MPS to accept our device (feature profile / supportsFamily) or SiriUICore not to use MPS.

## 2026-11-28 — Bluetooth HCI trace, desktop freeze and buffer textures

- `logs/usb-ios26-2140-all.txt` contains multiple boots, including boot `nosb` starting around line 33072.
  Line 97540 confirms the `bcm_vsc.c:1021` assertion during LE scan setup after the 2136 event filter has already
  dropped Qualcomm events. The preceding compatibility replies include `0xfce2`, `0xfe37`, `0xfe29` and `0xfe3b`.
  Their proximity does not identify the failing reply. Some later aborts instead cite `bcm_vsc.c:196`.
- Packed `build/a71-ios26-2140-bttrace.img`, 22,700,032 bytes, SHA-256
  `39380972e3a4be5a224f52b828db54fc97c451a05259a0da010a4a8a21cb8c5e`, from the existing successful
  CI `46052288068` kernel. Wi-Fi and USB on, SpringBoard excluded from the extra Metal clients, payload application
  off for this diagnostic boot. ADT tail includes `sweetbtlog=2000`; userspace logging filters on `bluetoothd`.
- USB recovery command stopped the console at root unmount; the owner put the phone in TWRP with the keys.
  Confirmed `a71`, flashed only `boot`, `VERIFY OK` with the image hash above. Boot log starts around line 356763
  of `logs/usb-ios26-2140-all.txt`. WCN3988 returned Unknown HCI Command to `0xfe3b`; the compat layer sent
  16 return bytes (370089, 377646) and `bluetoothd` aborted immediately afterward (370095, 377648).
  The first crash stack resolves to the `0xfe3b` callback checked through its OCF 0x23b registration. On success it
  reads a 212-byte record. Fix `c313fdf` (2141) returns 212 zero bytes for this command only. Patch applies after
  2136 on LF donor source. Kernel CI `46056279731` dispatched, hardware verification pending.
- Owner reported no wallpaper and a desktop freeze on 2140-bttrace. The screenshot `build/shot-2140-bttrace.png`
  shows a black home background and yellow icons. Mercury starts and allocates surfaces. The freeze marker is
  the volume-up press at line 469877. USB and the HID event path stayed responsive; the panel swap count was
  952 at uptime 162–192 s. `a71:kill:backboardd` at 480401 restarted it and SpringBoard, and the count resumed at
  1149 by 202 s. This recovers the display pipeline. The blocking thread is still unknown.
- `a71:kill:MercuryPosterExt` at 482063 killed one process, which relaunched at 482072. The next screenshot
  (`build/shot-2140-mercury-restart.png`, line 482220) still shows a black background, white widget placeholders
  and yellow icons. Poster trace image staged offline as `build/a71-ios26-2140-postertrace.img`
  (`b88ccca6d879fcddd1b8211a78e7a050fe9d9857725bab81db86ad48d8e6cd4e`), with SpringBoard, PosterBoard and
  Mercury os_log enabled and iconservicesagent excluded from the extra Metal clients. Not flashed.
- Offline HFS catalog scan of the reference root found executable `.appex` payloads under `/Applications` for
  Batteries, Maps, Calendar and Photos, plus separate placeholder directories for Maps, Calendar and Photos.
  This verifies reference-image contents only. Added a read-only `--query-widgets` mode to the existing
  LaunchServices helper in `e1a8c88`, to compare LS and ExtensionFoundation for the affected IDs on-device.
- `bbed06b` implements linear 2D Metal textures backed by an MTLBuffer. The view imports the existing
  freedreno BO, retains the Metal buffer, reports the buffer offset and pitch, and checks shape and bounds.
  Both patch sets apply locally. Native Metal CI `46056755710` dispatched, hardware verification pending.
- Prepared `build/a71-ios26-2140-mps1.img`
  (`404d14942aebb65eba59d293920e5d7150bc44e9bd240a56164a1a104df27c79`) for an isolated SpringBoard GPU
  test with `metal_profile=1` (Apple2). Flashed VERIFY OK. SpringBoard `supportsFamily 1002 -> YES`, then
  Siri's MPS pipeline `D8F18H` failed on a pointer store and SpringBoard aborted. Rolled back via
  `build/a71-ios26-2140-ui-sample.img` (`645ae19b...`, VERIFY OK), which traced posters and sampled UI stacks.
- On the sampler boot, owner marked a repeat desktop freeze at log line 666204. Samples 23–24 show SpringBoard
  main waiting synchronously in MobileBluetooth `BTLocalDeviceGetPairedDevices`, and a backboardd worker waiting
  for MobileBluetooth `_attachSession`. Swaps held at 931 until the USB backboardd restart, then resumed at 1092.
  Repeated Mercury `nextDrawable` failures on 128 MiB accompanied IOSurface import refusals.
- Widget helper CI `46056921118` passed, artifact `15226678624` downloaded. Read-only TWRP check found the actual
  Calendars plist and Maps, Batteries and Photos widget binaries on the installed root. Query helper awaits live
  execution. PosterBoard's WidgetKit provider reports only 3 extensions in the sampler boot.
- Kernel 2141 CI `46056279731` passed, artifact `15228085422`, kernel SHA256 `d1e9306c...`. HCI on-device
  accepted the 212-byte reply and reached LE Scanning. Another assertion at bcm_vsc.c:196 follows `0xfdf0/0x11`.
  Parser needs 151 bytes with preserved first byte. Patch `7377a19` (2142), CI `46058995730` dispatched.
- Metal CI `46056755710` failed on Objective-C declaration order. `f91458c` corrected it, CI `46057250349`
  passed, artifact `15226774833` verified against all six manifest hashes and installed. RenderBox now reaches
  the buffer-texture implementation and logs unsupported format 90, RGB10A2Unorm. Follow-up `3e612db` adds
  the exact Mesa mapping and MPS AIR support for single-store pointer cells passed to read-only helpers.
  `D8F18H` built and translated to NIR in the host VM with function constants set to zero and one.
  Metal CI `46058857783` dispatched. SpringBoard remains on the non-GPU path while awaiting hardware test.
- Native-width test `build/a71-ios26-2141-nativewidth.img`, SHA256 `c1ab9a6e...`, used a 1080x2340 @3x ADT,
  default 256 MiB extra windows, buffer-texture Metal and an updated canvas plist. Boot and raw package hashes
  verified (`71295131...`, 12/12 applied); the first boot rendered 828x1792 into a 1080x2340 destination.
  Owner confirmed wallpaper visible on this boot. The subsequent 828x1792 boot (`4a401ae5...`, rollback plist
  3/3) rendered 1080x2340 into an 828x1792 destination, confirmed by owner photo and log line 964375.
  The packaged canvas preference takes effect one boot late. Original preference and six old Metal files
  saved read-only in `backup/2141-before-native-width`, full rollback package `09c015e0...`.

## 2026-11-28 — repository inspection

- Local HEAD `34096cb` matches the local `origin/codex/a71-settings` tracking ref.
- GitHub Actions confirmed success for kernel 2142 (`46058995730`, `7377a19`)
  and native Metal (`46058857783`, `3e612db`). Device results for these exact
  artifacts were not verified during the inspection.
- Existing local changes include TODO, workflow notes and both buffer-texture
  patches. The phone was not queried or modified during this inspection.

## 2026-11-28 midday — 3x scale fixed, icons and wallpaper back

- Owner: small UI, black wallpaper, no icons on `build/a71-ios26-2141-nativewidth-3x-icons.img` (boot readback
  `044fe76c...`). Every native-width boot ran FrontBoard mode `540x1170@2x`, though all native-width ADTs carry
  `/chosen display-scale=3`. Cause: the protected (root 0644) MobileGestalt cache keeps main-screen-scale 2.0 in
  CacheData slot 458 (byte 3664, float32, right after main-screen-pitch 458); MG never recomputes it.
- A CacheExtra `main-screen-scale` key (real 3.0) does NOT work: SpringBoard got `infxinf@0x` and crash-looped.
  Rolled back via TWRP. `tools/a71-mg-native-scale.py` patches the CacheData slot instead (checks both neighbours).
  Package `build/2141-mg-scale3.payload` (`8f9d2db3...`, 7/7) gave mode `360x780@3x`. Rollback to the scale-2
  cache (`research/mg/2141-3x/MG-phone.plist`): `build/2141-mg-scale3-rollback.payload` (`592f942c...`).
- With GPU, iconservicesagent fails: IconRendering `[[stitchable]]` functions (`clampToEdges`,
  `simplifiedShapeAwareGradientMask`, IconRendering.framework/default.metallib, function stitching) are not
  supported; RGBA16F buffer textures are refused when the pitch is not a multiple of 128 (WIP alignment patches,
  still uncommitted and not CI built); `-16 Resource busy` submits. Its blank 3x icons were then cached.
- Boot `build/a71-ios26-2141-3x-cpuicons.img` (`a7605c15...`, kernel 2141 CI 46056279731, same args minus
  `sweetmtlextra`, so iconservicesagent is refused Metal) flashed VERIFY OK. Icon store moved aside with
  `build/2141-iconcache-reset.payload` (mv `.../systemgroup.com.apple.lsd.iconscache/Library/Caches/com.apple.IconsCache`
  -> `com.apple.IconsCache.bad-3x-gpu`, 1/1). iconservicesagent re-rendered 71 store entries on CPU within a few
  minutes. Screenshot `build/shot-2141-iconreset2.png`; owner confirms icons and wallpaper at 3x. Calendar and
  Clock live icons look glassy/empty; widgets still white placeholders.
- `SweetNativeLibrary` got `newFunctionWithDescriptor:completionHandler:` (IconRendering calls it). Not CI built.
- Phone now: boot `a7605c15...`, MG scale-3 cache, fresh icon store. Log `logs/usb-ios26-2141-3x.txt`.

## 2026-11-28 afternoon — 1125x2436 canvas, plane pitch, GPU icons

- Owner: at 360x780 pt the dock sits too low and lock-screen buttons are too big (no real iPhone has 360x780;
  the iPhone 12 mini is 375x812 @3x rendered 1125x2436 and scaled to 1080x2340). Owner rule: no temporary
  workarounds (no CPU fallback for iconservicesagent); fix the real path even if icons are missing meanwhile.
- Packer `--native-width 1125x2436` + `tools/a71-canvas-prefs.py` (MG MainScreenCanvasSizes, managed
  IOMobileGraphicsFamily canvas). `build/a71-ios26-2141-1125.img` (`fc2976f0...`) + `build/2141-canvas1125.payload`
  (`39beb2e0...`, 10/10): second boot ran `375x812@3x`, swaps 1125x2436, but the screen stayed black.
  Cause: backboardd/Mercury '&BGA' surfaces have IOSurfaceBytesPerRow 4544 but plane 0 rows of 4608;
  SweetNativeMetal refuses `planar IOSurface textures are not implemented (1 planes)` on every frame. At 1080
  both are 4352. Fix: xnu 2143 `2143-a71-surface-single-plane-pitch.patch` (one plane covering the surface ->
  surface pitch = plane pitch). Kernel CI `46121204155` (cfb8862). Rolled back meanwhile with
  `build/2141-canvas1080-rollback.payload` (`38697d9c...`) + `a7605c15...` boot.
- Metal CI `46119511064` (1bca70a, freedreno linear pitch alignment = cpp*gmem_align_w, min 64) installed
  (`build/2141-metal-align-gpuicons.payload`, `675a306d...`; rollback to `46058857783`:
  `build/2141-metal-46058857783-rollback.payload`, `d64af2a7...`). With GPU iconservicesagent all buffer
  texture refusals are gone. Icons still blank: every icon effect needs IconRendering's [[stitchable]]
  `clampToEdges` (default.metallib, air.stitching_info) and RenderBox links it into its uber fragment through a
  visible function table (renderbox metallib has air.visible_function_table / get_function_pointer); our AIR
  lowering returns zero for any call through a function pointer. Also `-16 Resource busy` submits.
- 1297455: visible library functions are handed out as MTLFunctionTypeVisible (was "function absent").
  Metal CI `46121272766`. Next: see on hardware which API RenderBox uses next (stitched library / linked
  functions / visible function table) and implement function-pointer calls by inlining the linked visible
  functions behind a switch on the table handle.
- Wallpaper: boots with the wallpaper show Mercury `Captured levelset` snapshots; boots without did not (yet).
  Not resolved.

## 2026-11-28 ~13:00 — 2144: 1125x2436 works, PC key/swipe, GPU icon pipelines reach the linked body

- Owner rule (memory): no temporary workarounds; keep the target config (GPU iconservicesagent) and fix root causes.
- CI pitfall: the iOS 26 Metal job (`native-metal.yml` build-ios26) compiles the DONOR's frontend/backend
  (`SweetNativeLibrary.inc`, `sweet_native_ext.c/h` from DC28088 4ff9b8e), NOT `userspace/native-metal/frontend|backend`.
  Every change must go into a patch applied in that job. Commit 1297455 (visible type) and the
  completionHandler edit in our copies never reached a build. First VFT build `46122578874` failed on that.
- Kernel 2144 (CI `46121727953`, includes 2143): `a71:key:N[:MS]` (0 power, 1 vol+, 2 vol-, 3 home),
  `a71:tap:X,Y`, `a71:swipe:X1,Y1,X2,Y2[,MS]` in panel pixels via `logs/usb-command.txt`. Verified on the phone:
  log `SWEET USB: host key 0 for 100 ms`, `host swipe 540,2350 -> 540,1200`; swipe up unlocks.
- 2143 verified: with `--native-width 1125x2436` + `build/2141-canvas1125.payload`-style prefs the second boot
  runs `375x812@3x` and draws (no black screen). Dock higher, widgets smaller, layout like iPhone X/12 mini.
- Auto-Lock Never: `tools/a71-autolock.py` (maxInactivity 2147483647 in UserConfigurationProfiles
  UserSettings + EffectiveUserSettings; originals in research/autolock, was 60 s). Installed in
  `build/2144-all.payload` (`24a7da03...`, 25/25 with Metal 46122908404, canvas 1125, icon cache reset).
  Effect on screen timeout not yet confirmed by the owner.
- `ios26-visible-function-tables.patch` (Metal CI `46122908404`, then `46123704488` at 6fa1219):
  pipelines link `fragmentLinkedFunctions` (handles 1..n), function handles, MTLVisibleFunctionTable as a
  buffer of 8-byte handles, `get_function_pointer` loads the handle, calls through a pointer switch over the
  linked functions translated from their own modules (air_call_indirect), and
  `NAME.MTL_VISIBLE_FN_REF` declarations resolve to the linked function. On the phone RenderBox links one
  function per custom_effect pipeline: `clampToEdges_v1` (262x), `simplifiedShapeAwareGradientMask_v1` (97),
  `glow_v1` (13). With 6fa1219 the MTL_VISIBLE_FN_REF refusals are gone; the next refusal is inside the
  linked body: `intrinsic: argument 1 is not a sampler` (the linked module's constexpr `__air_sampler_state`
  is not bound when its function is translated into the caller). Also 3x `loop-carried pointer phi` and
  `Could not make MTLTextureView` (follows the refused pipelines). Icons are still grey plates.
- GPU memory: at 1125x2436 with GPU icons backboardd hit `would not allocate 1126x2436 RGBA16F / 1132x2444
  BGRA8`; owned BO pool 384/384 MiB with 207 fallbacks. `--arg sweetbopool=768` (boot
  `build/a71-ios26-2144-1125-pool768.img`, `220c4804...`): `owned BO pool reserved 768 of 768 MiB in 12 blocks`,
  zero allocation refusals in that boot.
- Wallpaper: still black on the lock and home screen at 1125 (lock-screen clock renders). Not resolved.
- `a71:recovery` twice rebooted into iOS instead of TWRP (lines 1253966, 2165625); a second send worked.
- Phone now: boot `220c4804...` (2144, 1125x2436, GPU iconservicesagent, pool 768), Metal 46123704488,
  icon store reset (`.old-ref1`). Log `logs/usb-ios26-2141-3x.txt` from line 2291698.
- Sampler fix written, NOT built or tested: `ios26-visible-function-tables.patch` now plans each linked
  module's own globals (`c->linked_plans`, plan_globals for the linked module) so its `__air_sampler_state`
  becomes a shader sampler resource (fixes `argument 1 is not a sampler` in clampToEdges_v1 & co.).
  Working tree: `build/vft-tree` (base = buffer-texture-base + buffer-textures patch; regenerate the patch with
  `git diff HEAD` there, keep each file's EOL). Next: compile-check in the VM, Metal CI (`ios26=true`),
  install, reset the icon store, check icons. Then the 3x `loop-carried pointer phi` refusal, then wallpaper.

## 2026-11-28 — linked samplers validated offline

- Remote `codex/a71-settings` confirmed at `fbb1045`. Dispatched iOS 26 Metal run `46124841253` at that SHA.
- QEMU host `air2nir` is up to date; its `air_to_nir.c` SHA-256 matches `build/vft-tree`. RenderBox
  `custom_effect_fragment` translated to NIR with each of `clampToEdges_v1`,
  `simplifiedShapeAwareGradientMask_v1`, and `glow_v1` linked separately, with function constants all zero
  and all one. That test does not exercise actual GPU execution or the phone's specialization values.
- Owner approved installing the Metal package and moving the icon cache aside. Verified all six files
  from previous Metal CI `46123704488` and staged `build/2144-metal-sampler-rollback.payload`, SHA-256
  `b2bc6c00b20c510e72d8c3826be8f81b5876847c5af49574456a82690f525bb6`. The existing 2144 boot with the
  768 MiB pool already has `sweetpayload=1`. Awaiting the new artifact before device testing.

- CI `46124841253` succeeded. Downloaded artifact `15254929500` and matched all six manifest hashes.
  TWRP readback confirmed existing `boot` SHA-256 `220c48047ca058c11240bec2c983cf040e9b9f1a090dea15eff6e5ea5fd2656c`.
  Wrote `build/2144-metal-linked-samplers.payload`, readback SHA-256
  `f7435aa393aedcc660e8301f113bb807fc2c49e23f47d7dc1bf6af610fed9485`. Package applied 10/10 at
  USB log line 2458410, including the cache move to `.before-ci46124841253`. Boot partition was not rewritten.
- New boot shows 1125x2436 frames, no `argument 1 is not a sampler` in the observed log, and repeated
  `loop-carried pointer phi starts unbound and is advanced into a buffer` refusals. The USB desktop shot
  `build/shot-2144-linked-desktop.png` shows wallpaper and most GPU icons. Widgets and several icons are
  still blank. The same boot also logs `Runtime corruption detected on iOSRoot`; filesystem repair was not run.
- USB power key wakes the device and the subsequent swipe unlocked it. SpringBoard reports
  `autoLockTimeoutDuration = 2147483647` (Never) and disabled its idle timer during the home transition.
  Before unlocking, the lock screen still used a separate 6-second timer on this boot. After over 60 seconds
  without input, USB shot `build/shot-2144-linked-idle.png` (log line 2597198) still showed the home screen.

## 2026-11-28 — RenderBox gradient-loop fix

- Reproduced the device's `pointer phi` refusal offline in RenderBox `primitive_gradient_fragment`,
  `accumulator_gradient_fragment` and `mask_gradient_fragment`. The loop in `sample_stops_binary`
  selects between two values derived from the same unbound optional buffer. Both leaves are `AIR_PTR_NONE`,
  but the back edge is tagged `AIR_VAL_PTR_SELECT` and the old check rejected that tag outright.
- `e40ad6f` recursively validates the leaves and still rejects any bound leaf on an unbound phi.
  QEMU rebuild succeeded. Full RenderBox reports for zero and one function constants differ from baseline
  only on the three gradient shaders, which all now translate. iOS 26 Metal CI `46125926895` dispatched.
- Owner approved subsequent test Metal packages and moving aside the icon cache. Staged verified rollback
  to CI `46124841253` as `build/2144-metal-gradient-rollback.payload`, SHA-256
  `2dad3705881b12bffbadb5baefcf139a6948fe380f255fc91a4a6da302da52df`.
- Read-only TWRP scan before the new package: 273,523 records, 3 bad records and 26 overlaps in the last
  checkpoint (`logs/hfs-before-gradient-46125926895.txt`). The listed overlaps include older saved icon
  caches, but no active `.IconsCache` files or `SweetMetal2.bundle` files. No repair was performed.
- CI `46125926895` succeeded, artifact `15255837093` matched all six file hashes. TWRP readback verified
  `build/2144-metal-gradient.payload` SHA-256 `926c8f4f906137141156efae1e788b1a33dfbf1fde1ac664b09bbb9730135268`.
  Installed 10/10 on 2144, with the old cache moved to `.before-ci-46125926895`. USB log from byte
  `196419911` shows 123 icon store entries so far, zero phi and sampler refusals, 209 `Could not make MTLTextureView`
  messages and four missing fragment errors at the first count. The home shot `build/shot-2144-gradient.png`
  still shows several missing glyphs. The single-argument Metal texture-view selector was a stub that always
  returned `nil`; the next patch routes it through the existing full-range view implementation.
- Later screenshot `build/shot-2144-gradient-later.png` shows Calendar, Wallet and Settings painted after the
  cache filled, with Reminders, News and Health still blank. Confirmed offline that the exact IconRendering
  error comes after `newTextureViewWithPixelFormat:` returns nil on a texture it created over an `MTLBuffer`.
  Extended the whole-texture change to re-import the original BO at its original offset and row pitch for
  compatible RGBA8/BGRA8 linear-sRGB pairs, retaining the parent. Other pairs still report their formats.
- Superseded selector-only CI `46126563188` with `46126804872` at `cafdbd0` and requested cancellation
  of the old run. Verified rollback to the installed gradient build in `build/2144-metal-whole-view-rollback.payload`,
  SHA-256 `9d7c9614a1a33f0dfd5bfa43aa5ab3bc2fb3f79374eb2ad3b9b8768a0ff37ef2`.
- IconRendering's format table showed the mask pair is R8Unorm (10) to A8Unorm (1), added in `a67d65a`.
  Final CI `46126978723` succeeded and superseded `46126804872`. The owner also approved installing the
  read-only WidgetKit query job and its separate executable. Helper SHA-256 matches CI `46056921118`.
- Repacked the verified 2144 image with the same kernel, canvas, GPU clients and firmware, changing only
  `sweetdtlog` to SpringBoard, chronod, WidgetRenderer, WidgetRenderer_Default, pkd, lsd and iconservicesagent.
  Flash readback matched `8fa9e3bd6f493b16af6f2c47dcafa25872185552a27d9613a785fb85cb983e7b`.
  Saved original merged launchd plist and verified rollback payload
  `4647cb59c4d51131b8dcb5afd9e1cf8736dd1a13056c78f1e8c8405b66c96c6c`.
  Combined Metal + widget query package `build/2144-metal-alpha-widget.payload` read back as
  `6d7c0e5787bdc7a5a73686078615c641c694cd449062963c99d6dd2af3198e0f`; recovery reboot requested.

## 2026-11-28 — remaining icon rendering and widget identity failures

- Metal CI `46126978723` artifact `15256058205` applied 16/16. Trace confirms 10→1 texture views at
  120×120 and 192×192; no `Could not make MTLTextureView`, sampler or gradient-phi errors through 123
  icon records. `build/shot-2144-alpha.png` still shows blank glyphs. RenderBox also refuses some pipelines
  with no fragment function. Added depth/stencil rasterization with no color writes in `d214f5d`, CI
  `46127954211`. C syntax and type checks passed offline. Native Linux x86 object compilation stops at
  the donor's ARM64-only TLS inline assembly. An earlier dispatch without `ios26=true` (`46127745918`)
  was canceled because it selected the iOS 16 job.
- `chronod` rejected Weather, News, Maps and Calendar with `Unknown extension process`. SpringBoard's
  local widget provider reports 0 widget extensions. ChronoKit's lookup calls
  `LSApplicationExtensionRecord initWithBundleIdentifier:requireValid:error:`. `0125732` queries that exact
  selector in both modes; CI `46127562615` artifact `15256003736` passed and verified. Diagnostic package
  `509f333acab8253a9c0d822b1c861bbb1c3b8e51484cdbc5694fec696dc14d29` applied 6/6 with `RunAtLoad` and the
  timed retry. Requested another normal reboot because PID 1 was already running before the plist write.
- Display log confirms `hw=0`. The donor's CPU path uses nearest-neighbor for the 1125×2436 canvas on
  the 1080×2400 panel, which explains uneven thin edges; USB captures sample only 180×400 as well.
- Owner reported missing wallpaper; `build/shot-2144-current.png` confirms a black home background after
  the diagnostic reboot and some blank icons. Mercury processes start and allocate surfaces. Added Mercury
  os_log to the next diagnostic boot, verified flash SHA-256
  `f1f1aa7d5382b3e84e683030c0acee5733f31c9282df30514c681fa4b11d88b9`.
- TWRP confirmed the merged launchd plist and query executable were installed, but no query execution was
  observed with the merged entry. Prepared a standalone job plist and a disk log in addition to the merged
  entry. Read-only extent comparisons matched all nine checked files against the reference root, including
  Reminders/News/Health `Assets.car` and Weather/News widget Info.plists and executables.
- Standalone widget-query job package verified in TWRP (`99e81a83976ee4ad42b3b23b41e5408a17925e91fe29d6737e2ab057de286edd`).
  Requested normal reboot. No new USB or ADB session appeared after the first reboot attempt, and the owner
  was asked for a physical power-button restart. No application marker has been seen for this package yet.
- Device reconnected; standalone package applied 4/4 at line 3395395. Mercury allocated surfaces and
  produced transport output, but no `Captured levelset` in the observed window. At the following TWRP visit the
  read-only HFS reader hit a catalog-extent overflow. Shared reader initialization now expands catalog extents;
  a local fixture verifies reading a node in the ninth extent, and the reference HFSX still reads.
- Depth/stencil CI `46127954211` succeeded, artifact `15256203028` matched all six hashes. TWRP readback verified
  `build/2144-metal-depth-only.payload` SHA-256 `2ab5decd2fbdbd1d3db08ebae61c18d0f8d3a42a095d8cc5a4d680cb3ff7b9fd`.
  New boot log starts at byte `259300589`; package applied 10/10 and `exec a71-widget-query` appeared at
  line 3510430. The standalone job writes to `/private/var/mobile/Library/Logs/a71-widget-query.log`.

## 2026-12-09 — offline wallpaper and icon triage

- Compared `shot-2144-current.png` (black backdrop) with
  `shot-2144-linked-desktop.png` (wallpaper visible). Reminders, News and
  Health are blank in both, so visible wallpaper does not resolve the icon
  symptom. The two white widget tiles also appear in both.
- `boot-wallok.txt`, `boot-2144.txt` and `boot-2144-ref.txt` all contain
  Mercury `Captured levelset` events. A capture event in a whole log is
  insufficient to prove the home poster was presented at screenshot time.
  Earlier 128 MiB runs showed import/drawable failures. The current report
  still needs a fresh trace tied to the screenshot and active boot.
- Texture-view errors were reproduced and fixed for the observed 10→1
  case, but blank glyphs persisted after that build. Depth-only support was
  built and its package applied as recorded above. No fresh test on the
  current phone, CI run, or device writes in this review. Windows had no A71
  console port.

- After the owner rebooted, Windows enumerated COM7. Captured the black lock
  screen at 19:35:27 and the black home screen at 19:36:04; the latter has
  blank Reminders, News and Health tiles, dark Calendar/Clock and white widgets.
  Mercury logged two levelset captures during the lock-screen sample, so the
  black image can occur even with a levelset capture. Investigate the poster
  scene's layers and compositor handoff. The boot log links
  `clampToEdges_v1` and logs scratch loads, which do not establish a shader
  failure. `chronod` still emits `Unknown extension process` for widgets.
  Captures and USB logs are local and ignored. No build, flash or cache reset.

## 2026-12-09 — RTC validation and current graphics failures

- The fresh boot reports PM6150 RTC 846/848 s, rejected before the configured
  offset is applied. Launchd starts with an epoch timestamp. At uptime 117 s,
  `timed` sets the date to December 9. Patch 2145 checks the calibrated sum,
  rejecting overflow and values below one day. It needs a fresh offset
  measured from TWRP for the current counter. The old boot offset is stale.
- The black wallpaper persists after time synchronizes. SpringBoard logs
  `Poster scene is not ready: no content` for lock and home. Mercury later
  captures layers. Compare rendered surfaces with SpringBoard presentation
  in a matched trace before changing the native Metal backend. No verified
  fix yet for the missing icon glyphs or WidgetKit extension registration.
- Patch 2145 is `fa2fc1a`; A71 XNU 26 CI `48326366155` was in progress
  at handoff. The patch applied cleanly after the existing RTC changes
  in a local copy of SweetBattery.cpp. No image was installed.
- More precise icon evidence: the fresh USB capture at 19:35:12 shows
  FD618 refusing IOSurface 31 for an 87x87 RGBA16F texture, followed by
  `RBDrawable: no surface, dropping frame`. It reports acceptable pitch and
  shape. The surface import path needs investigation; the trace does not
  associate this individual frame with a specific app icon.

- Freedreno's linear import checks texel size times GMEM width alignment
  (minimum 64 bytes on A6xx). The captured 8-byte RGhA surface has a pitch
  of 704 bytes, which fails the 128-byte requirement. Patch 2146 pads
  packed kernel-owned RGhA surfaces before allocation and reports the
  resulting pitch through the existing IOSurface layout. The captured
  87x87 case becomes 768 bytes per row and 81,920 bytes with 16 KiB pages.
  Caller-owned memory and planar surfaces keep their supplied layout.
  Device verification is pending. Mercury's captured 4608-byte pitch is
  already aligned, so this patch does not explain the black poster.
- Patch 2146 is `fbc995f`. Combined kernel CI `48327585450` was running
  at handoff. The normalized patch applies after 2143. No on-device write.
  The newer trace shows SpringBoard completing a home snapshot update
  after logging that atomic swapping is unsupported, so the swap warning
  alone does not establish the cause. Boot time jumped from 113 seconds
  after the epoch when timed synchronized it. The current USB log did not
  capture an AuthKit or Store error domain for the reported sign-in failure.
- Owner reports the UI message `An unknown error occurred`. The captured
  boot only forwards graphics-related userland logs. For the next authorized
  boot test preserve the hardware options and include `Preferences,akd,
  accountsd,amsaccountsd,appstored,storekitd,trustd,mobileactivationd`
  in the packer's comma-separated `--dtlog` process list. Reproduce after
  timed synchronizes. Keep only error domains/codes in the shared handoff.
- Prepared local `build/a71-ios26-2144-account-trace.img` from the verified
  2144 capture image (F1F1AA7D…). SHA-256
  `179064369bda5d595801e2c85841522c20d3dcdc49eb9467d270bb4547eb4e7a`.
  Kept the kernel segments, shim, DTB and hardware boot arguments;
  included App Store in the 96-byte process filter and disabled raw
  payload application for this diagnostic boot. Verified by unpacking.
  The image uses the previous kernel and was not installed.
- Owner authorized installation of the icon patch. USB command entered
  TWRP, where the full 64 MiB boot partition was backed up and matched
  the device SHA-256. The boot image prefix matches the verified 2144
  base. Read both current Mercury ATX snapshots through TWRP without
  mounting userdata. They are identical 16,392-byte files with a zero
  FILL record. The current snapshots already contain black, even though
  the capture completed. Trace Mercury rendering and readback before
  changing the SpringBoard compositor.
- CI `48327585450` passed. Artifact `16299051647` matched its kernel
  SHA-256 and both RTC and pitch patch hashes in the staged series. A71 boot
  readback matched `9c3a6aa00436f1662ddbdcd2a3144567287d066d92f672f6f6507887f6871c5f`.
  RTC populated the calendar before SpringBoard started. At 20:09:36 the
  home capture shows wallpaper, with several blank icons and both white
  widget placeholders. The owner confirmed the wallpaper and bad icons.
  The same trace shows surface 33 imported as RGBA16F 87x87, pitch 768.
- Owner then approved moving the icon cache. TWRP verified a single move to
  `com.apple.IconsCache.before-2146-20261209` (payload SHA-256
  `65ef0c3e6ef1e8f75b15781bb4f611ddbc187d780f373401f397ebf55f0f756e`).
  The same 2146 kernel with mount-time payload enabled matched boot
  readback `96c7140f26b87f01cd892802b4aaefe906963cdce084d63532b1b19bd7f0d238`.
- Cache move applied `1/1 errno=0 sync=0 clear=0`; iOS booted with the RTC
  seeded again. Verified new RGBA16F surface imports after the cache move.
  At 20:13:34 the device was still on the lock screen with a black poster
  despite the test swipe. Wallpaper had visibly worked before the cache
  reboot, so stability across boots remains open. Home icon appearance
  after the move and Apple Account login have not been verified yet.
- Passive home capture at 20:15:37 after the cache move shows Reminders,
  News and Health with their glyphs restored. The two large widget tiles
  are still blank, and wallpaper remains black on the home screen. Owner
  reports intermittent gray squares. The captured frame does not identify
  which smaller squares they mean. No further device writes or UI gestures.

## 2026-12-25 — HFS damage: cause, repair, journal (Claude)

- The phone ran 2146 (`96c7140f...`) with the RTC right. USB log `logs/usb-1225-a.txt`: 349 `SWEET HFSINC` lines,
  one `BlockMarkFreeInternal() trying to free unallocated blocks <5254931, 62>`. Home shot `build/shot-1225-b.png`:
  all icons painted except Calendar, black wallpaper, two white widget tiles ("Waiting...").
- TWRP, read only: header `0x80004000` (inconsistent), `a71-hfs-scan.py` 2 records with size > blocks
  (`tasks.sqlite-wal`, `CloudKitMetadata-wal`) and 9 cross-linked ranges, all under `/private/var` (WALs, tracev3).
- `sweet_hfs` is Apple's hfs-715.120.4 with only 5 small port diffs (checked against the public tag), so this is not a porting bug.
- How the damage spreads (read in the code, fits every bad file seen): `TruncateFileC` lowers `ff_blocks` first, then
  stops at the first `BlockDeallocate` error. Blocks freed so far stay named by the extent records and are given to
  the next file; `ff_size` is not lowered, so the record later fails with EINVAL (`hfs_cnode.c:946`).
  Patch 2147 (`694cbc0`) drops the reference even when freeing fails. Kernel CI `51797100667`.
- Where the first damage comes from (guess): the root has no journal, so a reset during a sync leaves the bitmap and
  the catalog out of step. The Redmi donor's root is journaled. Also seen: `unmount(0) /` often has no completion
  line before the reset; not explained.
- Metadata backup before the repair: `build/hfs-meta-1225/` (375 MB, 14 extents, hashes match the phone).
- Owner approved the repair and the journal. `fsck.hfsplus -f -y` on the size-limited loop: repaired, exit 0; a
  second `-n` is clean (`build/fsck-y-1225.txt`). Rescan: 0 bad, 0 overlapping; header `0x80000100`.
- **That `fsck -y` damaged system files (measured; repaired, see below).** `a71-hfs-diffmap.py` +
  `a71-hfs-filecmp.py` after it: 206 of 211 candidate system files match, dyld cache subfiles `.21 .29 .31
  .35.dyldlinkedit .64` differ (reference image checked against the IPSW copy). Cause: fsck moved 17 runs (1368 blocks)
  of the overlapping files, and each copy went from `old mod 2^20` to `new mod 2^20` blocks (byte offsets cut to
  32 bits), e.g. 4923801 -> 4642257 +24 was done as 729497 -> 447953 +24. The 17 runs explain every wrong page.
  The moved `/private/var` files (WALs, tracev3) hold stale blocks; their data is still at the old blocks.
- So the 7 dyld cache subfiles "damaged" on 2026-11-27 were very likely the same bug after that day's `-y` (5 of the 7
  are the same files), and the 68 files moved then probably never got their data back (guess, not checkable now).
- Owner approved; `tools/a71-hfs-redo-fsck-copies.py --write` before iOS mounted the volume: 30 ranges, VERIFY OK.
  Recheck: 211/211 system files SAME, 0 overlaps, `fsck -n` clean. Next iOS boot: **0 HFSINC** (349 before), Calendar
  and Clock icons painted.
- **Why the damage comes back (found):** the extents overflow B-tree keeps records past the end of three WAL files
  (`tasks.sqlite-wal`, `knowledgeC.db-wal`, `CloudKitMetadata-wal`), left by failed truncations; the reference image
  has none. fsck and the old scan ignore them. When the file grows past such a record, the record's blocks count as
  the file's again although they have other owners. Seen live: after that clean boot `tasks.sqlite-wal` had grown
  175 -> 774 blocks and claimed `5254931+62` again. `tools/a71-hfs-stale-extents.py` lists them (3 live, 35 of deleted
  files). Ruled out: the HFSX signature (kept as `H+` in memory, so 8 extents per record are used).
- `tools/a71-hfs-purge-extents.py` removes them and empties the cross-linked WAL. Tested in the VM on a volume
  built from the phone's metadata (`build/hfs-meta-1225b`): 11 blocks, then 0 bad, 0 overlaps, 0 stale; `fsck -y` then
  only fixes the bitmap (nothing to move), second `-n` clean. **On the phone it needs the owner's OK (not done).**
  Do not boot iOS before it: each boot can spread the damage.
- Journal: the package put `/.journal` in 2 extents, the kernel needs 1. Not enabled. Next: package
  `build/journal8-files.payload` (removes it, 8 MiB instead of 16).
- **Remote access over Wi-Fi works:** dropbear (root, key login only) starts at boot. `tools/a71-ssh.py run|shot|swipe|host`.
  `shot` gives 540x1200 in about 1 s (USB `a71:shot` gives 180x400); use it for all screenshots. The USB port dropped
  during this boot (Windows: descriptor request failed) while iOS kept running; `a71-ssh.py run
  '/usr/local/bin/sweetreboot recovery'` got it to TWRP with a clean unmount.
- New shot shows translucent grey squares inside several icons (Games, App Store, Maps, Health).
- `tools/a71-hfs-enable-journal.py` (new) tested in the VM on a volume from `mkfs.hfsplus -J`: journal bits removed,
  then enabled by the tool; info block and header fields equal the original, fsck clean.
- Owner approved the purge. On the phone: 11 blocks VERIFY OK (originals `build/hfs-purge-1225/`), `fsck -y` fixed only the
  bitmap, second `-n` clean; 0 bad, 0 overlaps, 0 stale records, 211/211 system files SAME.
- **Journal enabled** (`/.journal` 8 MiB in one extent, originals `build/hfs-journal-20261225-194525/`). Next boot, kernel
  2146: `hfs: Initializing the journal`, `/dev/ufsroot0 on / (hfs, local, journaled, noatime)`, 0 HFSINC, 0 UFS errors.
- In that same boot the USB port died again (log ends at line 314747, right after wland's `rmtfs: read modemst1.img`),
  replugging did not help, and Wi-Fi did not come up. iOS itself still runs (owner). Cause unknown; the boot before
  (no journal) also lost USB but had Wi-Fi. Next: TWRP by keys, read the persistent log ring before booting iOS again.
- Kernel CI `51797100667` hung in the tool install step and was cancelled; rerun `51801050795` (`57f2cec`, 2147).
- **Journal proven by a hard reset:** owner restarted the phone by keys; next boot `jnl: replay_journal ... journal replay
  done`, 14 orphaned files removed, mounted journaled, 0 HFSINC. USB and Wi-Fi both came back, so the journal does not
  break Wi-Fi as such; the loss in the previous boot stays unexplained (its log ring was overwritten by this boot).
- Research agent (2026-12-25), ideas to test, none tried here yet; its commit links are listed for checking:
  1. `/var/local/sweet-native-env` has `FD_MESA_DEBUG=sysmem` (confirmed over SSH). The Mi 9T port (same SM7150 + A618,
     `Pistachio-Project/hakios-xnu-kernel-davinci`) renders in GMEM. A/B test without it; artifacts possible.
  2. Metal specialization cache (their `d0981b36`, `e87468d0`); zero-copy scanout only after checking MDP/SMMU.
  3. Wallpaper: K90 port found ATX snapshots rejected by backboardd, used PNG. Add backboardd to `sweetdtlog` first.
  4. Bluetooth: their `bt_hci.h` has reply lengths for all Broadcom vendor commands.
  5. fsck: the 32-bit cut is in `CopyDiskBlocks` / `WriteBufferToDisk` (`SRepair.c`), same in current Apple and Debian
     sources; fix = cast to uint64_t before the shift, build our own.
- Wallpaper in that boot (owner): absent after the restart, appeared later. `build/shot-1225-home.png` shows it. The log
  (from line 314748) has early poster snapshot failures (`no content` x6, `mid-update` x7) and one home snapshot
  `completed SUCCESSFULLY in 3.465298 seconds`. Guess: the home wallpaper shows only once such a snapshot succeeds,
  so look at why the early attempts fail.
  Timeline (phone clock): MercuryPosterExtension exec 06:48:32 and again 06:48:41, failures 06:48:35-06:48:46, home
  snapshot started about 06:48:57 and succeeded 06:49:00; the lock one never succeeded in this log. When exactly the
  wallpaper became visible was not observed (screenshot 06:53), so the link to the snapshot is unproven.
- Kernel CI speed-up (owner approved): ccache 4.14.4 (pinned hash) through XNU's own `CCACHE`, `-MJ` removed because ccache
  refuses it, cached host tools, no Homebrew, time limits, stage times. Tested locally only: staging, the edits on the
  real makefiles, `tools/ci/stamp.py`, `tools/ci/limit.py`. Homebrew's API lists no Intel bottles for bash, gum and cmake;
  most likely that is why the tool step "hung" in `51797100667` and is slow in `51801050795` (guess, no step log yet).
  Next: when `51801050795` ends, one test build; its kernel hash must equal that run's kernel (same kernel sources).

## 2026-12-25 (evening) - speed: compared with the Mi 9T port, widgets fixed

- **Widgets fixed.** The LaunchServices database held almost none of the app extensions (guess: made on the first boot
  and never rebuilt). `build/ls-rebuild.payload` moved both csstore files aside (same folder, `a71-old-*.bak`). After the
  boot lsd made new ones: all 7 widgets of the query log are found (`LS=1`, before -10814), about 30 widget processes ran,
  Weather and News draw their own content ("Weather Unavailable", "No Stories") instead of white squares. The
  ExtensionFoundation query still gives 0. Intents extensions (MobileTimerIntents, WeatherIntents...) abort, same stack.
- **Wallpaper: the earlier guess is wrong.** In that boot the home snapshot succeeded (06:26:21) and both screens stayed
  black. Difference to the good boot before: Mercury drew surfaces 10, 11, 12, but backboardd never logged
  `XRGALPHA IOSurface N` (it does when the wallpaper shows). So the frames are lost between Mercury's present and the
  compositor. Not solved.
- Reference: `Pistachio-Project/hakios-xnu-kernel-davinci` (Mi 9T, same SM7150 + Adreno 618, docs in
  `research/davinci-src/`, GPL: ideas only). Their docs give about 57 fps, output at 60 Hz, memory vote 16383, touch boost,
  background work kept on the A55 cores (`amp_lesser`), far fewer launchd jobs, disk caches for pipelines.
- **What held us back (observed in our boot arguments and logs):** `sweetfb_hz=30` (`flushticks=2`, every second refresh;
  left from a diagnostic image of 11-20), `sweetddr=0` (no memory bandwidth vote, never tried on the A71), `sweetdtlog=` with 7
  processes (165,000 SpringBoard lines on the console in one boot), and the scheduler sees 8 equal cores.
- **Now on the phone:** `build/perf/fast.img` `160a8f70...bd85b64` (kernel 2146 unchanged, `sweetfb_hz=60 sweetddr=1`,
  no `sweetdtlog`), made by `build/a71-perf-pack.py`; Metal CI `51807591489` (`a24c2a2`: DontCare starts at zero, ir3 disk
  cache really built in; run `51806212371` had it compiled out, `-Dshader-cache=disabled` in the donor script).
  Boot: `SWEET DDR: ... MC0 0, SH0 0, ACV 0`, `flushticks=1`, `shader cache /var/tmp/sweet-mesa-cache/501: on`, 202 files
  after a minute. Rollback: `a71-ios26-2146-cache-reset.img` and `build/2144-metal-depth-only.payload`.
- Measured, same swipe script (7 rounds): frames 536-563 -> 653, average latency 10.6 ms (before 11.0-11.5). First run
  after the start: 16.7 ms, max 257 (before 17.9, max 494; not the same conditions, that one followed a backboardd restart,
  this one a full boot). First opening of Settings: 9.6 -> 5.9 s of CPU time, but the 9.6 s had its os_log on the
  console. All changes went in together, so the share of each is unknown. The earlier GMEM/sysmem comparison ran under the
  30 Hz limit and says nothing about speed: repeat it.
- Grey squares in the Games, App Store, Maps and Health icons are still there (old renders in the icon cache are possible).
- **Kernel 2148** (`386919e`, CI `51809890971`, running): turns on Bergamota's idle-core steering for the A71 (it was
  compiled in, but only the Poco F1's driver enabled it): user threads with base priority >= 31 take an idle A76 (cpu 6-7)
  first, the rest an A55. `sweetamp=0` = off for an A/B test. Contains 2147 (HFS). Untested. Next: pack with the arguments
  of `fast.img`, flash, look for `SWEET AMP: steering on: A76 mask 0xc0`, repeat `build/bench.sh` and `build/appopen.sh`.
- Kernel CI `51801050795` (2147): the kernel job succeeded, only the cancelled ramdisk job makes the run red. Installing the
  tools took 43 min, the build 16 min.
- Still costly: wland takes about 25 % of a core all the time; wifip2pd and watchdogd restart in a loop.

## 2026-12-25 (night) - code compared with the Mi 9T port, kernel patches 2149 and 2150

Reference: HakiOS, `Pistachio-Project/hakios-xnu-kernel-davinci` (not UniXNU), same SM7150. Read in its source and
`docs/PORTING-NOTES.md`; the numbers marked "theirs" are from those docs and were not reproduced here.

- **Showing a frame (biggest difference in the code).** Ours: one thread scales every frame 1125x2436 -> 1080x2400 on the
  CPU, pixel by pixel through a table (`presentScaled`), 11-12 ms a frame, max 21.7 ms (observed, `copy_us`). Theirs: the
  display controller fetches CoreAnimation's surface itself (zero-copy); before that they shared the scaling between
  threads on the A55 cores: 3 ms instead of 9-10 (theirs).
  -> **Patch 2149**: rows are copied in runs, shared by the caller and 3 helpers bound to cpu 2-4. Same nearest-neighbour
  picture. `sweetfb_threads=1` = no helpers. Log: `SWEET FB: frames are scaled by 4 threads`.
- **Zero-copy on the A71 is not a boot-argument change.** `sweetfb_direct=1` needs `sweetfb_mdp=1`; those paths use the
  SDM845's register layout and SMMU streams (0x880/0xc80) and were never tried on this phone. Their docs warn: an
  incompletely programmed QSEED3 gives black, scan-out surfaces must be physically contiguous, and GPU writes must wait
  until the panel releases a buffer. First step here: read-only register probes.
- **Disk.** Our UFS driver did not answer `DKIOCISSOLIDSTATE`, so XNU treated it as a spinning disk and held back
  low-priority I/O for longer. Theirs: answering it cut the longest pause from 9-13 s to 1.3-1.6 s.
  -> **Patch 2150** answers it. The effect on the A71 is not measured.
- **Scheduler.** Theirs: two clusters, background work kept on the A55. Ours: 8 equal cores; 2148 only steers wakeups to
  idle cores.
- **Services.** Theirs: about 22 launchd jobs; ours: 349 processes in the current boot.
- Not worth copying (theirs): their CPU governor (slower, off by default), dtsi display QoS tables (garbage on the panel),
  GPU clock knobs, LLCC (no measurable change).
- Method (theirs): one run varies by 1-2 fps, so repeat; report the total of long pauses next to the average.

State: 2149 and 2150 apply to the tree with the A71 series; not compiled, not booted. The queued build `51809890971` (2148
only) is replaced by one build with 2147-2150. Next: pack with the arguments of `fast.img`, flash, look for the
`SWEET AMP` and `frames are scaled by` lines, compare `copy_us` and repeat `build/bench.sh` and `build/appopen.sh`; then
`sweetamp=0` and `sweetfb_threads=1` separately.
- Kernel build with 2147-2150: CI `51811630303` (`96fa4c7`); `51809890971` was cancelled while still queued.
- **App installation, from the Note9 port** (owner sent it; `WiktorWdowiak/scion-crownlte`, `docs/appstore-anisette.md`,
  iOS 16.5; "theirs" = from that page):
  - Theirs: `installd` staging fails with ENOTSUP because `MIFileManager` uses `clonefile` (staging mode 2) and the volume is
    not APFS; switching to mode 1 (copy) fixes it. Our root is HFS+, so the same failure is likely (guess). Observed: the
    A71's `mobile_installation.log*` has no clonefile/ENOTSUP line, and TrollStore is the only app in the bundle folder,
    so ordinary installation was probably never exercised. Next: install one small free app and read that log.
  - Theirs: App Store apps install but are killed at launch (encrypted, no FairPlay). Their sign-in and purchases rest on a
    macOS VM answering for the phone and on stubbed FairPlay checks. Not taken over, same decision as on 11-24; only
    the installation fix is.
- **Wallpaper, good boot (`build/boot-l.txt`) against bad boot (`boot-m.txt`), observed:** the same up to the last step. In
  both, Mercury's first frame takes 11-14 s of encoding, the lock screen goes dark meanwhile, then SpringBoard logs
  `scene content state changed: ready`. Good: backboardd samples Mercury's surface at once (`XRGALPHA IOSurface 28`), then
  31 and 32. Bad: Mercury draws 6, 10, 11, 12 and backboardd logs none of them; the current boot has no such line either and
  the lock screen is black. So the poster is drawn and "ready", but its layer never reaches the compositor. Cause unknown.
- Screen going dark right after boot (owner): the lock screen's idle timer is 12 + 6 s and starts when SpringBoard asks for the
  backlight, but the first switch-on takes 10-13 s. Bad boot: on complete 06:26:05.5, idle off 06:26:08.0.
- **`cainfo`** (`userspace/debug/cainfo.c`, workflow `a71-debug-tools`, run `51813179599`): prints the render server's state through
  `CARenderServerGetInfo(port, pid, flags)`. backboardd answers only with the entitlements `com.apple.QuartzCore.get-info`
  and `com.apple.QuartzCore.debug` (the first build lacked get-info: "no answer"). Installed at `/var/tmp/cainfo`. Next: dump
  a bad and a good boot and compare the poster's context, layer host and image queue.
- Pixel 9 Pro port (`appmeloncreator/iTensor`, iOS 27, HakiOS kernel, Mali): Weather and the App Store ended about 2 s after
  asking for Metal because the plug-in gave them no device; naming them as Metal clients fixed both. Ours also refuses
  processes that are not listed (`sweetmtlextra`, 3 slots); in the current boot SpringBoard, chronod, WidgetRenderer_Default
  and the MapKit snapshot service were refused. To test with Weather.
- Current boot, late: backboardd was refused large RGBA16Float textures ("the GPU driver would not allocate a 1024x2240x1"),
  38 times, pool 759 MiB of its 768 MiB window. Not investigated.
- **Handoff 2026-12-25, wallpaper (observed):** with `sweetdtlog=backboardd` the first SpringBoard commit gives `SpringBoard (218) :
  CompressedImage port is MACH_PORT_NULL!` and `serialization error from context fe4c1bcc`; `cainfo` marks that context
  `(decode-error)`. Three black boots out of three checked have the mark; no good boot has been checked yet. QuartzCore
  makes the port with `mach_make_memory_entry_64(READ | VM_COPY | USE_DATA_ADDR)` (0x183fa9020) and ignores the error.
  Guess: `vm_map_copyin` refuses it (one candidate is a physically contiguous object). **Kernel 2151** (`4afff70`, CI
  `51815246381`, running) only logs the reason: look for `SWEET MEMENTRY` / `SWEET COPYIN`, then fix that.
- **Kernel 2147-2150 is on the phone:** CI `51811630303`, `build/perf/k2150.img` `68ef764b...c3f3d0`, readback OK, boots.
  Both log lines are there (steering on, 4 scaling threads). Frame copy 11-12 -> 2.0-2.4 ms. Swipe script: 653 -> 701 and
  746 frames, latency 11.2 / 11.6 ms (before 10.6), max 173 ms. Settings: 6.15 s of CPU (before 5.9): no gain. The A/B
  with `sweetamp=0` and `sweetfb_threads=1` was not done.
- **Next for speed (guess, from the code and counters):** 23-28 swaps/s; 566 of 1824 SwapWait calls gave up after 25 ms. In
  copy mode `swapWaitInner` answers "done" for swap N only when N was copied, so CoreAnimation, GPU and copy run one after
  another. Idea for 2152: also answer when N is the newest swap and the one before it was copied (one frame waiting, one
  being drawn; backboardd has 3 surfaces), behind a boot argument. Watch for black or half-drawn frames (see 2011).
  Also: wland took 24 % CPU while idle and watchdogd restarts in a loop (26 times in one boot).
- Kernel images are packed with `build/a71-pack-kernel.py` (`A71_KERNEL=path`); pass `sweetrtcoff=1798212185`, or the clock is
  16 days behind.
- Galaxy S20 port (`jesvi-eulah/Jesvi-iOS`, `docs/devices/x1slte/display.md`; ideas): raise SpringBoard's 20-30 fps animation
  caps, faster touch scan, fewer rendered pixels (750x1624). The repository's last commit is 27 November, so the new
  "Fixed FPS" video's change may not be in it.
- **Kernel 2151 result (observed, 2026-12-25):** `build/perf/k2151.img` `94dd4789...e4fd65e` flashed from TWRP, readback
  OK, on the phone now. The black-wallpaper error came again (`CompressedImage port is MACH_PORT_NULL!`, SpringBoard's context
  `(decode-error)`), with no `SWEET MEMENTRY` line: `vm_map_copyin` did not refuse the image, so the physically contiguous
  guess above is wrong. Not logged by 2151: a size of zero, a refused argument, a failed extra reference
  (`mach_port_mod_refs`; QuartzCore then sends 0), a right lost in the message.
- `caimg PID` (`userspace/debug/caimg.c`) looks for CompressedImage objects in a process and repeats the call. It found none in
  SpringBoard in that boot (90 MiB read). Either they are already freed or the search misses them; no conclusion from it.
- **Kernel 2152 + 2153** (`0a40886`, CI `51828011039`, started, not booted): 2153 logs each of those cases as `SWEET MEMENTRY` /
  `SWEET PORT`; 2152 keeps two frames in flight in copy mode (boot argument `sweetfb_copydepth`, 1 = old way).
- `a71:recovery` hung once during shutdown (last line `hfs: unmount initiated`), the phone had to be restarted by hand.
- **RAM: iOS had 3 GiB of the 3.95 it can have (fixed, on the phone).** `HIGH_MEM_SIZE` was cut to 0xc0000000 on 2026-10-22
  without a reason given. TWRP's device tree: the bank ends at 0x1fcb00000, so the Redmi's 0xfcc00000 ran 1 MiB past it. Now
  0xfc000000 (`A71_DRAM=0xfc000000` for `build/a71-pack-kernel.py`). `build/perf/k2151-4g.img` `747091cb...4348ea`: boots,
  254230 free pages (was 193008), no UFS errors. It did not cure the black wallpaper or the icon redrawing.
- **Swipe profile (observed, `spindump -notarget 4 5` works on the phone):** SpringBoard's main thread was busy 77 % of a home
  screen swipe, about half of it building and removing icon views (`-[SBFolderView updateVisibleColumnRange]` ->
  `_addIconViewsForIcons`); iconservicesagent redrew icons with Metal on most page changes (0 when idle). The S20 port
  found the same and has no fix. Coordinates of `sweettouch` are points (375x812).
- **A71Island `adcaa4b` (CI `51829951845`, installed, old one kept as `/usr/local/lib/A71Island.dylib.prev`):**
  `iconVisibilityHandling` returns 2 (keep every page's icons; Apple's own mode) for the root folder. Preference
  `IconVisibility`, -1 = off. `build/rounds.sh`, CPU per round of 6 swipes: SpringBoard 3.6-4.2 -> 2.2 s, iconservicesagent up
  to 4 -> 0 s. Swaps/s did not change (19-26). Both pages looked right in screenshots.
- After SpringBoard was restarted in a black boot the wallpaper came up (one case).
- wland's 24 % CPU is at priority 4, so it costs battery, not swipes. GPU jobs of about 210 ms appear when the screen goes on
  or off (GPU busy, not a timeout). `CA_FORCE_TIMER` (ios-flame) does not exist in iOS 26's QuartzCore.
- **Kernels 2152-2155** in one build: CI `51829798415` (`928b06d`), not booted yet. 2154: a shutdown that hangs resets after
  30 s. 2155: `SWEET EXIT` lines for launchd's children (watchdogd and wifip2pd restart every 10 s). Run `51828011039` was
  cancelled on purpose.

## 2026-12-27 — charging, sandbox answers, governor, SpringBoard hooks (kernels 2160-2165)

**Charging (observed).** 2160 writes the USB input limit into the register the charger really uses (0x19): 500 -> 1000 mA
asked. On the PC port the source sags (IVR, 0x13 = 08) at 1000...600 mA, so it settles at 500. iOS then drew everything the
port gives: -60...-200 mA at 30 % with the screen off. The same cable in TWRP, screen off: +510...+526 mA. So the drain is
ours: CPUs always at the top row (no governor in the iOS 26 kernel; 0198 `sweetpowersave` was only in the iOS 16 one),
wland 22 % of a CPU, crash loops. Changes, **not measured on the phone yet**:
- 2163: display off for 3 s -> both CPU groups and the L3 at the fastest row of the lowest voltage (A55 768 MHz, A76
  806 MHz), vsync notices 20 a second (`sweetpowersave=0` off); after a sag 50 mA steps and a new try every 2 minutes.
- wland 0031: rounds every 10 ms while the link is quiet (was 1 ms). Run 52083052726.
- 2165: a governor with the display on (`sweetgov=0` off): top row for 0.5 s after a touch or while frames come closer
  than 60 ms, else by load. After ios-hakios' davinci port (same SM7150).

**Sandbox stand-in (2162, 2164).** 2162: op 4 / 0x42 give a container path (PlugInKit extensions died without it:
MacinTalkAUSP, Spotlight indexers, photo picker; `sweetsbcont`). 2164: op 2 without an operation ("am I sandboxed?") is
answered yes to a process whose entitlements name a profile (`sweetsbself`). Read from the code: `sandbox_check` returns
the 64-bit word at args[0], which nothing wrote. MessagesBlastDoorService stops with "BlastDoor cannot run unsandboxed",
wifip2pd exits every 10 s for the same reason. 2161: a Metal device for every app (`sweetmtlall`).

**A wrong conclusion corrected.** `/var/local/sweet-native-env` accepted only FD_/IR3_/MESA_/GALLIUM_ names, so
`SWEET_FBREAD_BARRIER` never reached the driver ("env file ignores ..." in the log). The earlier "a barrier before every
framebuffer-reading draw changes nothing" was therefore **not tested**. `ios26-env-file.patch` lets SWEET_* and RB_*
through. Guess to test: RenderBox's uber_fragment reads `[[color(1)]]`; ours puts a barrier only before the first such
draw, davinci's plug-in before every one in sysmem, on top of FLUSH_PER_OVERLAP_AND_OVERWRITE (which Mesa sets here too).

**research/davinci-src/full is the best reference for this phone** (same SoC, iOS 26/27): `docs/PORTING-NOTES.md`,
`Documentation/boot-args.md`, `userland/userland/src/inject_sb.c`. Taken from it into A71Island (preference `Smooth`, a
mask, default 31): display links that prefer < 60 go at the panel's rate; pages, icons and widgets keep their visibility
during swipes; library pods rest off screen; no-op widget updates dropped; home stays under Control Center. Not measured.
Still to look at there: locationd waiting for fairplayd, dasd `lastModulation` from 1970, `kIMDPersistenceLastBuild`,
PSCI idle states, a DDR vote that drops when idle.

**Other facts.** No fixes were carried automatically from `xnu/patches` (iOS 16) to the 26 kernel: check there first
(0198, 0240 were missing). watchdogd exits every 10 s because the boot-args switch its monitoring off (status 0,
harmless). Settled speed before these changes (2158 quiet, swaps a second): widgets page 8-17, pages ~20, Control Center
12-24, library 8-16. GMEM instead of sysmem: no gain.

## 2026-12-27, afternoon: charging measured, icons in Settings, Weather's real cause

**Charging, measured from the same PC port, iOS, screen off:** before -60...-214 mA; kernel 2163 +21...+140; 2165 with
wland 0032 (SMEM address looked up once) +59...+136; **2166 (run 52086740620, `build/perf/k2166.img` `df6f867e...19d1`)
+157...+249**. TWRP gives +113...+276 in the same hour. 2166: 3 s after the display goes off MC0/SH0 go from 0x3fff to 3 GB/s
(1694/1435), the GMU to index 1, the gfx/mx floors to what the bootloader left; back on display on
("SWEET POWER: display off: memory 0, GPU 0"). `sweetdarkpower=0..3`. With the screen on in use it still discharges
(-450...-1300 mA).

**Grey icons in Settings = iconservicesagent crashing.** Chain, each step seen on the phone:
1. The device answered NO to family 1002, CoreImage took its OpenGL path and died on a null `glDisable`.
   `/var/local/sweet-mtl-families` now has `iconservicesagent 1002 3002` (per process; old file `.a71-1227`).
2. RenderBox then aborted: "unable to allocate sampler state" for filter 2 (Apple's private bicubic). A618 has none:
   linear, as for a shader's own sampler (`ios26-sampler-bicubic.patch`, run 52087038573, installed).
3. CoreImage then asks for stitched libraries; `_MTLDevice` read `-bitCodeHash` (NULL) of our functions.
   `ios26-stitched-libraries.patch`: Metal stitches with its own function objects, we take the AIR of the result (the way
   davinci's plug-in works). All CoreImage filters need this (Photos too).

**Icon squares.** Earlier tests that "changed nothing" were void: `/var/local/sweet-skip` is not in the driver at all, and
iconservicesagent ignores SIGTERM, so it never restarted with the new variables (`build/freshenv.sh` now uses `kill -9` and
prints both pids). Repeated properly, the squares stay the same with: a barrier before every framebuffer-reading draw,
`noubwc`, `RB_FUNCTION_POINTERS=0`, `RB_INLINE_LAYERS=0`, `RB_FRAGMENT_WRITES=0` (`RB_UBER_SHADER=0` only in the void round). So the error is a
deterministic one in some draw. `ios26-draw-dump.patch`: `SWEET_DRAW_DUMP=PROCESS:DIR` in sweet-native-env saves what each draw
leaves in its attachments, to find the first wrong one.

**Weather, routined, everything with a location: locationd stands still from the first seconds of every boot** (spindump:
main thread last ran 385 s ago, 19 waits on it in the system). It holds a silo in `ice::Client::start` ->
`AriHost::RegisterClient(..., 0xffffffff)`: an XPC message to `com.apple.commcenter.ari.rt.xpc` (modem channel) with no time
limit. CommCenter-noncellular declares that name and never answers without an Apple modem. `tools/a71-launchd-noari.py` takes
the one name out of the merged launchd.plist, so the lookup fails and the client goes on. Rollback:
`build/launchd-rollback-1227.payload`. fairplayd (davinci's culprit) is not in our job list at all.

**Refuted:** dasd's `lastModulation` from 1970 (the phone has today's date).

## Handoff 2026-12-27, evening (work stopped at the user's request)

**On the phone now:** `boot` = kernel 2167 (run 52091863581, `build/perf/k2167.img` `8fafee32...5509`), Metal run 52092678825,
wland run 52093598721 (`b24a373e...`), A71Island 52084120851. iOS is up, display off, 31 %, +195 mA in the last sample
(+37 and +87 earlier with the display off, -610 and -1040 in use). Nothing is building, nothing is half installed.
Rollbacks: `build/perf/k2166.img`, `build/metal-52087038573.payload`, `/var/local/bin/wland.a71-0032` on the phone.

**Icon squares: fixed (observed).** The draw dump led to a specialised `filter_blur` with one texture and sampler index 2:
freedreno told the GPU the number of samplers = number of textures, so sampler 2 read as zeros.
`mesa-freedreno-sampler-count.patch` counts the samplers a shader names. 27 freshly drawn icons and the first home page have
no squares. That set (`fresh-nsamp`) is now the live icon cache; the old one is kept beside it as
`com.apple.IconsCache.squares-1227`. Right after the restart Translate, Safari, TrollStore and a folder were blank; Safari
came back within a minute, the second page was not looked at again. Glass flicker and the App Library were not checked.

**Wi-Fi bars: real (observed).** 2167 and wland 0033 pass the live level: "apple80211: signal -70...-73 dBm" follows the radio
and the status bar icon shows it. wland 0034 asks the modem as well; its first build broke Wi-Fi (requests sent inside
packet handlers, nested receive over one static buffer; that cause is from the code). In the boot that installed the fixed
build Wi-Fi was missing too: "exec wland" comes before "SWEET PAYLOAD: finished", so probably the old binary was still
running. The next boot joined. Only one good boot so far.

**Cellular bars: not done.** The modem answers (MPSS.AT.4.3.c3) and reports both SIM slots empty, so there is no level to
show; without a card wland puts it in low power. `/var/local/cell.bars` holds `sim= reg= bars= rat= op=`, darwin notification
`org.a71.cell`. Missing: A71Island has to publish it in SpringBoard. Plan: override `setData:` / `setVolatileData:` for
`STTelephonyStatusDomainPublisher` only (they are inherited from `STStatusDomainPublisher`: add methods to the subclass, do
not replace the base) and fill `STMutableTelephonyStatusDomainSIMInfo`. The values of `serviceState` and `dataNetworkType`
still have to be read from SystemStatus. No tweak code was written.

**Weather and News widgets: still empty.** Location Services was off; I switched it on in Settings. weatherd now
stores a current location, but every forecast table, `geocodedLocation` and `availableDataSets` are empty, and
the app shows "--" for saved cities too. So the location is no longer what stops it; why no data arrives is not known. Next: a boot with
`sweetdtlog=weatherd` (packflash.sh takes it as an extra argument). News opens to its welcome page, "Continue" not pressed.
An "Allow widgets from Maps to use your location?" question was left unanswered.

**Also seen:** lskdd exits with -42660 over and over (112 times in this boot).

**Not started:** the four speed measurements on this build, App Library redraw, glass flicker, changing the wallpaper from
Settings, Battery glyph in Settings, black quarter in the wallpaper snapshot.
**To clean up later:** test files in `/var/tmp` (`dd`, `cainfo`, `spin-*`, `*.sh`) and the extra `com.apple.IconsCache.*` folders.

## 2026-12-27, night: status bar, News, what stops the App Store and Weather, kernels 2168 and 2169

**Status bar: done (observed on the screen).** A71Island run 52151649123. The free area around the island was centred for a
414 pt screen, ours is 375: the icons did not fit and the cellular bars were hidden. Now 375 and 137 pt wide (6 pt beside the
island, as on the iPhone). The cellular block fills the SIM's service and signal in the telephony status domain from
`/var/local/cell.bars`. Without a card iOS draws four small grey dots. Bars stayed after the test data was gone because
`systemstatusd` keeps the last state over a SpringBoard restart and a publisher sends only what differs from its empty start;
the first publication now changes every field twice. That a real card gives real bars is untested (both slots are empty).

**News works (observed):** welcome page passed, notifications declined, "Today" shows stories with pictures. The widget still
says "No Stories"; cause unknown.

**App Store: "Cannot Connect" on every page.** Network, bag and app.js load. From the log: `AMSMediaTokenService: Token request
encoding failed`, `AMSErrorDomain Code=12 "Mescal Failed: Failed to fetch hardware info"`, `Failed to determine FairPlay device
type`. The catalogue token request has to be signed by FairPlay for real Apple hardware. Forging that identity is not done here
(same decision as before for sign-in and downloads). fairplayd is out of our job list since 11-19 because it exits at once.

**Weather: probably the same wall (guess, from names only).** WeatherDaemon has `WDSJWTMescalSigner` and
`httpHeaderMescalAuthenticationKey`, and weatherd is a `fairplay-client`. Its log shows no error for the request itself. To be
confirmed with the Weather app's own log.

**Speed on 2167 (12 s per scene, swaps/s of the USB log windows):** pages 19-31, widgets 14, App Library 14-27, Control Center 35-45.
Before (2158): pages ~20, widgets 8-17, library 8-16, Control Center 12-24. In the widget scene half of WidgetRenderer's main
thread samples are a wait for a buffer map/alloc in the kernel. `SWEET RENDER` windows: map 1.6-3.4 ms and free 1.1-2.7 ms on average,
500-800 of each per 10 s, all under the lock a submission needs; about 30800 of 65536 spans mapped.

**Kernel 2168** (run 52150962142): the modem image goes through a write-combining window (its load takes over a minute, so Wi-Fi
and SSH come up 150-180 s after a reboot; do not take that for a failure), Metal address space in 48 pieces of 32 MiB (posters of
the wallpaper gallery were refused a slot and crashed).
**Kernel 2169** (run 52152631808): map and unmap no longer walk all spans a dozen times; the existing ranges are proved whole every
64th update as before. New log line `SWEET RENDER: vm us:` gives the time per phase.

## 2026-12-28 — kernel 2170, Maps, and why we are slower than the Mi 9T

**On the phone:** kernel 2170 (CI 52158430552, `build/perf/k2170b.img`, VERIFY OK), Metal 52155785827, A71Island 52158170855.
Fallback image: `build/perf/k2167-log2.img`.

- **2170 (observed):** GPU addresses up to 10 GiB, 60 windows of 128 MiB. The first build (52155781830) booted without a GPU:
  the table budget was smaller than the capacity rounded to 16K pages; fixed in `328c11e`. Now `GMU stage=9 finished errno=0`,
  the wallpaper was there on the first boot (one boot only), Wi-Fi up. **Maps, Measure and Fitness open and stay open**, before they crashed.
  Measure's camera picture is black; Weather widget "Unavailable" and News widget "No Stories" as before.
- **Speed on 2170, first run after a boot (12 s per scene, frames/s per 5 s window):** pages 19-58, widgets 19-35, Control Center
  20-30. Not better than 2167 in the busy windows. backboardd spends 12-19 ms of CPU per frame on encoding when a frame has
  about 120 draws (about 0.1 ms per draw); single GPU waits reach 0.7-1.3 s.
- **Cause (from the sources and the numbers above, not proved by an A/B):** our Metal bundle goes through Mesa's Gallium for
  every draw. The Mi 9T port (HakiOS davinci, same SM7150/A618) and NamiOS (Pixel 5, A620) use `hakios-metal`, which writes the
  command stream itself, renders in GMEM and caches state.
- **NamiOS** (`DenialOfGravity/NamiOS`, clone in `research/namios`, ignored by git): its `metal/` is MIT, has a chip row for the
  A618 and talks to the user client our kernel has (IOAcceleratorES type 0x4147, `NTNL` tunnel, ABI v1; same method numbers).
  Its kernels answer more submit flags than ours (display/BO list); not checked yet whether the driver sends them by default.
  Plan: build it in CI, try it with `hmbench` (`HMB_BUNDLE=`, no install; the program needs a name on the kernel's Metal list),
  then add the plug-in name to the kernel (`MetalPluginName` = `NamiMetal`, class `NamiMetalDevice`) behind a boot argument.
  Missing there: ASTC in hardware (decoded on the CPU). It is made for iOS 27.3; iOS 26 is untested.
  Its `docs/gpu-perf-guide.md` and `docs/learnings/` are worth searching.
- **Photos.** Opening a photo crashed because CoreImage asked for Apple2, got NO and used OpenGL. Worked around on the phone:
  `/var/local/sweet-mtl-families` has `Photos 1002` and `Spotlight 1002`; the driver should answer it for every process.
  The Library grid shows red noise. Observed with a draw dump: thumbnails are right in memory (ARGB order), the draw leaves only
  random red. The translated shader looks right with all constants 0. Cause not known; needs the ir3 code from the phone.
- **Do not fill the root volume.** It is 24 GB and 98 % full. A 145 MB dump of mine filled it: SpringBoard restarted, apps would
  not launch, and launchd rebooted "to device recovery environment" (it came back to iOS by itself). Check `df -k /` first.

## 2026-12-28, night — kernels 2171-2173, the direct Metal driver, room for the root (HANDOFF, stopped on the owner's request)

**On the phone:** kernel 2173 (CI 52164348938, `build/perf/k2173.img`, sha256 9f679ddb..., VERIFY OK), the old Metal bundle.
Known good before it: `build/perf/k2170b.img`. The new Metal driver is NOT installed.

- **2173 (one boot observed):** SpringBoard and backboardd start once (before, the kernel killed and restarted both), unlock by an
  injected swipe worked on the first try, calendar and clock icons there. A real finger was not tested on this boot. On the
  boot before (2171) the swipe to unlock did nothing until SpringBoard was restarted; the cause is a guess (the double start).
- **Boot logo does not show (owner: only text).** The log says `SWEET LOGO: drawn`. Probable cause, from the source:
  `sweet_bootlog_start()` in `osfmk/console/video_console.c` draws the log itself in graphics mode when `-v` is in the boot
  arguments, and does not look at `sweet_console_muted`. Next: check that `-v` is in the image's command line; return early there
  when the logo was drawn. Then look at the change from logo to lock screen (the owner wants a smooth one, as on an iPhone).
- **Device tree limit (observed):** above 0x4c000 bytes every process gets "unreadable entitlements" and launchd goes to recovery.
  Cause not known. `build/a71-pack-kernel.py` now refuses such an image; the logo is 2.5 KB for that reason.
- **`sweetgpudelay=1` breaks the GPU start** (errno 35: touch's ldoc11 vote must come first). 2173 waits for the rails instead.
- **Direct driver (NamiMetal), first build and first run:** CI 52164400933, jobs macos-26 and macos-15 passed (the Intel job was
  cancelled); artifact in `build/adreno-52164400933`. Run on 2171 with `hmtest.sh` from `/var/local/hmt`, nothing installed:
  1. `probe` was the last to submit when the kernel reported `GPU LOST` (RBBM_INT=0, no SMMU fault, CP_STATUS1=0x8103430e). Its
     output was lost (pipe buffer), so the test that hung is not known. Its built-in kernels are compiled for the A620
     (`tools/kernels.mk`, CHIP_ID); whether that is the cause is not known. Build them with the A618's id.
  2. `hmbench`: the empty buffer W1 passed; W2 (a clear) failed, but the GPU may already have been hung by `probe`, so this says
     nothing about W2 yet.
  3. Every pipeline was refused: "reader: unsupported module record 20" (`compiler/air/air_module.c`): the metallib comes from
     Xcode 26. Find out what record 20 holds before skipping it.
  Next: fix 1 and 3, and after a fresh boot run `hmbench` ALONE first (`--only W1,W2`), then `probe` with unbuffered output
  (`ssh -tt`). A hang costs a reboot: the picture flips between the last two frames and a screenshot is black.
- **Root volume 24 GiB -> about 116 GB (owner approved; order: copies, driver test, then grow).** Copies done:
  `backup/2026-12-28` (61 partitions, hashes checked) and `build/hfs-meta-2026-12-28`. **Nothing grown yet.** Steps in TWRP:
  fsck -n on a size-limited read-only loop, `tools/a71-hfs-grow.py ADB build/hfs-grow-2026-12-28 --write`, fsck on a loop of
  116366770176 bytes, boot, `df`. Then update the loop size in WORKFLOW and ROOT_BYTES in `tools/a71-payload.py`.
- `backup/2026-11-06`, the restore image AGENTS.md named, is no longer on this PC (when it went is not known).
  `backup/2026-12-28/boot.img` (kernel 2170) takes its place.
- Free on `/`: about 370 MB. `/var/local/hmt` (20 MB, the driver test) can go when the tests are done.
