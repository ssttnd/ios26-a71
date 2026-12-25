#!/usr/bin/env python3
"""The A71 over Wi-Fi SSH (dropbear on the phone, root, project key only).

  a71-ssh.py run COMMAND...          run a shell command on the phone, exit with its status
  a71-ssh.py shot [OUT.png]          540x1200 screenshot (default build/shot.png)
  a71-ssh.py swipe X1 Y1 X2 Y2 ...   arguments go to /usr/local/bin/sweettouch
  a71-ssh.py host [ADDRESS]          show the phone's address, or set it

The address is kept in build/a71-ssh.host; when it does not answer, the PC's /24 networks are searched for a
dropbear banner on port 22. The key is research/ios26/a71-debug-key, host keys in build/a71-ssh.known (not in git).
"""
import concurrent.futures
import ipaddress
import os
import re
import socket
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KEY = os.path.join(ROOT, 'research', 'ios26', 'a71-debug-key')
HOSTF = os.path.join(ROOT, 'build', 'a71-ssh.host')
SHOT = '/private/var/tmp/a71-shot.png'
NW = 0x08000000 if os.name == 'nt' else 0


def is_phone(ip):
    try:
        with socket.create_connection((str(ip), 22), timeout=1.5) as s:
            s.settimeout(3)
            return str(ip) if b'dropbear' in s.recv(64) else None
    except OSError:
        return None


def find():
    try:
        saved = open(HOSTF).read().strip()
        if saved and (is_phone(saved) or is_phone(saved)):
            return saved
    except OSError:
        pass
    own = {i[4][0] for i in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET)}
    for net in {ipaddress.ip_network(a + '/24', strict=False) for a in own if a.startswith('192.168.')}:
        with concurrent.futures.ThreadPoolExecutor(64) as ex:
            for ip in ex.map(is_phone, net.hosts()):
                if ip:
                    save(ip)
                    return ip
    sys.exit('no phone with dropbear found: is iOS booted and on Wi-Fi?')


def save(ip):
    with open(HOSTF, 'w') as f:
        f.write(ip + '\n')


def ssh(ip, command, **kw):
    if 'capture_output' not in kw:      # without a window the child does not inherit our output by itself
        kw.update(stdout=sys.stdout, stderr=sys.stderr)
    # A lease can move to another address, so the host key is checked under one fixed name.
    return subprocess.run(['ssh', '-i', KEY, '-o', 'IdentitiesOnly=yes', '-o', 'BatchMode=yes', '-o', 'ConnectTimeout=8',
                           '-o', 'StrictHostKeyChecking=accept-new', '-o', 'HostKeyAlias=a71',
                           '-o', 'UserKnownHostsFile=build/a71-ssh.known', 'root@' + ip, command],
                          cwd=ROOT, creationflags=NW, **kw)


def main():
    args = sys.argv[1:]
    if not args or args[0] not in ('run', 'shot', 'swipe', 'host'):
        sys.exit(__doc__)
    if args[0] == 'host' and len(args) > 1:
        save(str(ipaddress.ip_address(args[1])))
    ip = find()
    if args[0] == 'host':
        print(ip)
    elif args[0] == 'run':
        sys.exit(ssh(ip, ' '.join(args[1:])).returncode)
    elif args[0] == 'swipe':
        if not all(re.fullmatch(r'\d+', a) for a in args[1:]):
            sys.exit('numbers only')
        sys.exit(ssh(ip, '/usr/local/bin/sweettouch swipe ' + ' '.join(args[1:])).returncode)
    else:
        out = args[1] if len(args) > 1 else os.path.join(ROOT, 'build', 'shot.png')
        r = ssh(ip, f'/usr/local/bin/sweetshot {SHOT} 2 >&2 && cat {SHOT}; rm -f {SHOT}', capture_output=True)
        if not r.stdout.startswith(b'\x89PNG') or not r.stdout.rstrip().endswith(b'IEND\xaeB`\x82'):
            sys.exit('screenshot failed: ' + r.stderr.decode(errors='replace')[-400:])
        with open(out, 'wb') as f:
            f.write(r.stdout)
        w, h = (int.from_bytes(r.stdout[i:i + 4], 'big') for i in (16, 20))
        print(f'{w}x{h} -> {out}')


if __name__ == '__main__':
    main()
