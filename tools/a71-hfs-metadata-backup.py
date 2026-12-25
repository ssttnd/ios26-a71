#!/usr/bin/env python3
"""Copy the metadata of the iOS root (volume headers, bitmap, extents, catalog, attributes) from TWRP.

  a71-hfs-metadata-backup.py ADB_EXE OUT_DIR

Read only. Take it before fsck.hfsplus -y: the repair rewrites these structures. Each extent goes to
OUT_DIR/NAME-STARTBLOCK-COUNT.bin and is checked against a SHA-256 computed on the phone; extents.txt
lists them, so an extent can be put back with dd at its start block.
OUT_DIR holds file names from the phone: keep it out of git (build/ is ignored).
"""
import hashlib
import importlib.util
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
TGT = "/dev/block/by-name/userdata"
NW = 0x08000000 if os.name == "nt" else 0


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    adb, out = sys.argv[1:]
    spec = importlib.util.spec_from_file_location("a71_hfs_get", os.path.join(HERE, "a71-hfs-get.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    v = mod.RemoteHFS(adb)
    h = v.read(1024, 512)
    parts = [("header", 0, 1), ("alternate", v.total - 1, 1)]
    for name, off in (("bitmap", 112), ("extents", 192), ("catalog", 272), ("attributes", 352)):
        ext = v.cat_ext if name == "catalog" else v.fork_extents(h[off:off + 80])
        want = int.from_bytes(h[off + 12:off + 16], "big")
        if sum(c for _, c in ext) != want:
            sys.exit(f"{name}: {want} blocks, extents map {sum(c for _, c in ext)}")
        parts += [(name, s, c) for s, c in ext if c]
    total = sum(c for _, _, c in parts) * v.bs
    print(f"{len(parts)} extents, {total / 1e6:.0f} MB", flush=True)
    os.makedirs(out, exist_ok=True)
    lines = []
    for name, start, count in parts:
        dd = f"dd if={TGT} bs={v.bs} skip={start} count={count} 2>/dev/null"
        path = os.path.join(out, f"{name}-{start}-{count}.bin")
        with open(path, "wb") as f:
            subprocess.run([adb, "exec-out", dd], stdout=f, creationflags=NW, check=True)
        digest = hashlib.sha256()
        with open(path, "rb") as f:
            while chunk := f.read(1 << 22):
                digest.update(chunk)
        got = subprocess.run([adb, "shell", dd + " | sha256sum"], capture_output=True, text=True,
                             creationflags=NW).stdout.split()[0]
        ok = got == digest.hexdigest() and os.path.getsize(path) == count * v.bs
        lines.append(f"{name} start={start} count={count} sha256={got}")
        print("OK  " if ok else "BAD ", lines[-1], flush=True)
        if not ok:
            sys.exit(1)
    with open(os.path.join(out, "extents.txt"), "w", newline="\n") as f:
        f.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
