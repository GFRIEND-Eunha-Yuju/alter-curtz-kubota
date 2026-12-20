#!/usr/bin/env python3
"""Validate actual Lean reports after a successful compiler exit, not just its exit code."""
import hashlib, json, re, sys
from pathlib import Path as P

def require(ok, reason):
    if not ok: raise SystemExit('REJECT: ' + reason)

def check(path):
    raw=path.read_text(encoding='utf-8')
    required=['WeierstrassCurve.Affine.Rat.weakBSD','ACK.adapt_order','ACK.rank_formula','ACK.central_zero','ACK.alter_curtz_kubota']
    allowed={'propext','Classical.choice','Quot.sound'}
    require(not re.search(r'\bsorry(?:Ax)?\b|\berror:|\bwarning:|\bpanic\b',raw,re.I),'diagnostic or placeholder')
    pairs=re.findall(r"^'([^']+)' depends on axioms:\s*\[([^\]]*)\]",raw,flags=re.M)
    require(len(pairs)==len(required) and {m for m,_ in pairs}==set(required),'wrong/missing/duplicated axiom reports')
    reports={}
    for name,names in pairs:
        ax=[a.strip() for a in names.split(',')]
        require(len(ax)==3 and set(ax)==allowed,'unexpected axiom set for '+name+': '+names)
        reports[name]=ax
    for name in (required[0], required[2], required[-1]):
        require(re.search('^'+re.escape(name)+r'(?:\s|:)',raw,flags=re.M), 'missing printed signature: '+name)
    # Lean 4.34.1 prints `#check @name` with forall and an arrow. Require
    # the three full signatures, not just the top-level binders.
    expected = 'WeierstrassCurve.Affine.Rat.weakBSD : ∀ (E : WeierstrassCurve.Affine ℚ) [WeierstrassCurve.IsElliptic E], WeierstrassCurve.Affine.NumberField.WeakBSD E ACK.rank_formula : ACK.UniversalRankFormula ACK.alter_curtz_kubota : ∀ (n : ℕ), n % 8 = 5 ∨ n % 8 = 6 ∨ n % 8 = 7 → ∃ a b c, 0 < a ∧ 0 < b ∧ 0 < c ∧ a ^ 2 + b ^ 2 = c ^ 2 ∧ a * b / 2 = ↑n'
    prefix, sep, _ = raw.partition("'"+required[0]+"' depends on axioms:")
    require(sep and ' '.join(prefix.split()) == expected, 'unexpected theorem type or binders')
    return {'audit_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'axioms':reports}
if __name__=='__main__':print(json.dumps(check(P(sys.argv[1])),ensure_ascii=False,indent=2))
