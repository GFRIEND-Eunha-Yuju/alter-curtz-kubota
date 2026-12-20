"""Check the exact set of requested declarations and every reported axiom (Python 3)."""
import pathlib
import re
import sys

def reject(msg):
    raise SystemExit('FAIL: ' + msg)

expected = re.findall(r'^#print axioms (\S+)\s*$', pathlib.Path('Audit.lean').read_text(), re.M)
if len(expected) != 45 or len(set(expected)) != len(expected):
    reject('Audit.lean must request 45 distinct declarations')
text = pathlib.Path(sys.argv[1]).read_text()
seen = set()
allowed = {'propext', 'Classical.choice', 'Quot.sound'}
for line in text.splitlines():
    m = re.fullmatch(r"'([^']+)' (?:depends on axioms: \[([^\]]*)\]|does not depend on any axioms)", line.strip())
    if not m:
        continue
    key, names = m.groups()
    if key in seen or key not in expected:
        reject('unexpected or duplicate declaration ' + key)
    seen.add(key)
    deps = {n.strip() for n in (names or '').split(',') if n.strip()}
    if not deps <= allowed:
        reject(key + ' uses ' + str(deps - allowed))
if set(expected) != seen:
    reject('missing axiom reports: ' + str(set(expected) - seen))
for source in [*pathlib.Path('ACK').glob('*.lean'), *pathlib.Path('Bridge').glob('*.lean'), pathlib.Path('Audit.lean'), pathlib.Path('ACK.lean')]:
    if re.search(r'\b(sorryAx|sorry|admit|axiom|native_decide|implemented_by|unsafe|opaque|run_tac|run_elab)\b', source.read_text()):
        reject('review forbidden token in ' + str(source))
print('PASS: ' + str(len(seen)) + ' axiom reports, every dependency is in the standard allowlist.')
print('Explicit theorem parameters are not axioms. See the signatures above.')
