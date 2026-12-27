"""Take the modem's ARI service out of the merged launchd.plist: a71-launchd-noari.py IN OUT.

CommCenter (its non-cellular variant too) declares com.apple.commcenter.ari.rt.xpc, but without an Apple modem it never
answers there. locationd's ICE client registers on it with no time limit while it holds a silo, so locationd stood still
from the first seconds of every boot, and Weather, routined and everything else that asks for a location stood behind it.
Without the name the lookup fails and the client goes on ("Could not register ARI client").
"""
import plistlib
import sys

NAME = 'com.apple.commcenter.ari.rt.xpc'
raw = open(sys.argv[1], 'rb').read()
fmt = plistlib.FMT_BINARY if raw.startswith(b'bplist') else plistlib.FMT_XML
p = plistlib.loads(raw)
n = 0
for path, job in p['LaunchDaemons'].items():
    services = job.get('MachServices') if isinstance(job, dict) else None
    if services and NAME in services:
        del services[NAME]
        n += 1
        print('taken out of', path)
assert n == 1, n
out = plistlib.dumps(p, fmt=fmt, sort_keys=False)
old = plistlib.loads(raw)
assert len(old['LaunchDaemons']) == len(p['LaunchDaemons'])
open(sys.argv[2], 'wb').write(out)
print(len(raw), '->', len(out), 'bytes,', len(p['LaunchDaemons']), 'jobs')
