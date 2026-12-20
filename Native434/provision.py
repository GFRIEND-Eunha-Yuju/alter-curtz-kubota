#!/usr/bin/env python3
"""Provision a fresh Native434 Linux replay from local inputs. No downloads or builds."""
import argparse
import csv
import gzip
import hashlib
import io
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tarfile
import tempfile

NATIVE = Path(__file__).resolve().parent
OAI = '25d68c071b4859f800ddbe07a3d51f37830104d2'
LEAN = '5045d0056413266e57c625dcd7c365b10e377c52'
MATH = 'd13f23b723b8a846827a245b89c10fc7d3f11612'
TEN = '6bf1b08eab72e637d0e0411800331673cb6b8caa'
COUNT, TOTAL = 14694, 80121115
# SHA-256 of the sorted JSON map from Mathlib .lean paths to pinned Git blob IDs.
MATH_SOURCES = 'b4e6ee5d7eda8ea6c6194f8cdf6ba969fda97ab1b7e833a40836f04c5ccc7372'
PINS = {
    'closure.tsv': '33692cc47b4ef3cfa446d549def04449e7f19a811dc7bc4d018db99ed4451ed5',
    'imports.tsv': 'd651067683ec30e6eb64969552d5fcfeb9cf9edcf575f4dfc5cdd489c58d0330',
    'Native/Adapter.lean': '70c9c322caa96d5a19a4318578be03f3bea033196053c3263092d52be7137d4d',
    'Native/Proof.lean': '8ab22f2ea4ab7021a06156623f08c542d63e633114db4c9225dfb3239c761115',
    'FinalAudit.lean': '7a93f1ccc36271221a4f695a059b124a2f72791de4539a14d3dc399b5e51d7bf',
    'Independent/Statement.lean': '33dbe0c9fd5146194939319340342b8c0fcb79a99b28012155daa351a6c3187d',
    'Independent/Check.lean': 'd49983c028a4dce4e456b7440d94d7ab8ffb90dbe89eafeff2eac607ad30c13a',
    'independent.sh': '83daf8de29d5074758dd04a5198151d0aca755fee02a1a82b4f8b181a1820234',
}
DRIVERS = ('downstream.sh', 'setup434.sh', 'upstream.py', 'finalize.sh',
           'check_final.py', 'verify_build.py')
# SHA-256 over the sorted JSON map of the 22 project paths to their SHA-256 digests.
PROJECT = '542dd954df02152d449bfd26b5872b804593c3de135069f5d5b139453a447472'
FILES = ('ACK.lean Audit.lean lean-toolchain lakefile.toml lake-manifest.json '
         'audit.py check.sh family.lock.json build.py prepare.py '
         'ACK/Analytic.lean ACK/Counts.lean ACK/Criterion.lean ACK/Curve.lean '
         'ACK/Examples.lean ACK/Functional.lean ACK/Main.lean ACK/Parity.lean '
         'ACK/Reduction.lean ACK/Triangle.lean Bridge/Family.lean Bridge/Normalization.lean').split()


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read(root, name):
    path = root / name
    require(path.is_file() and not path.is_symlink() and path.resolve().is_relative_to(root),
            'missing or unsafe input: ' + str(name))
    return path.read_bytes()


def checkout(root, expected):
    require((root / '.git').exists(), 'expected Git checkout at ' + str(root))
    # No partial-clone fetches, object replacement or inherited GIT_DIR overrides.
    env = dict(PATH=os.environ['PATH'], GIT_ALLOW_PROTOCOL='', GIT_NO_LAZY_FETCH='1',
               GIT_NO_REPLACE_OBJECTS='1', GIT_OPTIONAL_LOCKS='0', GIT_CONFIG_NOSYSTEM='1',
               GIT_CONFIG_GLOBAL=os.devnull, GIT_TERMINAL_PROMPT='0')
    head = subprocess.check_output(['git', '-C', str(root), 'rev-parse', '--verify', 'HEAD^{commit}'],
                                   env=env, text=True, timeout=30).strip()
    require(head == expected, 'expected Git HEAD ' + expected + ', found ' + head)


def source_table(data):
    files = {}
    for row in csv.DictReader(io.StringIO(data.decode('utf-8')), delimiter='\t'):
        module = row['module']
        require(re.fullmatch(r'OAI(?:\.[A-Za-z_0-9]+)+', module), 'invalid module: ' + module)
        name = module.replace('.', '/') + '.lean'
        require(name not in files and re.fullmatch('[0-9a-f]{40}', row['git_blob']),
                'duplicate module or bad blob: ' + module)
        files[name] = (int(row['bytes']), row['git_blob'])
    require('OAI/NumberTheory/BSD/WeakBSD.lean' in files and len(files) == COUNT
            and sum(size for size, _ in files.values()) == TOTAL, 'wrong closure inventory')
    return files


def git_blob(data):
    header = b'blob ' + str(len(data)).encode('ascii') + b'\0'
    return hashlib.sha1(header + data).hexdigest()


def check_snapshots(oai, mathlib):
    # Only for exported trees. Never hide a mismatched Git HEAD behind this option.
    for root in (oai, mathlib):
        require(not os.path.lexists(root / '.git'), 'snapshot mode requires two non-Git exports')
    for root, prefix, digest in (
        (oai, 'lean/', 'b0848e3682e0e50761a717d4ea92a40321db8d695a22d3790b3e8b8b13814168'),
        (mathlib, '', '8f67b2cf24143ac091cdb425e886c2164b2fc2d6fbccd6db9454b697f9541a67'),
    ):
        require(sha(read(root, prefix + 'lake-manifest.json')) == digest and
                sha(read(root, prefix + 'lean-toolchain')) ==
                'd5edba4e4b8faad9c1baeadb265716d20d03be4d1a2647dc5e35b0c0325bea7b',
                'snapshot metadata mismatch: ' + str(root))
    blobs = {}
    for directory, dirs, files in os.walk(mathlib):
        if Path(directory) == mathlib and '.lake' in dirs:
            dirs.remove('.lake')  # caches and third-party packages are not Mathlib sources
        for filename in files:
            if filename.endswith('.lean'):
                name = (Path(directory) / filename).relative_to(mathlib).as_posix()
                blobs[name] = git_blob(read(mathlib, name))
    require(len(blobs) == 9112 and sha(json.dumps(blobs, sort_keys=True).encode()) == MATH_SOURCES,
            'Mathlib snapshot does not match the pinned .lean tree')
    # The OAI closure is checked file by file in extract(), in both modes.


def extract(oai, dest, table):
    dest.mkdir()
    for name, (size, blob) in table.items():
        data = read(oai, 'lean/' + name)
        require(len(data) == size and git_blob(data) == blob,
                'Git blob or length mismatch: ' + name)
        target = dest / name
        target.parent.mkdir(exist_ok=True, parents=True)
        with target.open('xb') as stream:
            stream.write(data)


def project_files(root):
    data = {name: read(root, name) for name in FILES}
    digests = {name: sha(raw) for name, raw in data.items()}
    require(sha(json.dumps(digests, sort_keys=True).encode()) == PROJECT,
            'the 22 Lean project inputs differ from the pinned edition')
    return data


def analytic_files(lock, archive, repo):
    require(lock['commit'] == TEN and lock['repository'] == 'tenryu0731/bsd'
            and len(lock['files']) == 38, 'unexpected analytic lock')
    prefix = 'bsd-' + TEN + '/'
    wanted = {prefix + info['src']: info for info in lock['files'].values()}
    require(len(wanted) == 38, 'duplicate analytic input')
    if repo:
        checkout(repo, TEN)
        data = {name: read(repo, info['src']) for name, info in wanted.items()}
    else:
        data = {}
        with tarfile.open(archive, mode='r|gz') as stream:
            for member in stream:
                if member.name not in wanted:
                    continue
                require(member.name not in data and member.isfile() and 0 < member.size <= 2**20,
                        'duplicate or invalid archive member: ' + member.name)
                data[member.name] = stream.extractfile(member).read()
        require(data.keys() == wanted.keys(), 'incomplete or incorrectly rooted analytic archive')
    for name, raw in data.items():
        info = wanted[name]
        require(sha(raw) == info['sha256'], 'analytic source mismatch: ' + name)
        lines = raw.decode('utf-8').replace('exp_natCast_mul', 'exp_nat_mul').replace(
            'exp_intCast_mul', 'exp_int_mul').splitlines(keepends=True)
        port = ''.join(x if isinstance(x, str) else ''.join(lines[x[0]-1:x[1]]) for x in info['lines'])
        require(sha(port.encode()) == info['port_sha256'], 'analytic port mismatch: ' + name)
    return data


def pack(path, files):
    # Never include workstation paths, user identities, caches, or unlisted files.
    with path.open('xb') as out, gzip.GzipFile(filename='', mode='wb', fileobj=out, mtime=0) as gz:
        with tarfile.open(fileobj=gz, mode='w|') as tar:
            for name, data in sorted(files.items()):
                entry = tarfile.TarInfo(name)
                entry.size = len(data)
                entry.mode = 0o755 if name.endswith('.sh') else 0o644
                tar.addfile(entry, io.BytesIO(data))


def provision(args):
    dest = args.dest.absolute()
    require(dest.parent.is_dir() and not os.path.lexists(dest), 'destination must be new; parent must exist')
    dest = dest.parent.resolve() / dest.name
    require(not any(c in str(dest) for c in ':\r\n'), 'invalid replay path for LEAN_PATH')
    for name in ('oai', 'mathlib', 'toolchain', 'ten_checkout'):
        if getattr(args, name):
            setattr(args, name, getattr(args, name).resolve(strict=True))
    roots = [args.oai, args.toolchain, args.mathlib, NATIVE.parent / 'Lean', NATIVE]
    if args.ten_checkout:
        roots.append(args.ten_checkout)
    require(not any(dest.is_relative_to(p) for p in roots), 'use a separate destination outside the inputs')
    native = {name: read(NATIVE, name) for name in (*DRIVERS, *PINS)}
    for name, digest in PINS.items():
        require(sha(native[name]) == digest, 'pinned native file mismatch: ' + name)
    table = source_table(native['closure.tsv'])
    project = project_files(NATIVE.parent / 'Lean')
    if args.source_snapshots:
        check_snapshots(args.oai, args.mathlib)
    else:
        checkout(args.oai, OAI)
        checkout(args.mathlib, MATH)
    require(read(args.oai, 'lean/lean-toolchain').strip() == b'leanprover/lean4:v4.34.1', 'OAI toolchain')
    packages = json.loads(read(args.oai, 'lean/lake-manifest.json'))['packages']
    require([x['rev'] for x in packages if x['name'] == 'mathlib'] == [MATH], 'OAI Mathlib pin')
    obj = args.mathlib / '.lake/build/lib/lean/Mathlib.olean'
    require(obj.is_file() and obj.stat().st_size > 0, 'missing built Mathlib.olean')
    require(any(p.is_dir() for p in (args.mathlib / '.lake/packages').glob('*/.lake/build/lib/lean')),
            'no built Mathlib dependencies')
    family = analytic_files(json.loads(project['family.lock.json']), args.ten_archive, args.ten_checkout)
    with tempfile.TemporaryDirectory(prefix='.native434-', dir=dest.parent) as tmp:
        stage = Path(tmp) / 'replay'
        stage.mkdir()
        (stage / 'tc').symlink_to(args.toolchain, target_is_directory=True)
        (stage / 'math').symlink_to(args.mathlib, target_is_directory=True)
        version = subprocess.check_output([stage / 'tc/bin/lean', '--version'], cwd=stage,
                  env=dict(PATH='/usr/bin:/bin', LEAN_SYSROOT=str(stage / 'tc'), HOME=tmp, TMPDIR=tmp),
                  text=True, timeout=30).strip()
        require('version 4.34.1,' in version and 'commit ' + LEAN in version, 'wrong Lean build: ' + version)
        for name, data in native.items():
            path = stage / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        pack(stage / 'v3.tgz', project)
        pack(stage / 'ten.tgz', family)
        extract(args.oai, stage / 'src', table)
        require(not os.path.lexists(dest), 'destination appeared during provisioning')
        stage.rename(dest)
    print('Prepared 14,694 checked OAI sources (80,121,115 bytes), 22 project files and 38 analytic inputs.')
    print('Staged Independent/{Statement,Check}.lean and independent.sh (SHA-256 checked).')
    print('Provisioning only. No Lean build, proof audit or independent check was run.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dest', required=True, type=Path, help='new isolated replay directory')
    parser.add_argument('--toolchain', required=True, type=Path, help='installed Lean root containing bin/lean')
    parser.add_argument('--mathlib', required=True, type=Path, help='built Mathlib root')
    parser.add_argument('--oai', required=True, type=Path, help='openai/math root containing lean/')
    parser.add_argument('--source-snapshots', action='store_true',
                        help='require pinned non-Git exports of both Mathlib and openai/math')
    ten = parser.add_mutually_exclusive_group(required=True)
    ten.add_argument('--ten-archive', type=Path, help='local pinned bsd codeload tar.gz')
    ten.add_argument('--ten-checkout', type=Path, help='local pinned tenryu0731/bsd Git root')
    args = parser.parse_args()
    if sys.version_info < (3, 9):
        parser.error('Python 3.9+ required')
    os.umask(0o077)
    try:
        provision(args)
    except (OSError, ValueError, KeyError, EOFError, tarfile.TarError, subprocess.SubprocessError) as exc:
        sys.exit('Provisioning failed: ' + str(exc))


if __name__ == '__main__':
    main()
