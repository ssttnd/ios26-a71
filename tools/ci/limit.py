#!/usr/bin/env python3
"""Run a command with a time limit and retries; macOS runners have no `timeout`.

  limit.py SECONDS ATTEMPTS COMMAND [ARG...]

On a timeout the whole process group is killed, so children cannot keep the step open.
"""
import os
import signal
import subprocess
import sys


def main():
    seconds, attempts, command = float(sys.argv[1]), int(sys.argv[2]), sys.argv[3:]
    rc = 1
    for attempt in range(1, attempts + 1):
        process = subprocess.Popen(command, start_new_session=True)
        try:
            rc = process.wait(timeout=seconds)
        except subprocess.TimeoutExpired:
            os.killpg(process.pid, signal.SIGKILL)
            process.wait()
            rc = 124
        if rc == 0:
            return 0
        print(f'attempt {attempt}/{attempts}: rc {rc}: {" ".join(command)}', file=sys.stderr, flush=True)
    return rc


if __name__ == '__main__':
    sys.exit(main())
