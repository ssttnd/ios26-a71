#!/usr/bin/env python3
"""Undo the misdirected block copies of the Linux fsck.hfsplus -y (540.1) on the A71 iOS root.

  a71-hfs-redo-fsck-copies.py ADB_EXE IMAGE MOVES_JSON BACKUP_DIR [--write]

When fsck_hfs -y separates overlapping files it copies their blocks to free ones, but this build cuts the
byte offsets of that copy to 32 bits: data of block X mod 2^20 lands on block Y mod 2^20 instead of X on Y.
Result: system files in the first 4 GiB are overwritten and the moved files get stale blocks.
MOVES_JSON lists the moves (old, new, count), from the metadata before (a71-hfs-metadata-backup.py) and after.

For each move:
  1. blocks new mod 2^20 (when that is not the new place itself) are put back from IMAGE;
  2. blocks old are copied to blocks new, as fsck meant to.
Valid only while the volume has NOT been mounted since that fsck run. Every range it writes is first saved
to BACKUP_DIR; every write is read back and compared. Without --write it only checks and prints.
"""
import hashlib
import json
import os
import subprocess
import sys

TGT = '/dev/block/by-name/userdata'
VOLUME_BLOCKS = 6291456
WRAP = 1 << 20
NW = 0x08000000 if os.name == 'nt' else 0


def main():
    args = [a for a in sys.argv[1:] if a != '--write']
    write = '--write' in sys.argv
    if len(args) != 4:
        sys.exit(__doc__)
    adb, image, moves, backup = args
    moves = json.load(open(moves, encoding='utf-8'))
    sha = lambda b: hashlib.sha256(b).hexdigest()

    def pull(start, count):
        r = subprocess.run([adb, 'exec-out', f'dd if={TGT} bs=4096 skip={start} count={count} 2>/dev/null'],
                           capture_output=True, creationflags=NW).stdout
        if len(r) != count * 4096:
            sys.exit(f'short read at block {start}: {len(r)} bytes')
        return r

    img = open(image, 'rb')
    plan = []       # (start, wanted bytes, why)
    for m in moves:
        old, new, n = m['old'], m['new'], m['count']
        if max(old, new) + n > VOLUME_BLOCKS:
            sys.exit(f'outside the volume: {m}')
        if new % WRAP != new:
            img.seek(new % WRAP * 4096)
            plan.append((new % WRAP, img.read(n * 4096), 'image -> ' + ', '.join(h[2] for h in m['hit'])))
        plan.append((new, pull(old, n), f'block {old} -> {m["file"]}'))
    spans = sorted((s, s + len(d) // 4096) for s, d, _ in plan)
    olds = sorted((m['old'], m['old'] + m['count']) for m in moves)
    if any(a[1] > b[0] for a, b in zip(spans, spans[1:])):
        sys.exit('ranges to write overlap each other')
    if any(s < oe and os_ < e for s, e in spans for os_, oe in olds):
        sys.exit('a range to write overlaps a source range')

    os.makedirs(backup, exist_ok=True)
    todo = []
    for start, want, why in plan:
        have = pull(start, len(want) // 4096)
        same = have == want
        print(f'{start}+{len(want) // 4096} {"already right" if same else "differs"}  {why}')
        if not same:
            path = os.path.join(backup, f'before-{start}-{len(want) // 4096}.bin')
            if not os.path.exists(path):
                with open(path, 'wb') as f:
                    f.write(have)
            todo.append((start, want))
    print(f'{len(todo)} of {len(plan)} ranges to write, {sum(len(w) for _, w in todo) // 4096} blocks')
    if not write:
        print('dry run: nothing written')
        return
    tmp = os.path.join(backup, 'range.tmp')
    for start, want in todo:
        with open(tmp, 'wb') as f:
            f.write(want)
        if subprocess.run([adb, 'push', tmp, '/tmp/range.bin'], capture_output=True, creationflags=NW).returncode:
            sys.exit('adb push failed')
        cmd = (f'[ "$(sha256sum < /tmp/range.bin | cut -d" " -f1)" = {sha(want)} ] && '
               f'dd if=/tmp/range.bin of={TGT} bs=4096 seek={start} conv=notrunc,fsync 2>/dev/null; rm -f /tmp/range.bin')
        subprocess.run([adb, 'shell', cmd], capture_output=True, creationflags=NW)
    os.remove(tmp)
    subprocess.run([adb, 'shell', 'sync; echo 3 > /proc/sys/vm/drop_caches'], capture_output=True, creationflags=NW)
    bad = [s for s, want in todo if sha(pull(s, len(want) // 4096)) != sha(want)]
    print(f'VERIFY {"OK" if not bad else "FAILED at " + str(bad)}: {len(todo)} ranges')
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
