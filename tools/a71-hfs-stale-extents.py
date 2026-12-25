#!/usr/bin/env python3
"""List stale records of the extents overflow B-tree on the A71 iOS root (read only).

  a71-hfs-stale-extents.py ADB_EXE | --image IMAGE | --meta DIR

A record is stale when it starts at or past the fork's totalBlocks (the file was truncated but the record
stayed) or when its file no longer exists. fsck_hfs and a71-hfs-scan.py ignore both kinds. The first kind is
dangerous: once the file grows past the record's start, its blocks count again as the file's, although they
belong to other files by then. --meta reads a copy made by a71-hfs-metadata-backup.py.
"""
import importlib.util
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hfsread


def scan_module():
    spec = importlib.util.spec_from_file_location('a71_hfs_scan', os.path.join(HERE, 'a71-hfs-scan.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class MetaFile:
    """Seek/read over the extents of a metadata backup."""

    def __init__(self, folder):
        self.pos, self.parts = 0, []
        for fn in os.listdir(folder):
            if fn.endswith('.bin'):
                _, start, count = fn[:-4].rsplit('-', 2)
                with open(os.path.join(folder, fn), 'rb') as f:
                    self.parts.append((int(start) * 4096, int(count) * 4096, f.read()))

    def seek(self, off):
        self.pos = off

    def read(self, n):
        for start, size, data in self.parts:
            if start <= self.pos and self.pos + n <= start + size:
                out = data[self.pos - start:self.pos - start + n]
                self.pos += n
                return out
        sys.exit(f'byte {self.pos}+{n} is not in the backup')


class MetaHFS(hfsread.HFS):
    def __init__(self, folder):
        self.f = MetaFile(folder)
        self._init()


def open_volume(argv, scan):
    return MetaHFS(argv[1]) if argv[0] == '--meta' else scan.open_volume(argv)


def files(v, scan):
    """{cnid: (parent, name, {0: data blocks, 255: rsrc blocks})}, {folder cnid: (parent, name)}"""
    ext = scan.catalog_extents(v)
    hdr = v.fork_read(ext, 0, 512)
    node, ns = struct.unpack('>I', hdr[24:28])[0], v.node_size
    out, folders = {}, {}
    while node:
        d = v.fork_read(ext, node * ns, ns)
        for k in range(struct.unpack('>H', d[10:12])[0]):
            o = struct.unpack('>H', d[ns - 2 * (k + 1):ns - 2 * k])[0]
            kl, parent, name = v.key(d, o)
            rec = d[o + 2 + kl:o + 2 + kl + 248]
            kind, cnid = struct.unpack('>h', rec[:2])[0], struct.unpack('>I', rec[8:12])[0]
            if kind == 1:
                folders[cnid] = (parent, name)
            elif kind == 2:
                out[cnid] = (parent, name, {0: struct.unpack('>I', rec[100:104])[0],
                                            255: struct.unpack('>I', rec[180:184])[0]})
        node = struct.unpack('>I', d[:4])[0]
    return out, folders


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    scan = scan_module()
    v = open_volume(sys.argv[1:], scan)
    over = scan.overflow_blocks(v)
    cat, folders = files(v, scan)

    def path(parent, name):
        parts = [name]
        while parent in folders and parent != 2 and len(parts) < 60:
            parent, n = folders[parent]
            parts.append(n)
        return '/' + '/'.join(reversed(parts))

    total = sum(len(r) for r in over.values())
    past = orphans = 0
    for (fork, cnid), recs in sorted(over.items(), key=lambda x: x[0][1]):
        if cnid < 16:
            continue
        if cnid not in cat:
            orphans += len(recs)
            continue
        parent, name, blocks = cat[cnid]
        bad = [(fs, sum(c for _, c in p)) for fs, p in recs if fs >= blocks[fork]]
        if bad:
            past += len(bad)
            print(f'{path(parent, name)}\tcnid={cnid}\tfork={fork}\tblocks={blocks[fork]}\t'
                  f'{len(bad)} stale records from file block {bad[0][0]}, {sum(c for _, c in bad)} blocks')
    print(f'{total} overflow records: {past} past the end of a live file, {orphans} of deleted files')


if __name__ == '__main__':
    main()
