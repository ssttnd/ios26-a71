#!/usr/bin/env python3
"""Inventory App Store services in a local HFS image and saved A71 console logs."""

import argparse
from collections import Counter
from pathlib import Path
import plistlib
import re
import struct

from hfsread import HFS


PROCESSES = (
    "AppStore", "appstored", "storekitd", "accountsd", "akd", "amsaccountsd",
    "itunesstored", "installd", "installcoordinationd", "fairplayd.H2",
    "fairplaydeviceidentityd", "adid", "mobileactivationd", "trustd",
    "nsurlsessiond", "securityd",
)
PROCESS_PATTERN = "|".join(re.escape(name) for name in PROCESSES)
EVENT = re.compile(r"^(exec|CRASH) (" + PROCESS_PATTERN + r")(?=\s|\[|$)")
JOB = re.compile(r"(?:^|[./])(?:" + PROCESS_PATTERN + r")(?=$|[.])",
                 re.IGNORECASE)
APP_INFO = "/Applications/AppStore.app/Info.plist"


def read_plist(image, path):
    info = image.info(path)
    if info and info["type"] == "file":
        return plistlib.loads(image.readfile(path))
    return {}


def binary_summary(image, path):
    info = image.info(path)
    if not info or info["type"] != "file":
        return "missing"
    if info["size"] >= 12 and info["ext"]:
        header = image.fork_read(info["ext"], 0, 12)
        if header[:4] == bytes.fromhex("cffaedfe"):
            cpu, subtype = struct.unpack_from("<II", header, 4)
            return f'{info["size"]} bytes, Mach-O 64 CPU {cpu:#x}, subtype {subtype:#x}'
    return f'{info["size"]} bytes, no thin Mach-O 64 header found'


def show_image(image):
    version = read_plist(image, "/System/Library/CoreServices/SystemVersion.plist")
    print(f'Image iOS {version.get("ProductVersion", "?")} ({version.get("ProductBuildVersion", "?")})')
    app = read_plist(image, APP_INFO)
    executable = app.get("CFBundleExecutable", "AppStore")
    print(f'App {app.get("CFBundleIdentifier", "?")}: '
          f'{binary_summary(image, "/Applications/AppStore.app/" + executable)}')
    launchd = read_plist(image, "/System/Library/xpc/launchd.plist")
    jobs = launchd.get("LaunchDaemons", {})
    print(f"Matching jobs in merged launchd plist ({len(jobs)} total jobs):")
    for key, job in sorted(jobs.items()):
        label = job.get("Label", key)
        arguments = job.get("ProgramArguments", [])
        program = job.get("Program") or (arguments[0] if arguments else "")
        if JOB.search(label) or JOB.search(program):
            binary = binary_summary(image, program) if program.startswith("/") else "path unresolved"
            print(f"  {label}: {program} ({binary})")


def show_log(path):
    counts = Counter()
    with path.open(encoding="utf-8", errors="replace") as log:
        for line in log:
            if match := EVENT.match(line.lstrip()):
                counts[match[2], match[1]] += 1
    print(f"{path.name}: console event counts, may span multiple boots")
    for process in PROCESSES:
        print(f"  {process}: exec={counts[process, 'exec']} crash={counts[process, 'CRASH']}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path, help="local HFS+/HFSX root image")
    parser.add_argument("logs", nargs="*", type=Path, help="saved text console logs")
    args = parser.parse_args()
    image = HFS(args.image)
    with image.f:
        show_image(image)
    for path in args.logs:
        show_log(path)


if __name__ == "__main__":
    main()
