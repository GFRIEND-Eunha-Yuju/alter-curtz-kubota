#!/usr/bin/env python3
"""Audit the actual pinned replay. Run in its root, only on trusted local output."""
import csv,hashlib,json,collections,sys,re
from pathlib import Path as P
from check_final import require,check

def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
for f,h in [('closure.tsv','33692cc47b4ef3cfa446d549def04449e7f19a811dc7bc4d018db99ed4451ed5'),('imports.tsv','d651067683ec30e6eb64969552d5fcfeb9cf9edcf575f4dfc5cdd489c58d0330')]: require(digest(P(f))==h,f)
mods={row['module']:row['git_blob'] for row in csv.DictReader(open('closure.tsv'),delimiter='\t')}
require(len(mods)==14694,'closure count')
records=collections.Counter(); history={}; cpu_wall=0.; failures=[]
for line in open('logs/times.tsv'):
    m,t,rc,ok=line.rstrip().split('\t');require(m in mods,'unexpected module: '+m)
    records[m]+=1;history[m]=(rc,ok);cpu_wall+=float(t)
    if rc!='0' or ok!='1':failures.append([m,rc])
require(set(history)==set(mods) and set(history.values())=={('0','1')},'incomplete build receipts')
manifest=P('built.sha256'); count=collections.Counter(); bytes_read=0; diag=[]
with manifest.open('w') as w:
    for module,blob in sorted(mods.items()):
        relative=P(module.replace('.','/')); src=(P('src')/relative).with_suffix('.lean'); data=src.read_bytes();bytes_read+=len(data)
        require(hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()==blob,'git blob: '+module)
        log=P('logs',module+'.log').read_text(errors='replace'); require('uses `sorry`' not in log and 'error:' not in log,'diagnostic: '+module)
        if log.strip():diag.append(module)
        for suffix in ['.olean','.olean.private','.olean.server','.ir','.ir.sig']:
            p=(P('proof')/relative).with_suffix(suffix)
            if suffix!='.olean' and not p.is_file():continue
            d=digest(p);count[suffix]+=1
            if suffix=='.olean':require(d==P('logs',module+'.pass').read_text().strip(),'olean digest: '+module)
            w.write(d+'  '+str(p)+'\n')
    require(count['.olean']==14694 and bytes_read==80121115,'source or object count')
    for p in sorted(P('consumer/out').rglob('*.olean')):
        count['consumer.olean']+=1;w.write(digest(p)+'  '+str(p)+'\n')
    require(count['consumer.olean']==53,'consumer module count')
result={'entry':'ACK.alter_curtz_kubota','commit':'25d68c071b4859f800ddbe07a3d51f37830104d2','git_blobs_checked':len(mods),'source_bytes':bytes_read,'attempts':sum(records.values()),'previous_failed_attempts':failures,'nonempty_compiler_logs':diag,'total_module_elapsed_seconds_not_cpu_time':round(cpu_wall,3),'artifacts':dict(count),'manifest_sha256':digest(manifest),**check(P('consumer/out/final-audit.log'))}
print(json.dumps(result,ensure_ascii=False,indent=2))
