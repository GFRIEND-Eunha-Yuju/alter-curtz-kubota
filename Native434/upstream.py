#!/usr/bin/env python3
"""Build only the pinned WeakBSD import graph. Never substitute challenge statements.
Run from a private directory containing tc, math, src, closure.tsv, imports.tsv.
Proof outputs go to proof/, logs to logs/. A failed compilation is not marked complete.
"""
import os,sys,csv,collections,concurrent.futures as cf,subprocess as sp,hashlib,time,json,shutil,heapq,graphlib,pathlib,fcntl
P=pathlib.Path; base=P.cwd(); here=base/'src'; lib=base/'proof'; logs=base/'logs'; start=time.monotonic(); root='OAI.NumberTheory.BSD.WeakBSD'; rad='OAI.NumberTheory.BSD.RADCOM'
for path in [logs,lib,base/'tmp',base/'home']:path.mkdir(exist_ok=True)
lock=open(base/'replay.lock','w'); fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
assert hashlib.sha256(P('closure.tsv').read_bytes()).hexdigest()=='33692cc47b4ef3cfa446d549def04449e7f19a811dc7bc4d018db99ed4451ed5'
mods={r['module']:r for r in csv.DictReader(open('closure.tsv'),delimiter='\t')}; deps={m:set() for m in mods}; parents={m:set() for m in mods}; depth={m:0 for m in mods}; assert len(mods)==14694
for a,b,kind in list(csv.reader(open('imports.tsv'),delimiter='\t'))[1:]:
 if b.startswith('OAI.'):
  deps[a].add(b);parents[b].add(a)
 else: assert b.split('.')[0] in ['Lean','Std','Mathlib']
assert sum(map(len,deps.values()))==39775
order=list(graphlib.TopologicalSorter(deps).static_order()); assert order[-1]==root
for m in reversed(order):
 if m!=root: depth[m]=max(depth[p] for p in parents[m])+1
lean=base/'tc/bin/lean'; vers=sp.check_output([lean,'--version'],text=True).strip();print(vers,flush=True);assert '5045d0056413266e57c625dcd7c365b10e377c52' in vers
paths=[lib, base/'math/.lake/build/lib/lean']+[p for p in (base/'math/.lake/packages').glob('*/.lake/build/lib/lean') if p.is_dir()];assert (paths[1]/'Mathlib.olean').is_file()
env=dict(PATH=str(base/'tc/bin')+':/usr/bin:/bin',HOME=str(base/'home'),TMPDIR=str(base/'tmp'),LEAN_SYSROOT=str(base/'tc'),LEAN_NUM_THREADS=os.getenv('THREADS','2'),LEAN_PATH=':'.join(map(str,paths)),LANG='C.UTF-8')
workers=int(os.getenv('WORKERS','24')); cap=int(os.getenv('CAP','15000')); interval=int(os.getenv('REPORT','25'))
assert 1<=workers<=112
src={m:P(m.replace('.','/')+'.lean') for m in mods}; outs={m:lib/src[m].with_suffix('.olean') for m in mods}; marks={m:logs/(m+'.pass') for m in mods}
success=set(); pending={}; ready=[]; seq=0; failures=[]; count=0
for m in order:
 raw=(here/src[m]).read_bytes(); assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==mods[m]['git_blob'],m
 if marks[m].is_file() and outs[m].is_file() and deps[m]<=success and marks[m].read_text().strip()==hashlib.sha256(outs[m].read_bytes()).hexdigest():success.add(m)
for m in order:
 if m in success:continue
 pending[m]=len(deps[m]-success)
 if not pending[m]:heapq.heappush(ready,(-depth[m],-len(parents[m]),m))
print('start',time.strftime('%FT%TZ',time.gmtime()),'verified prior',len(success),'ready',len(ready),'pool',workers,'cap',cap,flush=True)
receipt=open(logs/'times.tsv','a',buffering=1)
def run(m):
 out=outs[m]; out.parent.mkdir(parents=True,exist_ok=True); log=logs/(m+'.log'); t=time.monotonic();cmd=[str(lean),'-DautoImplicit=false','-DmaxHeartbeats=1600000','-R','.', '-o',str(out)]
 if m==rad or m.startswith(rad+'.'): cmd+=['-Dbackward.isDefEq.respectTransparency=false','-Dbackward.inferInstanceAs.wrap.reuseSubInstances=false']
 with open(log,'wb') as f:
  try:rc=sp.run(cmd+[str(src[m])],cwd=here,env=env,stdout=f,stderr=sp.STDOUT,timeout=900).returncode
  except sp.TimeoutExpired:rc=124
 if rc==0 and out.is_file() and b'uses `sorry`' not in log.read_bytes():
  marks[m].write_text(hashlib.sha256(out.read_bytes()).hexdigest()+'\n'); passed=True
 else: passed=False
 return passed,round(time.monotonic()-t,3),rc
futures={}; stopped=False
with cf.ThreadPoolExecutor(max_workers=workers) as pool:
 while futures or ready:
  if (base/'STOP').exists() or (len(failures)>=15) or count>=cap:stopped=True
  if not stopped and (shutil.disk_usage(base).free<12*1024**3 or int(open('/proc/meminfo').read().split('MemAvailable:')[1].split()[0])<36*1024**2): stopped=True;print('reserve limit',flush=True)
  while ready and len(futures)<workers and not stopped and count<cap:
   _,_,m=heapq.heappop(ready);futures[pool.submit(run,m)]=m;count+=1
  if not futures:break
  for f in cf.wait(futures,return_when=cf.FIRST_COMPLETED).done:
   m=futures.pop(f);ok,dur,rc=f.result();print(m,dur,rc,int(ok),sep='\t',file=receipt)
   if not ok:
    failures.append(m); print('FAIL',m,rc,(logs/(m+'.log')).read_text(errors='replace')[:490],flush=True);continue
   success.add(m)
   for p in parents[m]:
    pending[p]-=1
    if pending[p]==0:heapq.heappush(ready,(-depth[p],-len(parents[p]),p))
   if len(success)%interval==0 or len(success)<=3: print('OK',len(success),'of',len(order),'errors',len(failures),'elapsed',round(time.monotonic()-start,2),'ready',len(ready),'live',len(futures),m,flush=True)
print('FINISH',time.strftime('%FT%TZ',time.gmtime()),len(success),'of',len(order),'seconds',round(time.monotonic()-start,1),'failures',failures,flush=True)
if root not in success or len(success)!=len(order):sys.exit(1)
print('UPSTREAM TARGET BUILT. Final signature and axiom checks are separate.',flush=True)
