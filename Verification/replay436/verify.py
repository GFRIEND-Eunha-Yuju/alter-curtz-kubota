#!/usr/bin/env python3
"""Offline audit of four sanitized Lean 4.36 replay transcripts. No Lean invocation."""
import argparse, hashlib, io, json, re, sys, tarfile
from pathlib import Path

LEAN = '611c117bfaf7b7ae1cfcf246ce6fba31e8f509e9'
MATH = 'fc4f59e577feb1a4956671bc04ac18aaaf8cd842'
PORT = '6bf1b08eab72e637d0e0411800331673cb6b8caa'
ALLOW = ['propext', 'Classical.choice', 'Quot.sound']
OLEANS = {'Mathlib/'+s+'.olean' for s in ['Data/Nat/Squarefree', 'AlgebraicGeometry/EllipticCurve/LFunction', 'Analysis/SpecialFunctions/Gamma/Basic']}
AUX = set('lean-toolchain lakefile.toml lake-manifest.json audit.py check.sh family.lock.json build.py prepare.py'.split())
RUNS = ['run-'+x+'.log' for x in 'ABCD']
CACHE = 'Cache only: no readable Mathlib git HEAD; compare binary fingerprints.'
PRE = 'PASS: 38 analytic dependency sources verified before and after the Lean 4.36 port.'
CLOSURE = 'PASS: 51 source modules are in the transitive closure of ACK.'
END = ['PASS: 45 axiom reports, every dependency is in the standard allowlist.', 'Explicit theorem parameters are not axioms. See the signatures above.', 'CLEAN FAMILY BUILD AND AUDIT PASSED']
VERSION = 'Lean (version 4.36.0, x86_64-unknown-linux-gnu, commit '+LEAN+', Release)'

def require(ok, msg):
    if not ok:
        raise ValueError(msg)

def sha(data):
    return hashlib.sha256(data).hexdigest()

def parse(data):
    lines = data.decode('utf-8').splitlines()
    require(len(lines)==242 and lines[0]==PRE and lines[1]==VERSION and lines[-3:]==END, 'transcript structure, version or success markers')
    require(re.fullmatch('[0-9a-f]{64}', lines[2]), 'Lean binary digest')
    require(lines[3] in ('mathlib HEAD: '+MATH, CACHE), 'Mathlib revision')
    files = {}
    for line in lines[4:67]:
        match = re.fullmatch(r'([a-f0-9]{64})  ([A-Za-z0-9_./-]+)', line)
        require(match is not None, 'invalid fingerprint row')
        digest, name = match.groups()
        require(name not in files and not name.startswith('/') and '..' not in name, 'duplicate or invalid path')
        files[name] = digest
    require(lines[67]==CLOSURE, 'closure marker')
    sources = {k:v for k,v in files.items() if k.endswith('.lean')}
    require(len(sources)==52 and 'Audit.lean' in sources and set(files)-set(sources)==OLEANS|AUX, 'file inventory')
    family = {k:v for k,v in sources.items() if k.startswith(('BSDTrackA/', 'BsdB/'))}
    require(len(family)==38, 'ported source count')
    project = {k:v for k,v in files.items() if k not in family and k not in OLEANS}
    expected = {k[:-5].replace('/', '.') for k in sources if k!='Audit.lean'}
    require(len(expected)==51 and 'ACK' in expected and sorted(lines[68:119])==sorted('PASS '+k for k in expected), 'missing, extra or duplicate build pass')
    audit = lines[119:-3]
    ax = {}
    for line in audit:
        match = re.fullmatch(r"'([\w.]+)' depends on axioms: \[([^\]]+)\]", line)
        if match:
            name, values = match.groups()
            require(name not in ax, 'duplicate axiom report')
            ax[name] = values.split(', ')
            want = ALLOW if name!='ACK.residue_of_square' else ['propext','Quot.sound']
            require(ax[name]==want, 'unexpected axioms for '+name)
        else:
            require('axiom' not in line.lower() and 'sorry' not in line.lower(), 'unrecognized axiom statement')
    require(len(ax)==45 and {'ACK.residue_of_square','ACK.ack_from_universal','ACK.ack_from_rank','ACK.family_equation','ACK.central_zero'}<=set(ax), 'declaration inventory')
    printed = '\n'.join(audit)
    require('ACK.ack_from_universal\n  (bsd :\n    ∀ (E : WeierstrassCurve.Affine ℚ),' in printed and 'meromorphicOrderAt M 1 = ↑↑(Module.finrank ℤ E.Point))' in printed, 'explicit BSD input absent')
    require('ACK.family_equation : ACK.SignedEquation' in printed and 'ACK.central_zero {d : ℕ}' in printed, 'family signature absent')
    common = dict(lean_version='4.36.0', lean_commit=LEAN, lean_binary_sha256=lines[2], mathlib_pin=MATH,
                  olean_sha256={k:files[k] for k in OLEANS}, project_sha256=project, port_sha256=family,
                  port_commit=PORT, modules=sorted(expected), declaration_axioms=ax, allowlist=ALLOW,
                  printed_audit_sha256=sha((printed+'\n').encode()))
    return common, dict(sanitized_sha256=sha(data), mathlib_head=None if lines[3]==CACHE else MATH,
                        mathlib_evidence='cache-only' if lines[3]==CACHE else 'git-head-and-cache')

def compare(logs):
    require(set(logs)==set(RUNS), 'expected exactly four logs')
    runs = {}; first = None
    for name in RUNS:
        try:
            common, runs[name] = parse(logs[name])
        except ValueError as err:
            raise ValueError(name+': '+str(err)) from err
        if first is None: first = common
        require(common==first, name+': evidence differs from run A')
    require(sum(r['mathlib_head'] is None for r in runs.values())==1, 'Mathlib evidence distribution')
    return dict(schema='ack-replay-436/v1', scope='transcript comparison only', conditional=True,
                explicit_input='ACK.ack_from_universal: bsd (universal weak BSD rank formula)',
                counts=dict(runs=4,modules=51,local_module_sources=13,ported_sources=38,audit_sources=1,
                            project_support_files=8,olean_samples=3,declarations=45), runs=runs, common=first)

def check_project(common, project, archive=None):
    require({k:sha(v) for k,v in project.items()}==common['project_sha256'], 'project hashes or inventory differ')
    lock = json.loads(project['family.lock.json'])
    require(lock['commit']==PORT and lock['repository']=='tenryu0731/bsd', 'analytic dependency pin')
    require({k:v['port_sha256'] for k,v in lock['files'].items()}==common['port_sha256'], 'port hashes do not match lock')
    names = re.findall(r'^#print axioms\s+(\S+)\s*$',project['Audit.lean'].decode(),re.M)
    require(sorted(names)==sorted(common['declaration_axioms']), 'Audit.lean declaration list differs')
    packages = json.loads(project['lake-manifest.json'])['packages']
    require([p['rev'] for p in packages if p['name']=='mathlib']==[MATH], 'project Mathlib revision')
    require(project['lean-toolchain'].strip()==b'leanprover/lean4:v4.36.0','project toolchain')
    if archive is None: return
    # Independently reconstruct the frozen port in memory; extract nothing to disk.
    with tarfile.open(fileobj=io.BytesIO(archive), mode='r:gz') as tf:
        for target, record in lock['files'].items():
            member = tf.getmember('bsd-'+PORT+'/'+record['src'])
            require(member.isfile() and member.size<=2**20, 'unexpected archive member')
            raw = tf.extractfile(member).read()
            require(sha(raw)==record['sha256'], 'upstream hash: '+target)
            lines = raw.decode().replace('exp_natCast_mul','exp_nat_mul').replace('exp_intCast_mul','exp_int_mul').splitlines(True)
            port = ''.join(part if isinstance(part,str) else ''.join(lines[part[0]-1:part[1]]) for part in record['lines'])
            require(sha(port.encode())==common['port_sha256'][target], 'reconstructed hash: '+target)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project', type=Path, help='also hash the project files and check the family lock')
    parser.add_argument('--archive', type=Path, help='with --project, verify original and reconstructed analytic sources')
    args = parser.parse_args()
    if args.archive and not args.project: parser.error('--archive requires --project')
    base = Path(__file__).resolve().parent
    result = compare({f.name:f.read_bytes() for f in (base/'logs').glob('*.log')})
    require(result==json.loads((base/'manifest.json').read_text(encoding='utf8')), 'manifest or sanitized log mismatch')
    if args.project:
        p = args.project
        names = AUX|{'ACK.lean','Audit.lean'}|{f.relative_to(p).as_posix() for sub in ('ACK','Bridge') for f in (p/sub).glob('*.lean')}
        check_project(result['common'],{k:(p/k).read_bytes() for k in names},args.archive.read_bytes() if args.archive else None)
        print('PASS: 22 project files, 38 locked port hashes and audit declaration inventory.')
        if args.archive: print('PASS: 38 original and 38 reconstructed analytic sources.')
    print('PASS: 4 logs, 51 modules, 60 source/support hashes, 3 olean samples and 45 axiom reports per run.')
    print('Mathlib: 3 recorded HEADs, 1 cache-only. Conditional on BSD; no Lean process was run.')

if __name__=='__main__':
    try: main()
    except (ValueError, OSError, KeyError, tarfile.TarError) as exc: sys.exit('FAIL: '+str(exc))
