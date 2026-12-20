#!/usr/bin/env python3
"""Materialise only the pinned analytic dependency closure in .lake/ack-family.
No vendored Lean proof text; pinned hashes apply before and after the 4.36 port.
"""
import argparse, hashlib, io, json, os, pathlib, tarfile, urllib.request
P = pathlib.Path
root = P(__file__).resolve().parent
lock = json.loads((root / 'family.lock.json').read_text())
rev = '6bf1b08eab72e637d0e0411800331673cb6b8caa'
if lock['commit'] != rev or len(lock['files']) != 38:
    raise SystemExit('Unexpected upstream revision or module count')

def check(data, expected, where):
    if hashlib.sha256(data).hexdigest() != expected:
        raise SystemExit('Hash mismatch: ' + where)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--archive', type=P, help='existing codeload .tar.gz at pinned commit')
    p.add_argument('--dest', type=P, default=root / '.lake/ack-family')
    args = p.parse_args()
    if args.archive:
        buf = args.archive.read_bytes()
    else:
        with urllib.request.urlopen('https://codeload.github.com/tenryu0731/bsd/tar.gz/'+rev,timeout=120) as r:
            buf = r.read(64*1024*1024)
    with tarfile.open(fileobj=io.BytesIO(buf),mode='r:gz') as t:
        for target, info in lock['files'].items():
            out = args.dest / target
            if not out.resolve().is_relative_to(args.dest.resolve()):
                raise SystemExit('Output outside generated directory')
            member = t.getmember('bsd-'+rev+'/'+info['src'])
            if not member.isfile() or member.size > 2**20:
                raise SystemExit('Invalid source archive member')
            raw = t.extractfile(member).read()
            check(raw, info['sha256'], info['src'])
            lines = raw.decode().replace('exp_natCast_mul','exp_nat_mul').replace('exp_intCast_mul','exp_int_mul').splitlines(keepends=True)
            data = ''.join(x if isinstance(x,str) else ''.join(lines[x[0]-1:x[1]]) for x in info['lines']).encode()
            check(data, info['port_sha256'], target)
            out.parent.mkdir(parents=True,exist_ok=True)
            if not out.is_file() or out.read_bytes()!=data:
                out.write_bytes(data)
    print('PASS: 38 analytic dependency sources verified before and after the Lean 4.36 port.')

if __name__ == '__main__':
    main()
