#!/usr/bin/env python3
"""Find which files of an original HFS+ image differ on the phone's volume (read only).

  a71-hfs-diffmap.py ADB_EXE IMAGE [--chunk-mib 4] [--prefix /System] [--out FILE]

Hashes every chunk of the volume on the phone (one adb shell loop) and in IMAGE, then maps the differing
chunks to the files of IMAGE whose extents touch them. Files are listed with the number of differing
blocks inside their own extents (compared block by block for the chunks that differ).
"""
import argparse
import concurrent.futures
import hashlib
import importlib.util
import os
import struct
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hfsread

TGT = '/dev/block/by-name/userdata'
NW = 0x08000000 if os.name == 'nt' else 0
WORKERS = 4


def load(name):
    spec = importlib.util.spec_from_file_location(
        name.replace('-', '_'), os.path.join(os.path.dirname(os.path.abspath(__file__)), name + '.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def image_hash(image, i, chunk):
    with open(image, 'rb') as f:
        f.seek(i * chunk)
        return hashlib.sha256(f.read(chunk)).hexdigest()


def adb_run(adb, *args):
    try:
        return subprocess.run([adb, *args], capture_output=True, text=True, timeout=30, creationflags=NW).stdout
    except subprocess.TimeoutExpired:
        return ''


def phone_hashes(adb, n, chunk):
    script = '\n'.join([
        'rm -f /tmp/a71-hash.*.out',
        f'for w in {" ".join(map(str, range(WORKERS)))}; do (',
        f'  i=$w; while [ $i -lt {n} ]; do',
        f'    echo "$i $(dd if={TGT} bs={chunk} skip=$i count=1 2>/dev/null | sha256sum)"; i=$((i+{WORKERS}))',
        '  done > /tmp/a71-hash.$w.out ) & done; wait', ''])
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, 'hash.sh')
        with open(path, 'w', newline='\n') as f:
            f.write(script)
        if subprocess.run([adb, 'push', path, '/tmp/a71-hash.sh'], capture_output=True, creationflags=NW).returncode:
            sys.exit('adb push failed')
    adb_run(adb, 'shell', 'setsid sh /tmp/a71-hash.sh </dev/null >/dev/null 2>&1 &')
    last, still = -1, time.time()
    while True:
        time.sleep(5)
        if adb_run(adb, 'get-state').strip() != 'recovery':
            adb_run(adb, 'reconnect', 'offline')
            count = last
        else:
            count = int((adb_run(adb, 'shell', 'cat /tmp/a71-hash.*.out | wc -l').split() or ['-1'])[0])
        if count != last:
            print(f'phone: {count} of {n}', flush=True)
            last, still = count, time.time()
        if count >= n:
            break
        if time.time() - still > 180:
            sys.exit(f'no progress on the phone for 3 minutes ({count} of {n})')
    out = {}
    for w in range(WORKERS):
        for line in adb_run(adb, 'shell', f'cat /tmp/a71-hash.{w}.out').splitlines():
            parts = line.split()
            if len(parts) >= 2 and len(parts[1]) == 64:
                out[int(parts[0])] = parts[1]
    adb_run(adb, 'shell', 'rm -f /tmp/a71-hash.*')
    if len(out) != n:
        sys.exit(f'read back {len(out)} of {n} chunk hashes')
    return out


def file_extents(v):
    """[(start, count, path)] for every data/rsrc fork extent in the image (incl. live overflow)."""
    scan = load('a71-hfs-scan')
    over = scan.overflow_blocks(v)
    ext = scan.catalog_extents(v)
    ns = v.node_size
    i = struct.unpack('>I', v.fork_read(ext, 0, 512)[14 + 10:14 + 14])[0]
    names, files = {}, []
    while i:
        d = v.fork_read(ext, i * ns, ns)
        for k in range(struct.unpack('>H', d[10:12])[0]):
            o = struct.unpack('>H', d[ns - 2 * (k + 1):ns - 2 * k])[0]
            kl, parent, name = v.key(d, o)
            rec = d[o + 2 + kl:o + 2 + kl + 248]
            rt = struct.unpack('>h', rec[:2])[0]
            if rt == 1:
                names[struct.unpack('>I', rec[8:12])[0]] = (parent, name)
            elif rt == 2:
                cnid = struct.unpack('>I', rec[8:12])[0]
                for ft, off in ((0, 88), (0xff, 168)):
                    total = struct.unpack('>I', rec[off + 12:off + 16])[0]
                    pairs = [(s, c) for s, c in v.fork_extents(rec[off:off + 80]) if c]
                    pairs += scan.live_overflow(over, ft, cnid, total)
                    files.append((parent, name, pairs))
        i = struct.unpack('>I', d[0:4])[0]

    def path(parent, name):
        parts, n = [name], 0
        while parent in names and parent != 2 and n < 80:
            parent, nm = names[parent]
            parts.append(nm)
            n += 1
        return '/' + '/'.join(reversed(parts))
    out = []
    for parent, name, pairs in files:
        p = path(parent, name)
        out.extend((s, c, p) for s, c in pairs)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('adb')
    ap.add_argument('image')
    ap.add_argument('--chunk-mib', type=int, default=4)
    ap.add_argument('--prefix', default='')
    ap.add_argument('--out')
    ap.add_argument('--chunks-from', help='reuse the "chunks" line of an earlier --out file instead of hashing')
    a = ap.parse_args()
    v = hfsread.HFS(a.image)
    size = v.total * v.bs
    chunk = a.chunk_mib << 20
    n = size // chunk
    print(f'volume {size} bytes, {n} chunks of {a.chunk_mib} MiB', flush=True)
    if a.chunks_from:
        first = open(a.chunks_from, encoding='utf-8').readline().split()
        report(v, a, chunk, [int(x) for x in first[1:]])
        return
    # Both sides at once. The phone hashes in the background into /tmp, so a dropped adb link
    # (TWRP goes "offline" now and then) costs nothing: reconnect and read the files again.
    with concurrent.futures.ThreadPoolExecutor(WORKERS + 1) as pool:
        remote = pool.submit(phone_hashes, a.adb, n, chunk)
        local = pool.map(lambda i: image_hash(a.image, i, chunk), range(n))
        mine = list(local)
        phone = remote.result()
    diff = [i for i in range(n) if mine[i] != phone[i]]
    print(f'{len(diff)} chunks differ', flush=True)
    report(v, a, chunk, diff)


def report(v, a, chunk, diff):
    bpc = chunk // v.bs
    dchunks = set(diff)
    hits = {}
    for s, c, p in file_extents(v):
        if a.prefix and not p.startswith(a.prefix):
            continue
        for ch in range(s // bpc, (s + c - 1) // bpc + 1):
            if ch in dchunks:
                hits.setdefault(p, []).append((s, c))
                break
    lines = [f'{p}' for p in sorted(hits)]
    print(f'{len(hits)} image files{" under " + a.prefix if a.prefix else ""} touch differing chunks')
    if a.out:
        with open(a.out, 'w', encoding='utf-8') as o:
            o.write('chunks ' + ' '.join(map(str, diff)) + '\n')
            o.write('\n'.join(lines) + '\n')
    for p in lines[:200]:
        print(p)


if __name__ == '__main__':
    main()
