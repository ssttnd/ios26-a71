#!/usr/bin/env python3
"""Copy the phone's partitions (bootloaders, modem, persist, efs, recovery, boot...) from TWRP to the PC.

  a71-partition-backup.py ADB_EXE OUT_DIR [MAX_MIB]

Read only. Takes every partition up to MAX_MIB (default 256), never userdata. Each copy is checked against a SHA-256
computed on the phone. OUT_DIR holds IMEI-class data: keep it out of git (backup/ is ignored).
"""
import hashlib
import os
import subprocess
import sys

NW = 0x08000000 if os.name == "nt" else 0


def main():
    if len(sys.argv) not in (3, 4):
        sys.exit(__doc__)
    adb, out = sys.argv[1:3]
    limit = int(sys.argv[3]) << 20 if len(sys.argv) == 4 else 256 << 20

    def sh(cmd):
        return subprocess.run([adb, "shell", cmd], capture_output=True, text=True, creationflags=NW, check=True).stdout

    listing = sh("cd /dev/block/by-name && for p in *; do echo $p $(blockdev --getsize64 $p); done")
    parts = []
    for line in listing.splitlines():
        words = line.split()
        if len(words) == 2 and words[1].isdigit() and words[0] != "userdata":
            parts.append((words[0], int(words[1])))
    if not parts:
        sys.exit("no partitions listed: " + listing[:300])
    os.makedirs(out, exist_ok=True)
    sums, bad = [], 0
    for name, size in sorted(parts):
        if size > limit:
            print(f"skip {name} {size >> 20} MiB", flush=True)
            continue
        dev = f"/dev/block/by-name/{name}"
        path = os.path.join(out, name + ".img")
        with open(path, "wb") as f:
            subprocess.run([adb, "exec-out", f"cat {dev}"], stdout=f, creationflags=NW, check=True)
        digest = hashlib.sha256()
        with open(path, "rb") as f:
            while chunk := f.read(1 << 22):
                digest.update(chunk)
        phone = sh(f"sha256sum {dev}").split()[0]
        ok = phone == digest.hexdigest() and os.path.getsize(path) == size
        bad += not ok
        sums.append(f"{phone}  {name}.img")
        print(("OK   " if ok else "BAD  ") + f"{name} {size}", flush=True)
    with open(os.path.join(out, "SHA256-phone.txt"), "w", newline="\n") as f:
        f.write("\n".join(sums) + "\n")
    print(f"{len(sums)} partitions, {bad} bad")
    sys.exit(1 if bad else 0)


main()
