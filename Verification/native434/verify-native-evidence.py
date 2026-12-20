#!/usr/bin/env python3
"""Read-only, offline consistency check for the Native434 release receipts.

Run with python3 -I -B verify-native-evidence.py from any working directory.
No imports from the release, subprocesses, network calls or Lean invocation.
Only the files actually shipped here can be hashed. Recorded object digests,
compiler output and Git blob IDs are claims, not authenticated build inputs.
"""
import csv
import hashlib
import json
import math
import re
import sys
from collections import Counter, deque
from pathlib import Path

HERE = Path(__file__).resolve().parent
NATIVE = HERE.parent.parent / 'Native434'
ROOT = 'OAI.NumberTheory.BSD.WeakBSD'
COMMIT = '25d68c071b4859f800ddbe07a3d51f37830104d2'
LEAN = '5045d0056413266e57c625dcd7c365b10e377c52'
PINS = {
    'closure.tsv': '33692cc47b4ef3cfa446d549def04449e7f19a811dc7bc4d018db99ed4451ed5',
    'imports.tsv': 'd651067683ec30e6eb64969552d5fcfeb9cf9edcf575f4dfc5cdd489c58d0330',
    'Native/Adapter.lean': '70c9c322caa96d5a19a4318578be03f3bea033196053c3263092d52be7137d4d',
    'Native/Proof.lean': '8ab22f2ea4ab7021a06156623f08c542d63e633114db4c9225dfb3239c761115',
    'FinalAudit.lean': '7a93f1ccc36271221a4f695a059b124a2f72791de4539a14d3dc399b5e51d7bf',
    'check_final.py': '29b3a02037a4cc7f052ca2f06d9864a5de01a4834001c865526020c1d805f8f2',
}
NAMES = ('WeierstrassCurve.Affine.Rat.weakBSD', 'ACK.adapt_order',
         'ACK.rank_formula', 'ACK.central_zero', 'ACK.alter_curtz_kubota')
AXIOMS = {'propext', 'Classical.choice', 'Quot.sound'}
CONSUMERS = {
    '': 'ACK', 'Native': 'Adapter Proof', 'Bridge': 'Family Normalization',
    'ACK': 'Curve Triangle Counts Functional Parity Reduction Analytic Examples Criterion Main',
    'BsdB': ('Jacobsthal PointCount EightDvd LocalFactor Gauss LocalFactorTwo ResidueQ '
             'LocalFactorBad LocalFactorOne LFunctionCoeff SumSqUnique E1Coeff E36Coeff CNCoeff'),
    'BSDTrackA': ('CM32Gauss EigenTwist CM32Theta CM32Hecke TwistCRT CM32Product ThetaZMod '
                  'CM32Pos CM32FE FamilyDual CM64FE CM32Dirichlet CM32Coeff FamilySymm FamilyFE '
                  'CM64Coeff FamilyEvenTab FamilyL FamilyCoeff FamilyEven BSDFamily FamilyEvenL '
                  'FamilyEvenCoeff BSDFamilyEven'),
}


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def unique(pairs):
    obj = {}
    for key, value in pairs:
        require(key not in obj, 'duplicate JSON key: ' + key)
        obj[key] = value
    return obj


def read_json(name):
    data = json.loads((HERE / name).read_text(encoding='utf-8'), object_pairs_hook=unique)
    require(isinstance(data, dict), name + ': expected JSON object')
    return data


def graph():
    for name, pin in PINS.items():
        require(digest(NATIVE / name) == pin, 'pinned SHA-256: ' + name)
    with (NATIVE / 'closure.tsv').open(encoding='utf-8', newline='') as f:
        rows = list(csv.DictReader(f, delimiter='\t'))
    modules = {r['module']: r for r in rows}
    require(len(rows) == len(modules) == 14694 and ROOT in modules, 'closure module count')
    require(sum(int(r['bytes']) for r in rows) == 80121115, 'declared source bytes')
    deps = {m: set() for m in modules}
    external = Counter()
    with (NATIVE / 'imports.tsv').open(encoding='utf-8', newline='') as f:
        reader = csv.reader(f, delimiter='\t')
        require(next(reader, None) == ['from', 'to', 'type'], 'imports.tsv header')
        for a, b, kind in reader:
            require(a in modules, 'unknown importer: ' + a)
            if kind == 'OAI':
                require(b in modules and b not in deps[a], 'bad internal edge: ' + a + ' -> ' + b)
                deps[a].add(b)
            else:
                require(kind == 'external' and b.split('.')[0] in ('Lean', 'Std', 'Mathlib'),
                        'bad external import: ' + b)
                external[a] += 1
    require(sum(map(len, deps.values())) == 39775 and sum(external.values()) == 3126,
            'internal/external import counts')
    distance = {ROOT: 0}
    queue = deque([ROOT])
    while queue:
        a = queue.popleft()
        for b in deps[a]:
            if b not in distance:
                distance[b] = distance[a] + 1
                queue.append(b)
    require(len(distance) == len(modules), 'modules outside WeakBSD closure')
    for m, r in modules.items():
        height = 1 + max((int(modules[b]['height']) for b in deps[m]), default=-1)
        require((len(deps[m]), external[m], distance[m], height) ==
                tuple(int(r[k]) for k in ('internal', 'external', 'min_distance', 'height')),
                'closure row: ' + m)
    return set(modules)


def manifest(name, expected):
    path = HERE / name
    require(digest(path) == expected, name + ': SHA-256 mismatch')
    seen = set()
    with path.open(encoding='utf-8') as f:
        for i, line in enumerate(f, 1):
            match = re.fullmatch(r'([0-9a-f]{64})  ([^\x00-\x1f\\]+)\n', line)
            require(match, '%s:%d: malformed digest row' % (name, i))
            sha, rel = match.groups()
            require(rel not in seen and not {'', '.', '..'}.intersection(rel.split('/')),
                    name + ': duplicate or invalid path: ' + rel)
            seen.add(rel)
            yield rel, sha


def artifacts(v, modules):
    objects = {m.replace('.', '/') for m in modules}
    expected = {'consumer/out/' + (d + '/' if d else '') + m + '.olean'
                for d, names in CONSUMERS.items() for m in names.split()}
    consumer = {}
    counts = Counter()
    for rel, sha in manifest('built.sha256', v['manifest_sha256']):
        if rel in expected:
            consumer[rel] = sha
            counts['consumer.olean'] += 1
        else:
            base, _, suffix = rel.partition('.')
            require(base.startswith('proof/') and base[6:] in objects and
                    suffix in ('olean', 'olean.private', 'olean.server', 'ir', 'ir.sig'),
                    'unexpected build artifact: ' + rel)
            counts['.' + suffix] += 1
    require(counts['.olean'] == len(objects) and len(consumer) == len(expected) == 53,
            'incomplete proof or consumer object list')
    require(dict(counts) == v['artifacts'], 'verification.json artifact histogram')
    return consumer


def cache_check():
    c = read_json('cache.json')
    for name, expected in {
        'mathlib': 'd13f23b723b8a846827a245b89c10fc7d3f11612',
        'source_tree_lean_blobs': 9112, 'cache_olean_files_matches': 8908,
        'source_archive_sha256': 'a8c019444a1edd6091d8416e492e218a311db340dafbea96c61c6dc358c28f05',
        'linux_archive_sha256': '47bf4bbd78f70c2e9670598ab7124d92b6efb7330ff33e5fbb4030f6fd72e4e4',
    }.items():
        require(c[name] == expected, 'cache.json: ' + name)
    require(re.fullmatch('[0-9a-f]{64}', c['lean_sha256']), 'cache.json: Lean digest format')
    files = set()
    for rel, _ in manifest('cache.sha256', c['cache_manifest_sha256']):
        require(rel.startswith('math/') and rel.endswith('.olean'), 'bad cache path: ' + rel)
        files.add(rel)
    require(len(files) == 8908 and 'math/.lake/build/lib/lean/Mathlib.olean' in files,
            'cache object count or missing Mathlib.olean')


def receipts(v, modules):
    # Match verify_build.py: retain failed retries, but require every last attempt to pass.
    last, failures, elapsed, attempts = {}, [], 0.0, 0
    with (HERE / 'times.tsv').open(encoding='utf-8') as f:
        for attempts, line in enumerate(f, 1):
            m, duration, rc, ok = line.rstrip('\r\n').split('\t')
            t = float(duration)
            require(m in modules and math.isfinite(t) and t >= 0 and re.fullmatch('-?[0-9]+', rc)
                    and ok in ('0', '1') and (ok != '1' or rc == '0'),
                    'times.tsv: bad receipt at line ' + str(attempts))
            last[m] = (rc, ok)
            elapsed += t
            if (rc, ok) != ('0', '1'):
                failures.append([m, rc])
    require(set(last) == modules and set(last.values()) == {('0', '1')}, 'missing or failed final receipts')
    require(attempts == v['attempts'] and failures == v['previous_failed_attempts'], 'attempt history')
    require(round(elapsed, 3) == v['total_module_elapsed_seconds_not_cpu_time'], 'elapsed time sum')
    diag = v['nonempty_compiler_logs']
    require(isinstance(diag, list) and diag == sorted(set(diag)) and set(diag) <= modules,
            'invalid compiler-log module list')


def final_check(v, consumer):
    # Independently parse the check_final.py format; do not execute code from the bundle.
    path = HERE / 'final-audit.log'
    raw = path.read_text(encoding='utf-8')
    log = (HERE / 'finalize.log').read_text(encoding='utf-8')
    require((HERE / 'finalize.exit').read_text(encoding='utf-8').strip() == '0', 'finalize.exit')
    require(not re.search(r'\bsorry(?:Ax)?\b|\b(?:error|warning)(?:\([^)]*\))?:|\bpanic\b',
                          raw + '\n' + log, re.I), 'diagnostic or placeholder in final logs')
    lines = log.splitlines()
    require(lines and lines[-1] == 'PASS: Lean checked the expanded target and all five axiom lists.',
            'missing terminal success marker')
    require(sum('Lean (version 4.34.1,' in s and 'commit ' + LEAN in s for s in lines) == 1,
            'Lean version/commit in finalize.log')
    for name in PINS:
        if name != 'check_final.py':
            label = ('consumer/' if name.endswith('.lean') else '') + name + ': OK'
            require(lines.count(label) == 1, 'missing or duplicate source receipt: ' + label)
    for m in ('Adapter', 'Proof'):
        rel = 'out/Native/' + m + '.olean'
        rows = [s for s in lines if s.endswith('  ' + rel)]
        require(rows == [consumer['consumer/' + rel] + '  ' + rel], 'object digest: ' + rel)
    require(raw.strip() and log.count(raw.strip()) == 1, 'audit transcript differs from finalize.log')
    pattern = r"^'([^'\n]+)' depends on axioms:\s*\[([^\]]*)\][ \t]*$"
    matches = list(re.finditer(pattern, raw, re.M))
    require([x[1] for x in matches] == list(NAMES), 'missing, unexpected or duplicate axiom reports')
    pos, reports = matches[0].start(), {}
    for match in matches:
        require(not raw[pos:match.start()].strip(), 'unexpected text between axiom reports')
        name, names = match.groups()
        ax = [s.strip() for s in names.split(',')]
        require(len(ax) == 3 and set(ax) == AXIOMS, 'axioms: ' + name)
        reports[name] = ax
        pos = match.end()
    require(not raw[pos:].strip(), 'unexpected trailing audit output')
    signatures = ' '.join(raw[:matches[0].start()].split())
    require(signatures == 'WeierstrassCurve.Affine.Rat.weakBSD : ∀ (E : WeierstrassCurve.Affine ℚ) [WeierstrassCurve.IsElliptic E], WeierstrassCurve.Affine.NumberField.WeakBSD E ACK.rank_formula : ACK.UniversalRankFormula ACK.alter_curtz_kubota : ∀ (n : ℕ), n % 8 = 5 ∨ n % 8 = 6 ∨ n % 8 = 7 → ∃ a b c, 0 < a ∧ 0 < b ∧ 0 < c ∧ a ^ 2 + b ^ 2 = c ^ 2 ∧ a * b / 2 = ↑n', 'unexpected three native signatures')
    result = {'audit_sha256': digest(path), 'axioms': reports}
    require(read_json('final-report.json') == result and all(v[k] == val for k, val in result.items()),
            'audit digest/axioms disagree with final-report.json or verification.json')
    tail = log.split(raw.strip(), 1)[1].lstrip()
    embedded, _ = json.JSONDecoder(object_pairs_hook=unique).raw_decode(tail)
    require(embedded == result, 'finalize.log embedded final report')


def auxiliary_checks():
    # This checks published transcripts, not the execution of the compiler.
    specs = (('Statement', '33dbe0c9fd5146194939319340342b8c0fcb79a99b28012155daa351a6c3187d'),
             ('Check', 'd49983c028a4dce4e456b7440d94d7ab8ffb90dbe89eafeff2eac607ad30c13a'))
    require(digest(NATIVE / 'independent.sh') ==
            '83daf8de29d5074758dd04a5198151d0aca755fee02a1a82b4f8b181a1820234', 'independent.sh')
    log = HERE / 'independent.log'
    require(digest(log) == 'f24822cc66e4b1763fedbd836aa0ce9914ab05adf40d7e3d85785c53563662c0',
            'independent transcript')
    lines = log.read_text(encoding='utf-8').splitlines()
    for i, (stem, h) in enumerate(specs):
        name = 'Independent/' + stem + '.lean'
        require(lines[i] == h + '  ' + name and digest(NATIVE / name) == h, name)
    for name in ('checked', 'doubled'):
        report = "'TriangleSpec." + name + "' depends on axioms: [propext, Classical.choice, Quot.sound]"
        require(lines.count(report) == 1, 'independent axioms: ' + name)
    require(lines[-1] == 'PASS: independently elaborated statement and doubled-area formulation.',
            'independent terminal marker')
    down = HERE / 'downstream.log'
    require(digest(down) == 'ccfec5614779d9a3ac3365f3f11b450b040904c70a09bd7a24899169426aa46e',
            'downstream transcript')
    rows = down.read_text(encoding='utf-8').splitlines()
    passed = [row[5:] for row in rows if row.startswith('PASS ')]
    expected = {((pkg + '.') if pkg else '') + m for pkg, ms in CONSUMERS.items()
                if pkg != 'Native' for m in ms.split()}
    require(set(passed) == expected and len(passed) == 51, 'downstream modules')
    ports = read_json('../../Lean/family.lock.json')['files']
    require(len(ports) == 38 and all(rows.count(v['port_sha256'] + '  ' + k) == 1
                                     for k, v in ports.items()), 'downstream ports')
    require(rows[-1] == 'PASS: 51 modules, 45 axiom checks and the separate conditional adapter. '
            'Not the final theorem.', 'downstream terminal marker')


def nero_check():
    # Hash only files from the reviewed inventory. Never follow arbitrary JSON paths.
    idx = read_json('nero/evidence-index.json')
    summary = read_json('nero/summary.json')
    reviewed = hashlib.sha256(json.dumps(idx, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
    require(reviewed == summary['reviewed_index'] ==
            '8f99ee9bc48ee97843549490331a9e3de3afa7037a7d760b67ee6b6a8db97dea', 'Nero evidence index')
    indexed = {'pins': 'nero/pins.json', 'build_report': 'verification.json', 'finalize_log': 'finalize.log',
               'exit_record': 'finalize.exit', 'manifest': 'built.sha256', 'final_report': 'final-report.json',
               'final_audit': 'final-audit.log'}
    for key, filename in indexed.items():
        require(digest(HERE / filename) == idx[key], 'Nero report: ' + filename)
    for name, pin in idx['locks'].items():
        require(digest(NATIVE / name) == pin, 'Nero build lock: ' + name)
    pins = read_json('nero/pins.json')
    require(len(pins) == 36 and pins['input/nero-audit.py'] == summary['nero_sha256'], 'Nero pins')
    for key, pin in pins.items():
        if key in ('input/nero-audit.py', 'input/WeakBSD.lean'):
            continue  # External, not distributed in this archive.
        name = key.removeprefix('input/')
        base = NATIVE.parent if name.startswith('Lean/') else HERE.parent if name.startswith('replay436/') else NATIVE
        require(digest(base / name) == pin, 'Nero frozen input: ' + name)
    require(digest(HERE / 'nero/graph.json') == summary['graph_sha256'] ==
            '7dbba5b2be49a7718c1c686471d6166a03d581e242e9f71c6a291b5d11fd22a3', 'Nero graph')
    require(digest(HERE / 'nero/strict.json') ==
            '95339233bd16fdb9d0cb3e7deccc83d8408cac0af9ebd1c875f554d8e9575a22', 'Nero strict output')
    g, strict = read_json('nero/graph.json'), read_json('nero/strict.json')
    nodes = g['nodes']
    require({n['id'] for n in nodes} == set(strict['order']) and len(nodes) == len(strict['order']) == 30
            and all(n['status'] == 'verified' for n in nodes) and summary['statuses'] == {'verified': 30}
            and sum(len(n['deps']) for n in nodes) == summary['edges'] == 34, 'Nero inventory')
    require(summary['strict_exit'] == summary['findings'] == len(strict['findings']) == 0
            and strict['gate'] == summary['gate'] == {t: 'ready_for_lean_check' for t in g['targets']}
            and summary['unused'] == strict['unused'] == [], 'Nero strict findings')


def main():
    require(len(sys.argv) == 1, 'usage: python3 -I -B verify-native-evidence.py')
    v = read_json('verification.json')
    require(v['entry'] == NAMES[-1] and v['commit'] == COMMIT and v['git_blobs_checked'] == 14694
            and v['source_bytes'] == 80121115, 'verification.json entry, revision or source totals')
    modules = graph()
    consumer = artifacts(v, modules)
    cache_check()
    receipts(v, modules)
    final_check(v, consumer)
    auxiliary_checks()
    nero_check()
    print('PASS: offline evidence cross-check only; NOT a Lean kernel replay.')
    print('14,694 modules; 39,775 internal + 3,126 external imports; 53 consumer and 8,908 cache objects listed.')
    print('%d attempts; %d earlier failures; all last receipts successful.' %
          (v['attempts'], len(v['previous_failed_attempts'])))
    print('ACK.alter_curtz_kubota: printed target and five standard-only axiom reports agree.')
    print('Downstream log, two independent target checks, Nero index and 34 bundled inputs agree.')
    print('No source/object rebuild, binary authentication, or independent verification of compiler execution.')


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, TypeError, KeyError, csv.Error, OverflowError, RecursionError) as err:
        sys.exit('REJECT: ' + str(err))
