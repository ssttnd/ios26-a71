#!/usr/bin/env python3
"""Turn on the HFS+ journal of the iOS root on the A71's userdata, from TWRP.

  a71-hfs-enable-journal.py ADB_EXE            check only, print what would be written
  a71-hfs-enable-journal.py ADB_EXE --write    write three blocks and verify them by readback
  a71-hfs-enable-journal.py --image IMAGE [--write]

The root image was made without a journal, so every reset in the middle of a sync could leave the
allocation bitmap and the catalog disagreeing, and blocks were handed out twice.

Needs, on a volume that fsck reports clean (attributes: unmounted, not inconsistent):
  /.journal              one contiguous extent, whole MiB, at least 8 MiB
  /.journal_info_block   one block
Create them with a package (tools/a71-payload.py, see docs/WORKFLOW.md). This tool then writes the
journal info block with kJIJournalNeedInitMask and marks both volume headers as journaled; the
kernel (hfs_early_journal_init) creates the journal itself at the next mount.
The original blocks are saved under build/hfs-journal-*/ first.
"""
import hashlib
import importlib.util
import os
import struct
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hfsread

TGT = "/dev/block/by-name/userdata"
NW = 0x08000000 if os.name == "nt" else 0
UNMOUNTED, INCONSISTENT, JOURNALED = 0x100, 0x4000, 0x2000
IN_FS, NEED_INIT = 1, 4
JIB = struct.Struct(">I32sQQ")
MIN_JOURNAL = 8 << 20


def open_volume(argv):
    if argv[0] == "--image":
        return hfsread.HFS(argv[1]), None, argv[1]
    spec = importlib.util.spec_from_file_location(
        "a71_hfs_get", os.path.join(os.path.dirname(os.path.abspath(__file__)), "a71-hfs-get.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.RemoteHFS(argv[0]), argv[0], None


def single_extent(v, path):
    i = v.info(path)
    if not i or i["type"] != "file":
        sys.exit(f"{path} is missing: install it with a package first")
    used = [(s, c) for s, c in i["ext"] if c]
    if len(used) != 1:
        sys.exit(f"{path} has {len(used)} extents, the kernel needs one: {used}")
    start, count = used[0]
    if count * v.bs < i["size"]:
        sys.exit(f"{path} has overflow extents")
    return start, count, i["size"]


def nodes_contiguous(v, header):
    """The journal cannot describe a B-tree node split over two extents (BTHasContiguousNodes)."""
    for name, off in (("extents", 192), ("catalog", 272), ("attributes", 352)):
        fork = header[off:off + 80]
        ext = v.fork_extents(fork)
        if not ext[0][1]:
            continue
        ns = struct.unpack(">H", v.fork_read(ext, 0, 512)[32:34])[0]
        per = max(1, ns // v.bs)
        if any(c % per for _, c in ext):
            sys.exit(f"{name} B-tree has nodes of {per} blocks split between extents {ext}")


def main():
    args = [a for a in sys.argv[1:] if a != "--write"]
    if not args or (args[0] == "--image" and len(args) < 2):
        sys.exit(__doc__)
    v, adb, image = open_volume(args)

    pri_off, alt_off = 1024, v.total * v.bs - 1024
    header = v.read(pri_off, 512)
    attrs = struct.unpack_from(">I", header, 4)[0]
    print(f"volume: {v.total} blocks of {v.bs}, attributes {attrs:#x}, last mounted by {header[8:12]}")
    if attrs & JOURNALED:
        sys.exit("already journaled")
    if not attrs & UNMOUNTED or attrs & INCONSISTENT:
        sys.exit("the volume is not clean: run fsck.hfsplus on a size-limited loop device first (NOTES, docs/WORKFLOW.md)")
    if v.read(alt_off, 2) != header[:2]:
        sys.exit("no alternate volume header at the end of the volume")
    nodes_contiguous(v, header)

    jib_start, jib_blocks, _ = single_extent(v, "/.journal_info_block")
    if jib_blocks != 1:
        sys.exit(f"/.journal_info_block has {jib_blocks} blocks, expected 1")
    j_start, j_blocks, j_size = single_extent(v, "/.journal")
    if j_size < MIN_JOURNAL or j_size % (1 << 20) or j_blocks * v.bs != j_size:
        sys.exit(f"/.journal has {j_size} bytes in {j_blocks} blocks")
    print(f"journal: block {j_start}, {j_size >> 20} MiB; info block {jib_start}")

    def journaled(old):
        new = bytearray(old)
        struct.pack_into(">I", new, 4, struct.unpack_from(">I", old, 4)[0] | JOURNALED)
        new[8:12] = b"HFSJ"
        struct.pack_into(">I", new, 12, jib_start)
        return bytes(new)

    info = JIB.pack(IN_FS | NEED_INIT, bytes(32), j_start * v.bs, j_size).ljust(v.bs, b"\0")
    # Whole 4 KiB blocks (the UFS logical block). The header that turns the journal on goes last.
    alt_base = alt_off - alt_off % 4096
    old_alt, old_pri = v.read(alt_base, 4096), v.read(0, 4096)
    a, p = alt_off - alt_base, pri_off
    writes = [
        ("info-block", jib_start * v.bs, v.read(jib_start * v.bs, v.bs), info),
        ("alternate-header", alt_base, old_alt, old_alt[:a] + journaled(old_alt[a:a + 512]) + old_alt[a + 512:]),
        ("volume-header", 0, old_pri, old_pri[:p] + journaled(old_pri[p:p + 512]) + old_pri[p + 512:]),
    ]
    for name, off, old, new in writes:
        print(f"  {name:17} at byte {off:<12} {hashlib.sha256(old).hexdigest()[:16]} -> {hashlib.sha256(new).hexdigest()[:16]}")
    if "--write" not in sys.argv:
        print("check only, nothing written")
        return

    save = time.strftime("build/hfs-journal-%Y%m%d-%H%M%S")
    os.makedirs(save, exist_ok=True)
    for name, off, old, new in writes:
        open(os.path.join(save, f"{name}-{off}.orig"), "wb").write(old)
        open(os.path.join(save, f"{name}-{off}.new"), "wb").write(new)
    print("originals saved in", save)

    def run(*a):
        return subprocess.run([adb, *a], capture_output=True, timeout=60, creationflags=NW)

    for name, off, old, new in writes:
        if image:
            with open(image, "r+b") as f:
                f.seek(off)
                f.write(new)
                f.flush()
                f.seek(off)
                back = f.read(len(new))
        else:
            local = os.path.join(save, f"{name}-{off}.new")
            dd = f"bs=4096 count={len(new) // 4096}"
            now = run("exec-out", f"dd if={TGT} {dd} skip={off // 4096} 2>/dev/null").stdout
            if now != old:
                sys.exit(f"{name}: the block changed since it was read, stopped")
            if run("push", local, "/tmp/hfsblk.bin").returncode:
                sys.exit("adb push failed")
            run("shell", f"dd if=/tmp/hfsblk.bin of={TGT} {dd} seek={off // 4096} conv=notrunc,fsync; sync")
            back = run("exec-out", f"dd if={TGT} {dd} skip={off // 4096} 2>/dev/null").stdout
        if back != new:
            sys.exit(f"{name}: VERIFY FAILED, restore from {save}")
        print(f"  {name}: VERIFY OK")


if __name__ == "__main__":
    main()
