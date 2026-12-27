#!/usr/bin/env python3
"""Grow the iOS root (HFS+ at the start of the A71's userdata) into the unused rest of the partition, from TWRP.

  a71-hfs-grow.py ADB_EXE SAVE_DIR            plan only, nothing is written
  a71-hfs-grow.py ADB_EXE SAVE_DIR --write    write (owner's OK needed), then read back
  a71-hfs-grow.py ADB_EXE SAVE_DIR --undo     put the saved blocks back; ONLY before iOS has mounted the grown volume

What hfs_extendfs does, offline: the allocation file gets a second extent at the old end of the volume, the new last
block holds the alternate volume header, the old one is freed, the header gets the new size. No file is moved.
Needs an empty journal and a cleanly unmounted volume; run fsck -f -n before and after. The end of the partition
stays out of the volume: the log ring (1025 blocks), the package area (65536 blocks) and 1 GiB between.
The primary header goes last: until it is written the old volume stays valid.
"""
import hashlib
import os
import struct
import subprocess
import sys

TGT = "/dev/block/by-name/userdata"
BS = 4096
BITS = BS * 8
RESERVED = 1025 + 65536 + (1 << 30) // BS
NW = 0x08000000 if os.name == "nt" else 0


class Phone:
    def __init__(self, adb):
        self.adb = adb
        if self.run("get-state").strip() != b"recovery":
            sys.exit("phone is not in TWRP")
        real = self.sh("readlink -f " + TGT)
        if not real or real in self.sh("cat /proc/mounts"):
            sys.exit("userdata is mounted or missing")
        self.blocks = int(self.sh("blockdev --getsize64 " + real)) // BS

    def run(self, *args):
        return subprocess.run([self.adb, *args], capture_output=True, creationflags=NW, check=True).stdout

    def sh(self, cmd):
        return self.run("shell", cmd).decode().strip()

    def read(self, start, count):
        data = self.run("exec-out", f"dd if={TGT} bs={BS} skip={start} count={count} 2>/dev/null")
        if len(data) != count * BS:
            sys.exit(f"short read at block {start}: {len(data)} bytes")
        return data

    def write(self, start, data, tmp):
        if len(data) % BS:
            sys.exit("write is not whole blocks")
        with open(tmp, "wb") as f:
            f.write(data)
        self.run("push", tmp, "/tmp/grow.bin")
        want = hashlib.sha256(data).hexdigest()
        if self.sh("sha256sum /tmp/grow.bin").split()[0] != want:
            sys.exit("push is damaged, nothing written at block %d" % start)
        self.sh(f"dd if=/tmp/grow.bin of={TGT} bs={BS} seek={start} conv=notrunc,fsync 2>/dev/null; sync; "
                "echo 3 > /proc/sys/vm/drop_caches")
        got = hashlib.sha256(self.read(start, len(data) // BS)).hexdigest()
        print(f"  block {start} +{len(data) // BS}: {'OK' if got == want else 'VERIFY FAILED'}", flush=True)
        if got != want:
            sys.exit(1)


def be32(b, o):
    return struct.unpack_from(">I", b, o)[0]


def free_count(bitmap, total):
    if total % 8:
        sys.exit("total is not a multiple of 8")
    return total - bin(int.from_bytes(bitmap[:total // 8], "big")).count("1")


def main():
    if len(sys.argv) not in (3, 4) or (len(sys.argv) == 4 and sys.argv[3] not in ("--write", "--undo")):
        sys.exit(__doc__)
    phone, save = Phone(sys.argv[1]), sys.argv[2]
    mode = sys.argv[3] if len(sys.argv) == 4 else ""
    os.makedirs(save, exist_ok=True)
    tmp = os.path.join(save, "write.tmp")

    if mode == "--undo":
        for name in ("bitmap", "header"):
            with open(os.path.join(save, f"old-{name}.bin"), "rb") as f:
                phone.write(1 if name == "bitmap" else 0, f.read(), tmp)
        return

    block0 = phone.read(0, 1)
    vh = block0[1024:1536]
    attrs, total, free = be32(vh, 4), be32(vh, 44), be32(vh, 48)
    if vh[:4] != b"HX\0\5" or be32(vh, 40) != BS:
        sys.exit("not the HFSX volume with 4 KiB blocks")
    if not attrs & 0x2000 or not attrs & 0x100 or attrs & 0x800:
        sys.exit(f"attributes {attrs:#x}: need journaled, unmounted, consistent")
    jib = phone.read(be32(vh, 12), 1)
    joff = struct.unpack_from(">Q", jib, 36)[0]
    jh = phone.read(joff // BS, 1)
    magic, _, jstart, jend = struct.unpack_from("<IIQQ", jh, 0)
    if magic != 0x4A4E4C78 or jstart != jend:
        sys.exit("the journal is not empty or not readable")

    alloc_size, _, alloc_blocks = struct.unpack_from(">QII", vh, 112)
    ext = struct.unpack_from(">16I", vh, 128)
    if ext != (1, 192) + (0,) * 14 or alloc_blocks != 192 or alloc_size != 192 * BS or total != 192 * BITS:
        sys.exit(f"allocation file is not the one of the 24 GiB image: {ext} total {total}")
    bitmap = phone.read(1, 192)
    if free_count(bitmap, total) != free:
        sys.exit("free blocks in the header and the bitmap differ: run fsck")

    new_total = (phone.blocks - RESERVED) // BITS * BITS
    extra = new_total // BITS - 192
    if new_total <= total or new_total + RESERVED > phone.blocks:
        sys.exit("no room to grow")
    old_alt = total - 1
    if not bitmap[old_alt // 8] & 1:
        sys.exit("the old alternate header's block is not in use")

    old_part = bytearray(bitmap)
    old_part[old_alt // 8] &= 0xFE
    new_part = bytearray(extra * BS)
    for i in range(extra):
        new_part[i // 8] |= 0x80 >> (i % 8)
    new_part[-1] |= 1
    new_free = free + (new_total - total) - extra
    if free_count(bytes(old_part) + bytes(new_part), new_total) != new_free:
        sys.exit("internal: free count")

    nvh = bytearray(vh)
    struct.pack_into(">II", nvh, 44, new_total, new_free)
    struct.pack_into(">Q", nvh, 112, (192 + extra) * BS)
    struct.pack_into(">I", nvh, 124, 192 + extra)
    struct.pack_into(">II", nvh, 136, total, extra)
    head = bytearray(block0)
    head[1024:1536] = nvh
    tail = bytearray(BS)
    tail[-1024:-512] = nvh

    gb = BS / 1e9
    print(f"partition {phone.blocks} blocks; volume {total} -> {new_total} blocks ({total * gb:.1f} -> {new_total * gb:.1f} GB)")
    print(f"free {free * gb:.2f} -> {new_free * gb:.1f} GB; bitmap 192 -> {192 + extra} blocks, new extent at {total}")
    print(f"left at the end: {phone.blocks - new_total} blocks ({(phone.blocks - new_total) * gb:.2f} GB)")
    if mode != "--write":
        print("plan only, nothing written")
        return
    for name, data in (("header", block0), ("bitmap", bitmap)):
        path = os.path.join(save, f"old-{name}.bin")
        if os.path.exists(path):
            sys.exit(f"{path} exists: use a new SAVE_DIR")
        with open(path, "wb") as f:
            f.write(data)
    phone.write(total, bytes(new_part), tmp)
    phone.write(new_total - 1, bytes(tail), tmp)
    phone.write(192, bytes(old_part[-BS:]), tmp)
    phone.write(0, bytes(head), tmp)
    print("GROWN: now fsck -f -n on a loop of", new_total * BS, "bytes")


main()
