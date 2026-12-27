#!/usr/bin/env python3
"""Make the /chosen "boot-logo" property (kernel 2172) from the owner's own iOS 26 root image.

  a71-boot-logo.py ROOT_IMAGE OUT.bin [PREVIEW.png]

Takes ProgressUI's apple-logo@2x~iphone.png (Apple's "CgBI" PNG: raw deflate, premultiplied BGRA), scales it to the
size backboardd shows it at (3x points on a 1125 px wide surface, 1080 px panel) and packs it as "SWLG", u16 width,
u16 height, then runs of 16 grey levels: level << 4 | count, count 15 meaning 15 + the next byte. It has to stay small:
with a device tree of more than 0x4c000 bytes iOS does not start (2026-12-28: every entitlement unreadable). The output holds Apple's artwork: keep it out of git (build/ is ignored).
"""
import os
import struct
import sys
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hfsread import HFS
from PIL import Image

PNG = "/System/Library/PrivateFrameworks/ProgressUI.framework/apple-logo@2x~iphone.png"
SCALE = 3 / 2 * 1080 / 1125


def paeth(a, b, c):
    p = a + b - c
    pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
    return a if pa <= pb and pa <= pc else b if pb <= pc else c


def decode(d):
    """Luminance over black of an 8-bit RGBA CgBI PNG."""
    at, z, w, h = 8, b"", 0, 0
    while at < len(d):
        n, kind = struct.unpack_from(">I4s", d, at)
        body = d[at + 8:at + 8 + n]
        if kind == b"IHDR":
            w, h, depth, color, _, _, lace = struct.unpack(">IIBBBBB", body)
            if (depth, color, lace) != (8, 6, 0):
                sys.exit("unexpected PNG format")
        elif kind == b"IDAT":
            z += body
        at += 12 + n
    raw, row = zlib.decompressobj(-15).decompress(z), w * 4
    prev, out = bytearray(row), bytearray()
    for y in range(h):
        f, line = raw[y * (row + 1)], bytearray(raw[y * (row + 1) + 1:(y + 1) * (row + 1)])
        for i in range(row):
            a = line[i - 4] if i >= 4 else 0
            b = prev[i]
            c = prev[i - 4] if i >= 4 else 0
            line[i] = (line[i] + (0, a, b, (a + b) // 2, paeth(a, b, c))[f]) & 255
        out += line[1::4]       # premultiplied green: what black shows through
        prev = line
    return Image.frombytes("L", (w, h), bytes(out))


def main():
    if len(sys.argv) not in (3, 4):
        sys.exit(__doc__)
    im = decode(HFS(sys.argv[1]).readfile(PNG))
    size = (round(im.width * SCALE), round(im.height * SCALE))
    im = im.resize(size, Image.LANCZOS)
    px, runs = bytes((v + 8) // 17 for v in im.tobytes()), bytearray()
    i = 0
    while i < len(px):
        n = 1
        while n < 15 + 255 and i + n < len(px) and px[i + n] == px[i]:
            n += 1
        runs += bytes((px[i] << 4 | n,)) if n < 15 else bytes((px[i] << 4 | 15, n - 15))
        i += n
    blob = b"SWLG" + struct.pack("<HH", *size) + bytes(runs)
    blob += bytes(-len(blob) % 4)
    with open(sys.argv[2], "wb") as f:
        f.write(blob)
    if len(sys.argv) == 4:
        im.save(sys.argv[3])
    print(size, len(blob), "bytes")


main()
