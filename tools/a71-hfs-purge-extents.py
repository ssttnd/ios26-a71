#!/usr/bin/env python3
"""Remove stale records from the extents overflow B-tree of the A71 iOS root.

  a71-hfs-purge-extents.py ADB_EXE | --image IMAGE  [--empty PATH]... [--save DIR] [--write]

Stale records (see a71-hfs-stale-extents.py) start past the end of their file or belong to deleted files.
fsck_hfs keeps them, and when the file grows again its blocks are claimed a second time.
--empty PATH: also give a file that is already cross-linked an empty data fork (size 0, no blocks) and remove
all its overflow records. Meant for SQLite -wal files: an empty WAL is valid, the database falls back to its last
checkpoint. The file's old blocks stay marked as used until fsck -y, which then has no overlap left to move.

The volume must not be mounted. Without --write it only prints. With --write the original blocks are saved to
--save DIR first and every write is read back.
"""
import argparse
import hashlib
import importlib.util
import os
import struct
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
TGT = '/dev/block/by-name/userdata'
NW = 0x08000000 if os.name == 'nt' else 0


def load(name):
    spec = importlib.util.spec_from_file_location(name.replace('-', '_'), os.path.join(HERE, name + '.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class Tree:
    """The extents B-tree with edits kept in memory."""

    def __init__(self, v):
        self.v, self.ext, self.nodes, self.dirty = v, v.fork_extents(v.extfork), {}, set()
        hdr = v.fork_read(self.ext, 0, 512)
        self.ns = struct.unpack('>H', hdr[32:34])[0]
        self.depth, self.root, self.records, self.first = struct.unpack('>HIII', hdr[14:28])

    def node(self, i):
        if i not in self.nodes:
            self.nodes[i] = bytearray(self.v.fork_read(self.ext, i * self.ns, self.ns))
        return self.nodes[i]

    def split(self, i):
        """records of node i as bytes objects"""
        d = self.node(i)
        n = struct.unpack('>H', d[10:12])[0]
        off = [struct.unpack('>H', d[self.ns - 2 * (k + 1):self.ns - 2 * k])[0] for k in range(n + 1)]
        return [bytes(d[off[k]:off[k + 1]]) for k in range(n)]

    def join(self, i, recs):
        d = self.node(i)
        out = bytearray(self.ns)
        out[:14] = d[:14]
        struct.pack_into('>H', out, 10, len(recs))
        pos = 14
        for k, r in enumerate(recs + [b'']):
            struct.pack_into('>H', out, self.ns - 2 * (k + 1), pos)
            out[pos:pos + len(r)] = r
            pos += len(r)
        if pos > self.ns - 2 * (len(recs) + 1):
            sys.exit(f'node {i} overflows')
        self.nodes[i] = out
        self.dirty.add(i)


def key(rec):
    """(fileID, forkType, startBlock)"""
    if struct.unpack('>H', rec[:2])[0] != 10:
        sys.exit('unexpected extents key length')
    return struct.unpack('>I', rec[4:8])[0], rec[2], struct.unpack('>I', rec[8:12])[0]


def purge(t, drop):
    """Delete the leaf records for which drop(key) is true; returns [(key, blocks)]."""
    parents, level = {}, [t.root]
    while level and t.node(level[0])[8] == 0:       # index nodes
        below = []
        for i in level:
            for k, r in enumerate(t.split(i)):
                child = struct.unpack('>I', r[12:16])[0]
                parents[child] = i
                below.append(child)
        level = below
    removed, i = [], t.first
    while i:
        recs = t.split(i)
        keep = [r for r in recs if not drop(key(r))]
        if len(keep) != len(recs):
            if not keep:
                sys.exit(f'leaf {i} would become empty: not supported')
            removed += [(key(r), sum(struct.unpack('>II', r[12 + j * 8:20 + j * 8])[1] for j in range(8)))
                        for r in recs if drop(key(r))]
            old, new = recs[0][:12], keep[0][:12]
            t.join(i, keep)
            child = i
            while old != new and child in parents:      # keep the index key equal to the first key below it
                up = parents[child]
                rows = t.split(up)
                at = next(k for k, r in enumerate(rows) if struct.unpack('>I', r[12:16])[0] == child)
                if rows[at][:12] != old:
                    sys.exit(f'index node {up} does not match leaf {i}')
                rows[at] = new + rows[at][12:]
                t.join(up, rows)
                if at:
                    break
                child = up
        i = struct.unpack('>I', t.node(i)[:4])[0]
    if removed:
        t.records -= len(removed)
        struct.pack_into('>I', t.node(0), 20, t.records)
        t.dirty.add(0)
    return removed


def find_record(v, ext, cnid, parent, name):
    """byte offset inside the catalog fork of the file record (parent, name)"""
    i = v.root_node
    target = name.encode('utf-16-be')
    while True:
        kind, cnt, offs, d = v.node(i)
        best = None
        for k in range(cnt):
            kl, p, n = v.key(d, offs[k])
            c = (p > parent) - (p < parent) or v.cmp(n.encode('utf-16-be'), target)
            if kind == 0xff and c == 0:
                at = offs[k] + 2 + kl
                if struct.unpack('>h', d[at:at + 2])[0] != 2 or struct.unpack('>I', d[at + 8:at + 12])[0] != cnid:
                    sys.exit(f'{name}: unexpected catalog record')
                return i * v.node_size + at
            if kind != 0xff and c <= 0:
                best = struct.unpack('>I', d[offs[k] + 2 + kl:offs[k] + 6 + kl])[0]
        if kind == 0xff or best is None:
            sys.exit(f'{name}: not found in the catalog')
        i = best


def to_volume(v, ext, off, data):
    """[(volume byte offset, piece)] for a range of a fork"""
    out, pos = [], 0
    for s, c in ext:
        ln = c * v.bs
        if data and off < pos + ln:
            n = min(len(data), pos + ln - off)
            out.append((s * v.bs + off - pos, data[:n]))
            off, data = off + n, data[n:]
        pos += ln
    if data:
        sys.exit('range is outside the fork')
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('adb', nargs='?')
    ap.add_argument('--image')
    ap.add_argument('--empty', action='append', default=[])
    ap.add_argument('--save', default=os.path.join('build', 'hfs-purge'))
    ap.add_argument('--write', action='store_true')
    a = ap.parse_args()
    if bool(a.adb) == bool(a.image):
        ap.error('give ADB_EXE or --image')
    scan, stale = load('a71-hfs-scan'), load('a71-hfs-stale-extents')
    v = scan.open_volume(['--image', a.image] if a.image else [a.adb])
    if not v.attrs & 0x100 or v.attrs & 0x2000:
        sys.exit(f'volume attributes 0x{v.attrs:08x}: must be unmounted and without a journal')
    cat_ext = scan.catalog_extents(v)
    cat, folders = stale.files(v, scan)
    t = Tree(v)
    edits, empty = [], set()
    for path in a.empty:
        info = v.info(path)
        if not info or info['type'] != 'file':
            sys.exit(f'{path}: not a file')
        hits = [c for c, (p, n, _) in cat.items() if n == path.rsplit('/', 1)[1]
                and (p == 2 or folders.get(p, (0, ''))[1] == path.rsplit('/', 2)[1])]
        rec = v.resolve(path)
        cnid = struct.unpack('>I', rec[8:12])[0]
        if cnid not in hits:
            sys.exit(f'{path}: catalog lookup and scan disagree')
        empty.add(cnid)
        at = find_record(v, cat_ext, cnid, cat[cnid][0], cat[cnid][1])
        fork = bytearray(rec[88:168])
        fork[:8] = bytes(8)
        fork[12:] = bytes(68)
        edits += to_volume(v, cat_ext, at + 88, bytes(fork))
        print(f'empty the data fork of {path} (cnid {cnid}, {cat[cnid][2][0]} blocks)')

    def drop(k):
        cnid, fork, start = k
        if cnid < 16:
            return False
        if cnid not in cat or (cnid in empty and fork == 0):
            return True
        return start >= cat[cnid][2][fork]

    before = t.records
    removed = purge(t, drop)
    for (cnid, fork, start), blocks in removed:
        print(f'remove cnid {cnid} fork {fork} from file block {start}: {blocks} blocks'
              f'{"" if cnid in cat else " (deleted file)"}')
    print(f'{len(removed)} of {before} overflow records, {len(t.dirty)} nodes changed')
    for i in sorted(t.dirty):
        edits += to_volume(v, t.ext, i * t.ns, bytes(t.node(i)))

    blocks = {}     # volume block -> new content
    for off, data in edits:
        while data:
            b, o = divmod(off, v.bs)
            n = min(len(data), v.bs - o)
            cur = blocks.get(b) or bytearray(v.read(b * v.bs, v.bs))
            cur[o:o + n] = data[:n]
            blocks[b] = cur
            off, data = off + n, data[n:]
    print(f'{len(blocks)} blocks to write')
    if not a.write or not blocks:
        print('nothing written')
        return
    os.makedirs(a.save, exist_ok=True)
    for b in blocks:
        with open(os.path.join(a.save, f'block-{b}.orig'), 'xb') as f:
            f.write(v.read(b * v.bs, v.bs))
    bad = []
    if a.image:
        with open(a.image, 'r+b') as f:
            for b, d in blocks.items():
                f.seek(b * v.bs)
                f.write(d)
            for b, d in blocks.items():
                f.seek(b * v.bs)
                bad += [b] if f.read(v.bs) != d else []
    else:
        order = sorted(blocks)
        blob, script = os.path.join(a.save, 'new.bin'), os.path.join(a.save, 'write.sh')
        with open(blob, 'wb') as f:
            f.write(b''.join(bytes(blocks[b]) for b in order))
        lines = [f'dd if=/tmp/purge.bin of={TGT} bs={v.bs} skip={k} seek={b} count=1 conv=notrunc 2>/dev/null || exit 1'
                 for k, b in enumerate(order)]
        with open(script, 'w', newline='\n') as f:
            f.write('\n'.join(lines + ['sync', 'echo 3 > /proc/sys/vm/drop_caches', 'echo written']) + '\n')
        with open(blob, 'rb') as f:
            want = hashlib.sha256(f.read()).hexdigest()
        for src, dst in ((blob, '/tmp/purge.bin'), (script, '/tmp/purge.sh')):
            if subprocess.run([a.adb, 'push', src, dst], capture_output=True, creationflags=NW).returncode:
                sys.exit('adb push failed, nothing written')
        got = subprocess.run([a.adb, 'shell', 'sha256sum < /tmp/purge.bin'], capture_output=True, text=True,
                             creationflags=NW).stdout.split()
        if got[:1] != [want]:
            sys.exit('pushed file differs, nothing written')
        out = subprocess.run([a.adb, 'shell', 'sh /tmp/purge.sh; rm -f /tmp/purge.sh /tmp/purge.bin'],
                             capture_output=True, text=True, creationflags=NW).stdout
        if 'written' not in out:
            print('WRITE FAILED:', out[-300:])
        for b in order:
            r = subprocess.run([a.adb, 'exec-out', f'dd if={TGT} bs={v.bs} skip={b} count=1 2>/dev/null'],
                               capture_output=True, creationflags=NW).stdout
            bad += [b] if r != bytes(blocks[b]) else []
    print(f'VERIFY {"FAILED at blocks " + str(bad) if bad else "OK"}: {len(blocks)} blocks, originals in {a.save}')
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
