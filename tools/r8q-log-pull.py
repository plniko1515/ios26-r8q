#!/usr/bin/env python3
"""Pull the sweet console log from the tail of the darwin partition (TWRP).

Header at the first block of the last 4 MiB+4 KiB:
  "SWEETLOG" | u32 version | u32 ring size | u64 total | u64 seq
Usage: python r8q-log-pull.py ADB OUT.txt
"""
import struct, subprocess, sys
from pathlib import Path

DEV = '/dev/block/by-name/darwin'
BLOCK = 4096
RING = 4 << 20

def adb(tool, *args):
    p = subprocess.run([tool, *args], capture_output=True, text=True)
    if p.returncode:
        raise SystemExit(f'adb {" ".join(args)} failed: {p.stdout} {p.stderr}')
    return p.stdout

def main():
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    tool, out = sys.argv[1], Path(sys.argv[2])
    size = int(adb(tool, 'shell', f'blockdev --getsize64 {DEV}').strip())
    first = size // BLOCK - (1 + RING // BLOCK)
    print(f'{DEV}: {size} bytes, log at block {first}')
    adb(tool, 'shell', f'dd if={DEV} of=/tmp/r8qlog.bin bs={BLOCK} skip={first} '
                       f'count={1 + RING // BLOCK} 2>/dev/null')
    raw = out.with_suffix('.bin')
    adb(tool, 'pull', '/tmp/r8qlog.bin', str(raw))
    adb(tool, 'shell', 'rm -f /tmp/r8qlog.bin')
    data = raw.read_bytes()
    magic, version, ring_size, total, seq = struct.unpack_from('<8sIIQQ', data, 0)
    if magic != b'SWEETLOG' or version != 1 or ring_size != RING:
        raise SystemExit(f'no SWEETLOG header (magic {magic!r}); the log never flushed')
    ring = data[BLOCK:BLOCK+ring_size]
    if total <= ring_size:
        text = ring[:total]
    else:
        cut = total % ring_size
        text = ring[cut:] + ring[:cut]
    out.write_text(text.decode('utf-8', errors='replace'), encoding='utf-8')
    print(f'flush #{seq}: {total} bytes written, {len(text)} kept -> {out}')

if __name__ == '__main__':
    main()
