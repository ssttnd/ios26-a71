# Working with the A71 (iOS 26): how-to

Practical reference for driving the phone, the builds and the logs from this Windows folder. Facts here were
checked on the phone; the dated history is in `NOTES.md`. Keep this file current when a procedure changes.

## Commits and continuing work

- Push every project commit to the current GitHub branch after committing. Verify that the remote branch contains
  the commit. If a push fails, diagnose and retry it without overwriting remote history.
- Continue authorized work through the next build, test, diagnosis and fix without waiting for another command.
  Treat CI and device progress as part of the task. Keep working on independent steps while a build runs or a
  specific action is blocked. Ask the owner only for a required authorization or input, or when an external
  blocker prevents further progress.
- Update `NOTES.md` after each milestone so the next session can pick up from the last verified result.

## Tools on this PC

- adb: `C:\Users\qqstee\Desktop\misc\misc\71stuff\Minimal ADB and Fastboot\adb.exe` (not in PATH). Python scripts
  want the Windows form of the path; in Git Bash call it as `"/c/Users/qqstee/Desktop/misc/misc/71stuff/Minimal ADB
  and Fastboot/adb.exe"`.
- `gh` is not installed. GitHub API calls go through `tools/flow/ghauth.py` (token from `git credential fill`, never
  printed). Its `API` points at `ssttnd/ios-a71`; set `ghauth.API = "https://api.github.com/repos/ssttnd/ios26-a71"`
  for this repo. The repo is public: no secrets, serials or Apple files in commits or Actions logs.
- Python: run standalone tools with `python -I -X utf8`. Use `python -X utf8` for the boot packer so it can import
  sibling modules from `tools/`. In Git Bash, run `tools/a71-payload.py` with
  `MSYS_NO_PATHCONV=1`, or `/System/...` turns into `C:/Program Files/Git/System/...`.
- **AGENTS.md rule 1:** no backslash escapes in heredocs or inline `python -c`/`echo`: Git Bash mangles them into
  real newlines/tabs inside generated C strings (broke xnu 2122 and the 2026-11-24 VBLUR edit). Write the content
  to a file with the file tool and run that file. Claude's hook `tools/hooks/heredoc-guard.py` blocks such calls.

## Phone states and how to move between them

| From | To | How |
|---|---|---|
| iOS | TWRP | **From the PC (xnu 2122, needs `sweetusb=3`):** with `tools/a71-usblog.py` running, write `a71:recovery` to `logs/usb-command.txt`. The logger sends it once and deletes the file; the log shows `SWEET USB: host asked for a reboot into recovery`, then TWRP appears in `adb devices` as `recovery` within ~1 min. `a71:reboot` (normal) and `a71:bootloader` also exist. Without 2122: owner's key combo. |
| TWRP | iOS | `adb shell twrp reboot system`. Plain `adb reboot` returns to TWRP. |
| hung boot | anything | Owner: long power press. |

Known fault: the **first boot after writing to the phone from TWRP sometimes hangs or panics early** (red shim
screen stuck after `SWEET EARLY 9`, shim blue `PANIC SYNC`, eventhandler assert, nothing on USB). Cause unknown.
Reboot once before concluding a build is broken; it has always booted the second time so far.

## Logs

- **USB console (primary):** `python -I -X utf8 tools/a71-usblog.py logs/usb-NAME.txt` as a background job. It finds
  the port by USB ID (usually COM7), reconnects across reboots and appends. Run **one** logger at a time: Windows
  gives the port to one process, and an old logger keeps writing the new boot into its own (old) file. Stop the old
  one before starting another. Only the new logger (2026-11-21 or later) can send commands.
- **Persistent ring from TWRP:** `python -I -X utf8 tools/pull_log.py` writes `latest_log.bin` / `latest_log.txt`
  (last 4 MiB of userdata). It holds the last boot that got far enough to write it; a boot that died very early
  leaves the previous boot there.
- Userland os_log pieces arrive split as `|process| text`; rejoin the `|backboardd|` (or other) pieces before parsing
  multi-part lines (draw traces).
- Kernel stack sampling (`--sample` in the packer) matches the exact short process name from `proc_name()`,
  limited to 16 characters. Use `--sample MercuryPosterExt` for MercuryPosterExtension. Look for `SMP: sampling`
  to confirm the filter and `SMP <name>[<pid>]` for a captured stack. The first sample comes about 90 s after boot.

## Writing to the phone (from TWRP)

- **Boot image** (allowed without asking while debugging, verified by hash):
  `python -I -X utf8 tools/a71-flash-boot.py ADB_EXE IMAGE SHA256 --no-reboot`, then `twrp reboot system`.
  Check what is on `boot` first: `adb shell 'head -c SIZE /dev/block/by-name/boot | sha256sum'`.
- **Packages** into the root (raw area at the end of userdata, applied by the kernel at the next boot when the
  image has `sweetpayload=1`):
  `MSYS_NO_PATHCONV=1 python -I -X utf8 tools/a71-payload.py build OUT.payload ITEM...` then
  `... a71-payload.py write ADB_EXE OUT.payload` (prints `VERIFY OK sha256`). Items: `tree:DIR=/dest`,
  `text:/dest=CONTENT`, `file:LOCAL=/dest[@MODE]`, `rm:`, `mv:`, `link:`. The log shows
  `SWEET PAYLOAD: finished N/N errno=0` on the next boot.
- **Never use a delayed package** (`sweetpayloaddelay`, xnu 2120): a live install corrupted an HFS catalog node
  (2026-11-20). Install at mount only.
- Do not touch bootloaders, recovery, modem, persist or the backups. Other destructive steps need the owner's OK.

## Checking and repairing the iOS root (HFS)

From TWRP. `SWEET HFSINC` lines in the USB log mean the volume is damaged: repair it before testing anything else.

1. `python -X utf8 tools/a71-hfs-scan.py ADB_EXE` (read only): bad records and cross-linked ranges.
2. `python -X utf8 tools/a71-hfs-metadata-backup.py ADB_EXE build/hfs-meta-DATE` (read only, ~375 MB).
3. Push `build/fsck-arm64/fsck-arm64.tgz` to `/tmp`, unpack, and use a loop device limited to the volume:
   `losetup -S 25769803776 /dev/block/loop1 /dev/block/sda32`. **Never run fsck on sda32 itself.** Run `-f -n` first;
   `-f -y` needs the owner's OK. Run `-f -n` again, then `losetup -d /dev/block/loop1`.
   **`-y` of this fsck (540.1-Linux) damages the volume when `-n` reports `Overlapped extent allocation`:** it moves
   the overlapping files, but cuts the byte offsets of the block copy to 32 bits, so the data lands in the first
   4 GiB (dyld cache) and the moved files get stale blocks; its own recheck does not see it. Do not run `-y` on such
   a volume without step 2 before it and `a71-hfs-redo-fsck-copies.py` after it, before iOS mounts the volume.
4. `a71-hfs-diffmap.py ADB_EXE build/ios26-root-a71-23G90.img`: system files must still match the image. If not,
   `a71-hfs-restore-extents.py`.

5. `a71-hfs-stale-extents.py ADB_EXE` must report 0 records. fsck keeps such records and they bring the damage back.
   Remove them with `a71-hfs-purge-extents.py ADB_EXE [--empty WAL_PATH] [--write]` (owner's OK), then fsck again.
   Purging first also leaves `fsck -y` no overlaps to move, which avoids its copy bug.

Journal: `tools/a71-hfs-enable-journal.py ADB_EXE [--write]` turns it on once `/.journal` and `/.journal_info_block`
exist and the volume is clean. On a journaled volume an unclean reset leaves transactions in the journal, and our
readers and fsck in TWRP then see an older state: reboot iOS cleanly before reading or repairing.

## Buttons and touch from the PC (xnu 2144)

Write to `logs/usb-command.txt` (USB logger running): `a71:key:N[:MS]` (0 power, 1 volume up, 2 volume down,
3 home; default 100 ms), `a71:tap:X,Y`, `a71:swipe:X1,Y1,X2,Y2[,MS]` (default 300 ms), panel pixels 1080x2400.
Wake and unlock before a screenshot: `a71:key:0`, then `a71:swipe:540,2350,540,1200,250`. If the key turned the
screen off (it was already on), send `a71:key:0` again. The log shows `SWEET USB: host key|tap|swipe ...`.

## Metal CI builds the donor's frontend

The iOS 26 job (`native-metal.yml`, input `ios26=true`) compiles DC28088's `SweetNativeLibrary.inc` and
`sweet_native_ext.c/h`, not `userspace/native-metal/frontend|backend`. Put every Metal change in a patch listed in
that job (`ios26-*.patch`). Generate patches against a tree made from `build/buffer-texture-base` plus the earlier
patches, and keep each file's original line endings (the donor files are CRLF there, LF in CI; git stores LF).

## Remote access and screenshots over Wi-Fi

With iOS booted and on Wi-Fi (about 60-90 s after the start): `python -X utf8 tools/a71-ssh.py run COMMAND`,
`... shot OUT.png` (540x1200, owner's rule: use this one, not the small USB frame), `... swipe X1 Y1 X2 Y2 [MS]`
(points, 375x812), `... run '/usr/local/bin/sweetreboot recovery'` (TWRP, also when USB is dead).
Key login only, with the project key in ignored `research/ios26/`.

## USB screenshots (xnu 2126)

Fallback when Wi-Fi is down: 180x400 only.

Build with `--usb --usb-shot`. With the USB logger running, send
`a71:shot` through `logs/usb-command.txt`. The phone sends a downscaled
RGB frame over ACM. The frame stays out of the phone's persistent log.
Extract the last complete frame with
`python -I -X utf8 tools/a71-dbg.py shot-log USB_LOG OUT.png`.
Keep the USB log and screenshots in ignored directories.

## Wallpaper diagnostics

- The launchd job `org.a71.poster-probe` runs `/private/var/local/poster.sh`
  without arguments and lists the lock and home configurations after 120 s.
  It writes `/private/var/local/poster.log`. To set a poster deliberately, run
  the script as mobile with `--select PROVIDER DESCRIPTOR`.
- For a variant-switch test, keep the existing snapshots and cache. Capture
  the lock screen, home screen and cover sheet after the switch and match
  PosterBoard's configuration and role to the USB log. In TWRP,
  `tools/a71-hfs-get.py` can read the probe log without mounting userdata.
- For a Liquid Glass test on 2125, compare a home-page swipe with a return
  from App Library. Correlate the visible change with `GLASSSTAT` and
  `recopies` in the same USB capture. The counters cover different events
  and are not frame identifiers.

## Boot images

Packer (repack differs only in the ADT random seed, by design):

```
python -X utf8 tools/a71-pack-ios26.py --kernel KERNEL --shim research/a71-boot-before/kernel \
  --dtb research/a71-boot-before/dtb --product-adt build/a71-ios26-n104.adt --touch --keys \
  --adreno-firmware ../ios-a71/research/a71-firmware --metal --payload --cpufreq --usb \
  --rtcoff 1778420636 --dtlog MercuryPosterExtension --fb-hz 30 --fb-scale 2 -o build/NAME.img
```

`--usb` (sweetusb=3) is required for the USB log and for PC commands. Leave `--wifi` off: Wi-Fi resets the phone.

### Native-width display test

`--native-width` selects a 1080×2340 canvas at 3× in the iOS 26 device tree. The existing managed
`com.apple.iokit.IOMobileGraphicsFamily.plist` also needs `canvas_width=1080` and `canvas_height=2340`.
Save its original bytes before installing the preference. When installed through a raw payload, the preference
takes effect on the following boot. Reboot with the same boot image after `SWEET PAYLOAD: finished`.
Confirm `SWEET FB: swap` shows a 1080×2340 source and destination before assessing the UI.

## CI (GitHub Actions, repo ssttnd/ios26-a71, branch `codex/a71-settings`)

- **Do not build the kernel for every small change (owner's rule, 2026-12-25).** A kernel build is long. Collect small
  kernel changes as patches, check that the series applies, and dispatch one build for the batch. Before that, test
  whatever does not need a new kernel: boot arguments (repack the image), packages, Metal-only builds, the VM. Build at
  once only for a fix that blocks work or protects data, or when the next step cannot go on without it.
- Kernel: workflow `xnu26.yml`, dispatch with input `adreno=true`. Patches are every
  `xnu/patches-12377-adreno/*.patch` in name order, applied after the donor 2000-2011 series. Artifact
  `xnu26-kernel` (`kernel.development.sweet` + `SHA256SUMS`; check the hash). ~20 min.
  Since 2026-12-25 it keeps two caches: `xnu26-ccache-*` (compiled objects) and `xnu26-tools-*` (mig, CTF tools,
  AvailabilityVersions; not the headers, they depend on our patches). The step output lists the time of every stage and
  the ccache hit rate; `build.log` has elapsed times. Do not add `brew install` there: Homebrew has no Intel bottles for
  bash, gum and cmake, so it builds them from source. The Apple KDK is not cached (public repository).
- Metal: workflow `native-metal.yml`, dispatch with input `ios26=true`. It applies
  `userspace/native-metal/ios26-mip-views.patch`, `ios26-blur-attachments.patch`, `ios26-image-write-levels.patch`
  to the pinned donor. The last one is generated by `research/ios26/make-image-level-patch.py` (tracked with
  `git add -f`; `research/` is ignored); edit the generator, regenerate, never hand-edit the patch. The generator
  diffs against `research/ios26/native-glass-src/base-mip-blur` (ignored, LF): a copy of `donor/userland` and
  `donor/tools` (donor already has mip-views) with `ios26-blur-attachments.patch` applied. Rebuild it that way if it is
  missing; diffing against `donor` itself broke CI once (hunks next to blur lines). Before pushing, check the series:
  LF copy of donor, `git apply -R ios26-mip-views.patch`, then apply all three in order. Artifact
  `a71-sweet-metal26`: check all six files against `build.json`, then package
  `tree:.../SweetMetal2.bundle=/System/Library/Extensions/SweetMetal2.bundle`.
- Making a kernel patch: copy the touched files from `research/xnu-12377` (CRLF: convert to LF), apply the earlier
  `21xx` patches that touch them (`git apply --include=...`), edit, `git diff`, add a header paragraph, and check the
  series applies again before pushing.
- Cancel a superseded run instead of letting two builds race for the same purpose.

## Offline shader checks (no phone)

- Local Linux VM (QEMU/WHPX, headless): `python research/root-vm/start.py`; ssh `builder@127.0.0.1 -p 2227` with
  `research/root-vm/id_ed25519` and a fresh known_hosts file (the overlay disk is recreated, so the host key
  changes). Host `air2nir` is built in `~/w/work/build-host` from Mesa 25.0.7 + donor + our Metal patches
  (`-Dgallium-drivers=` is enough). Donor sources under `research/ios26` are CRLF: convert before `git apply`.
- `air2nir --report FILE.metallib` translates every function and prints one line each with `translate=ok|fail`,
  `error=`, `notes=` (approximations). Function constants are all 0; the VM copy has a local
  `AIR2NIR_FC_ONES=1` sweep. A pipeline specialised with other values can still fail on the phone.
- System metallibs from the reference root (Apple files, ignored, never commit): `research/metallibs/` (index.txt),
  wrapped/fat ones such as QuartzCore's in `research/metallibs-wrapped/`.
- To build the VBCAP replay harness in the Linux VM, install `libdrm-dev` before configuring Mesa. Use the
  donor AIR/Metal-patched Mesa tree, run `python3 install-vbcap-replay.py mesa-25.0.7` with the two files from
  `tools/` side by side, and configure Meson with `-Dgallium-drivers=freedreno,softpipe`. Put the VM's
  `~/w/venv/bin` on PATH for Meson and Ninja. Build `src/gallium/drivers/freedreno/air_metal_test`.
  Its invocation is `air_metal_test --vbcap LIB VERT FRAG CAPTURE OUT.pam`. This harness renders the captured
  geometry and texture levels into a cleared target. VBCAP1 omits noise texture slot 9 and the original
  viewport, scissor, blend, and function specialization state. Softpipe's NIR-to-TGSI path currently aborts
  on the half-float texture result in `variable_blur_frag_lph`. The `_lpf` variant takes float32 scalars in
  fragment buffers 5 and 6, so it cannot directly substitute for that capture.
- To try the same harness with LLVMpipe on Ubuntu 24.04, install `llvm-dev` and `libzstd-dev` in the VM,
  rerun the installer, then reconfigure Mesa with `-Dllvm=enabled -Dgallium-drivers=freedreno,softpipe,llvmpipe`.
  The harness selects LLVMpipe in that build. The FP32 control can distinguish solid masks and mip levels,
  but the gradient test reads a constant mip, and the matching FP16 shader currently crashes in LLVM 18.

## Diagnostics built into the Metal driver

- `GLASSSTAT` (always on): once a second per process, draws executed and how many were CoreAnimation glass/blur.
- Periodic draw trace: file `/var/local/sweet-native-drawlog-every` = `SECONDS DRAWS PROCESS` (install with a
  package), e.g. `10 800 backboardd`. Each window logs `DRAW` lines with texture ids/levels; glass draws also log
  `TEXSTAT` (readback of the sampled blur texture).
- Owner markers: volume-up presses appear as `SWEET KEYS: key=1` in the same USB log (key=2, volume down, has
  never been seen). Agreed code: one press = glass gone, two presses = glass visible.

## Small tools and traps (2026-12)

- `export MSYS_NO_PATHCONV=1` before `tools/a71-payload.py build` in Git Bash: without it `/usr/local/...` destinations
  become `C:/Program Files/Git/...`. Items: `file:LOCAL=/dest@755`, `tree:DIR=/dest`.
- Metal for iOS 26: `gh workflow run native-metal.yml -f ios26=true`. The transport (`sweet_drm.cpp`) also comes from the
  pinned donor, not from `userspace/native-metal/transport`: change it with a patch applied in "Prepare the pinned iOS 26
  renderer". wland: `gh workflow run wifi.yml`, patches in `userspace/wifi/patches`.
- `/var/local/sweet-native-env`: KEY=VALUE for FD_, IR3_, MESA_, GALLIUM_, SWEET_ and RB_ names; check the log for
  "env file sets" before believing a test.
- `build/pstop.py` battery current and CPU per process over 40 s; `build/freshenv.sh NAME LINE...` (on the phone) renders
  the icons anew with extra env lines and puts the active icon cache back; `build/isd2png.py` turns an icon cache into a
  picture; `build/isl-install.sh RUN` installs A71Island. Never reset the active icon cache.
- Keep the screen off when it is not needed: with it on, a PC port does not cover what the phone draws.
- wland's log is not in the USB log. From TWRP: `python -X utf8 tools/a71-hfs-get.py ADB /private/var/local/wland.log OUT`
  (last boot's is `.prev`). It holds the network name: keep it out of git.
- A wland installed by payload is only used from the second boot: the first one starts the old file before the payload.
- `SWEET_DRAW_DUMP=PROCESS:DIR` in sweet-native-env saves every draw's attachments (make DIR writable for the process).
