#!/usr/bin/env python3
"""Copy stdin to a log with elapsed times, and print how long each build stage took.

  some-build 2>&1 | stamp.py LOG

A stage is a line with the arrow that build.sh prints ("=> Building dtrace"). "Applying patch" lines are
logged but do not count as stages.
"""
import re
import sys
import time

ARROW = '\u21d2'
COLOR = re.compile(r'(\x1b|\\x1b)\[[0-9;]*m')


def main():
    start = time.monotonic()
    stage, since = 'start', 0.0
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

    def close(now):
        print(f'{since:7.0f} s  +{now - since:5.0f} s  {stage}', flush=True)

    with open(sys.argv[1], 'w', encoding='utf-8', newline='\n') as log:
        for raw in sys.stdin.buffer:
            line = raw.decode('utf-8', 'replace').rstrip('\r\n')
            now = time.monotonic() - start
            log.write(f'[{now:7.1f}] {line}\n')
            if ARROW in line:
                name = COLOR.sub('', line).split(ARROW, 1)[1].strip()
                if not name.startswith('Applying patch'):
                    close(now)
                    stage, since = name, now
    close(time.monotonic() - start)


if __name__ == '__main__':
    main()
