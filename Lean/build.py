#!/usr/bin/env python3
"""Build exactly the frozen import graph in an empty output directory using the active Lean."""
from concurrent.futures import ThreadPoolExecutor, wait, FIRST_COMPLETED
from graphlib import TopologicalSorter
import hashlib, json, os, pathlib, re, subprocess, sys
P = pathlib.Path
out = P(sys.argv[1])
if not out.is_dir() or any(out.iterdir()):
    raise SystemExit('Expected a fresh empty build directory')
lock = json.loads(P('family.lock.json').read_text())
if len(lock['files']) != 38:
    raise SystemExit('Expected 38 ported source files')
deps = P('.lake/ack-family')
paths = {P(f): deps for f in lock['files']}
for f, info in lock['files'].items():
    data = (deps / f).read_bytes()
    if hashlib.sha256(data).hexdigest() != info['port_sha256']:
        raise SystemExit('Ported source digest mismatch: '+f)
    print(info['port_sha256'], ' '+f)
for f in [*P('ACK').glob('*.lean'), *P('Bridge').glob('*.lean'), P('ACK.lean')]:
    paths[f] = P('.')
mods = {'.'.join(f.with_suffix('').parts): f for f in paths}
graph = {}
for m,f in mods.items():
    text = (paths[f] / f).read_text()
    if re.search(r'\b(sorryAx|sorry|admit|axiom|native_decide|implemented_by|unsafe|opaque|run_tac|run_elab)\b',text):
        raise SystemExit('Review forbidden token in ' + m)
    imports = re.findall(r'^(?:(?:public|private|meta) )*import (?:all )?([\w.]+)',text,re.M)
    graph[m] = [n for n in imports if not n.startswith('Mathlib.')]
    if not set(graph[m]) <= mods.keys():
        raise SystemExit('Unexpected import in '+m)
if len(graph)!=51:
    raise SystemExit('Unexpected source count')
closure = set()
def add(m):
    if m not in closure:
        closure.add(m)
        for n in graph[m]: add(n)
add('ACK')
if closure != set(graph): raise SystemExit('Modules outside ACK closure')
print('PASS: 51 source modules are in the transitive closure of ACK.',flush=True)
def build(m):
    f = mods[m]; base=paths[f]
    o = out/f.with_suffix('.olean'); o.parent.mkdir(exist_ok=True,parents=True)
    cmd = ['lean','-R',str(base),'-o',str(o)]
    if base == P('.'): cmd.append('-DwarningAsError=true')
    proc = subprocess.run(cmd+[str(base/f)],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
    (out/(m+'.log')).write_text(proc.stdout)
    if proc.returncode or not o.is_file(): raise SystemExit('FAIL '+m+'\n'+proc.stdout)
    print('PASS',m,flush=True)
order = TopologicalSorter(graph); order.prepare(); futures={}
with ThreadPoolExecutor(max_workers=int(os.getenv('ACK_JOBS', '5'))) as pool:
    while order.is_active():
        for m in order.get_ready(): futures[pool.submit(build, m)] = m
        for future in wait(futures,return_when=FIRST_COMPLETED).done:
            future.result(); order.done(futures.pop(future))
