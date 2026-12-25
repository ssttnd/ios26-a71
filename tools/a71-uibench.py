#!/usr/bin/env python3
"""Repeatable UI speed test: swipes over SSH, results from the counters in the USB log.

  python -X utf8 tools/a71-uibench.py USBLOG LABEL [ROUNDS]

The phone must be on the first home page, unlocked, with the USB logger running into USBLOG. One round is a swipe
to the next page, a swipe back and Home. Prints the log's own counters for that time: frames, swaps per second of the
windows with movement, frame latency and encode time of backboardd, GPU load, slow fences. Take a screenshot before and
after: the numbers count only when both show the first home page. The first run after a boot also compiles shaders.
"""
import re
import subprocess
import sys
import time

TOUCH = '/usr/local/bin/sweettouch'
ROUND = (f'{TOUCH} swipe 330 500 40 500 180; sleep 1; {TOUCH} swipe 40 500 330 500 180; sleep 1; '
         f'{TOUCH} home; sleep 1; ')


def median(values):
    values = sorted(values)
    return values[len(values) // 2] if values else float('nan')


def main():
    log, label = sys.argv[1], sys.argv[2]
    rounds = int(sys.argv[3]) if len(sys.argv) > 3 else 8
    with open(log, 'rb') as f:
        f.seek(0, 2)
        begin = f.tell()
        started = time.time()
        rc = subprocess.run([sys.executable, '-X', 'utf8', 'tools/a71-ssh.py', 'run',
                             f'i=0; while [ $i -lt {rounds} ]; do {ROUND} i=$((i+1)); done'],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode
        took = time.time() - started
        time.sleep(3)
        f.seek(begin)
        text = f.read().decode('utf-8', 'replace')

    swaps = [float(x) for x in re.findall(r'swaps_s=([\d.]+)', text)]
    active = [x for x in swaps if x >= 5]
    latency = [(int(n), int(a), int(m)) for n, a, m in re.findall(
        r'backboardd\| SweetNativeMetal: async completion window_ms=\d+ completed=(\d+) latency_avg_us=(\d+) latency_max_us=(\d+)', text)]
    front = [(int(c), int(d), int(e)) for c, d, e in re.findall(
        r'backboardd\| SweetNativeMetal: frontend window_ms=\d+ commands=(\d+) draws=(\d+) encode_us=(\d+)', text)]
    frames = sum(n for n, _, _ in latency)
    commands = sum(c for c, _, _ in front)
    busy = [int(b) for b, s in re.findall(r'gpu_busy_pct=(\d+) samples=(\d+)', text) if int(s)]
    slow = [int(x) for x in re.findall(r'slow fence \d+ done after (\d+) us', text)]
    print(f'{label}: rc {rc}, {rounds} rounds in {took:.0f} s, {len(text) // 1024} KiB of log')
    print(f'  swaps/s: windows {len(swaps)}, active {len(active)}, median {median(active):.1f}, max {max(swaps, default=0):.1f}')
    if frames:
        print(f'  frame latency: {sum(n * a for n, a, _ in latency) / frames / 1000:.2f} ms average over {frames}, '
              f'max {max(m for _, _, m in latency) / 1000:.1f} ms')
    if commands:
        print(f'  encode: {sum(e for _, _, e in front) / commands / 1000:.2f} ms per command, '
              f'{sum(d for _, d, _ in front) / commands:.0f} draws per command')
    print(f'  gpu busy: {busy}; slow fences: {len(slow)}, longest {max(slow, default=0) / 1000:.0f} ms')
    faults = re.findall(r'.*(?:SMMU.*fault|GPU (?:hang|fault)|submit failed|HFSINC|CRASH (?:backboardd|SpringBoard)).*', text)
    print(f'  faults: {len(faults)}', *[x[:160] for x in faults[:3]], sep=' ')


if __name__ == '__main__':
    main()
