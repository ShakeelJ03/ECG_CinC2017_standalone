#!/usr/bin/env python3
"""Training-only QRS agreement audit. Copy into experiments/; no classifier fitting.
Uses the existing simple, Pan-Tompkins and WFDB XQRS implementations unchanged.
"""
from __future__ import annotations

import argparse
import contextlib
import csv
import hashlib
import io
import json
import platform
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

import numpy as np

VERSION = '1.0'
TOLS = (50, 100, 150)
DETECTORS = ('supplied', 'pan_tompkins')
CLASSES = ('N', 'A', 'O', '~')
NAMES = dict(zip(CLASSES, ('Normal', 'AF', 'Other', 'Noisy')))
EXPECTED = {'N': 5046, 'A': 728, 'O': 2385, '~': 249}
EXAMPLES = ('A04595', 'A01326', 'A02874')
ROOT = Path(__file__).resolve().parents[1]


def match_indices(a, b, tol):
    """Maximum-cardinality one-to-one matching of ascending beat lists.
    Earliest feasible pair is safe for maximum count on a line. Not a
    minimum-total-timing-error matching; don't use it for timing-error claims.
    Returns matched indices into a and b (not sample positions).
    """
    i = j = 0
    ai, bj = [], []
    while i < len(a) and j < len(b):
        if a[i] < b[j] - tol:
            i += 1
        elif b[j] < a[i] - tol:
            j += 1
        else:
            ai.append(i); bj.append(j)
            i += 1; j += 1
    return np.asarray(ai, dtype=int), np.asarray(bj, dtype=int)


def scores(a, b, tol, legacy):
    ai, bj = match_indices(a, b, tol)
    m, na, nb = len(ai), len(a), len(b)
    return dict(n_detected=na, n_xqrs=nb, matched=m,
                unmatched_detected=na-m, unmatched_xqrs=nb-m,
                agreement_f1=2*m/(na+nb) if na+nb else 1.0,
                legacy_f1=float(legacy(a, b, tol)),
                both_empty=int(na==nb==0), xqrs_empty=int(nb==0),
                detector_empty=int(na==0))


def valid_peaks(p, n):
    p = np.asarray(p)
    if p.ndim != 1 or not np.all(np.isfinite(p)) or not np.all(p == np.floor(p)):
        raise ValueError('Non-integer or malformed peak list')
    p = p.astype(np.int64)
    if np.any(p < 0) or np.any(p >= n) or np.any(np.diff(p) <= 0):
        raise ValueError('Peak list out of bounds, unsorted or duplicated')
    return p


def summarize(rows):
    out = []
    for c in (*CLASSES, 'ALL'):
        for tol in TOLS:
            for d in DETECTORS:
                sub = [r for r in rows if r['tolerance_ms']==tol and r['detector']==d
                       and (c=='ALL' or r['label']==c)]
                if not sub:
                    continue
                f = np.array([r['agreement_f1'] for r in sub]); old = np.array([r['legacy_f1'] for r in sub])
                m = sum(r['matched'] for r in sub)
                nd = sum(r['n_detected'] for r in sub); nr = sum(r['n_xqrs'] for r in sub)
                out.append(dict(label=c, detector=d, tolerance_ms=tol, n=len(sub),
                    mean_f1=float(f.mean()), median_f1=float(np.median(f)),
                    p05_f1=float(np.quantile(f,.05)), p25_f1=float(np.quantile(f,.25)),
                    p75_f1=float(np.quantile(f,.75)), p95_f1=float(np.quantile(f,.95)),
                    fraction_below_08=float(np.mean(f<.8)), mean_legacy_f1=float(old.mean()),
                    mean_inflation=float(np.mean(old-f)), changed_records=int(np.sum(old-f>1e-10)),
                    legacy_above_1=int(np.sum(old>1+1e-10)), both_empty=sum(r['both_empty'] for r in sub),
                    xqrs_empty=sum(r['xqrs_empty'] for r in sub), detector_empty=sum(r['detector_empty'] for r in sub),
                    total_detected=nd,total_xqrs=nr,total_matched=m,
                    total_unmatched_detected=nd-m,total_unmatched_xqrs=nr-m,
                    pooled_f1=2*m/(nd+nr) if nd+nr else 1.,
                    match_fraction_detected=m/nd if nd else None,
                    match_fraction_xqrs=m/nr if nr else None))
    return out


def write_csv(path, rows, fields=None):
    if fields is None:
        fields=list(rows[0]) if rows else ['record','label','error']
    with path.open('w', newline='', encoding='utf-8') as f:
        w=csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(rows)


def plot_example(path, rid, label, x, fs, peak_lists):
    import matplotlib.pyplot as plt
    ref=peak_lists['xqrs']; tol=int(.150*fs)
    t=np.arange(len(x))/fs
    fig, axes=plt.subplots(3,2,figsize=(14,8),sharey='row')
    for col, stop in enumerate((min(12.,len(x)/fs),len(x)/fs)):
        for row,d in enumerate(('xqrs',*DETECTORS)):
            ax=axes[row,col]; p=peak_lists[d]; shown=t<stop
            ax.plot(t[shown],x[shown],color='.35',lw=.7)
            if d=='xqrs':
                q=p[p/fs<stop]; ax.scatter(q/fs,x[q],s=22,facecolors='none',edgecolors='#55A868',label='XQRS')
            else:
                ai,bj=match_indices(p,ref,tol)
                for q,marker,color,lbl in [(p[ai],'o','#4C72B0','Matched detector peak'),
                  (np.delete(p,ai),'x','#C44E52','Unmatched detector peak'),
                  (np.delete(ref,bj),'v','#DD8452','Unmatched XQRS peak')]:
                    q=q[q/fs<stop]
                    ax.scatter(q/fs,x[q],s=24,marker=marker,color=color,label=lbl,alpha=.8)
            ax.set_xlim(0,stop); ax.set_ylabel('mV')
            ax.set_title(f'{d}: {len(p)} peaks in full recording',fontsize=10)
            if col==0: ax.legend(fontsize=7,loc='upper right')
            if row==2: ax.set_xlabel('Time (s)')
    fig.suptitle(f'{rid} — {NAMES[label]} | 150 ms one-to-one agreement; XQRS is not ground truth')
    fig.tight_layout(); fig.savefig(path,dpi=130); plt.close(fig)


def plot_summary(path, summary):
    import matplotlib.pyplot as plt
    fig, axes=plt.subplots(1,2,figsize=(12,4.7),sharey=True)
    colors=dict(zip(CLASSES,('#4C72B0','#DD8452','#55A868','#8172B3')))
    for ax,d in zip(axes,DETECTORS):
        for c in CLASSES:
            s=[r for r in summary if r['detector']==d and r['label']==c]
            ax.plot([r['tolerance_ms'] for r in s],[r['mean_f1'] for r in s],'-o',color=colors[c],label=NAMES[c])
        ax.set_title(d.replace('_',' ').title()); ax.set_xticks(TOLS); ax.set_ylim(0,1.02)
        ax.set_xlabel('Matching tolerance (ms)'); ax.grid(alpha=.2); ax.legend()
    axes[0].set_ylabel('Mean per-record one-to-one F1 vs XQRS')
    fig.tight_layout(); fig.savefig(path,dpi=150); plt.close(fig)


def plot_distributions(path, rows):
    import matplotlib.pyplot as plt
    fig, axes=plt.subplots(1,2,figsize=(12,4.6),sharey=True)
    for ax,d in zip(axes,DETECTORS):
        for c in CLASSES:
            v=sorted(r['agreement_f1'] for r in rows if r['detector']==d and r['label']==c and r['tolerance_ms']==150)
            if v: ax.step(v,np.arange(1,len(v)+1)/len(v),where='post',label=NAMES[c])
        ax.axvline(.8,color='.45',ls=':'); ax.set_xlim(0,1.01); ax.set_ylim(0,1.02)
        ax.set_title(d.replace('_',' ').title()); ax.set_xlabel('One-to-one F1 at 150 ms'); ax.grid(alpha=.2); ax.legend()
    axes[0].set_ylabel('Fraction of recordings ≤ score')
    fig.tight_layout(); fig.savefig(path,dpi=150); plt.close(fig)


def self_test():
    from itertools import combinations
    def dp(a,b,t):
        s=np.zeros((len(a)+1,len(b)+1),dtype=int)
        for i in range(1,len(a)+1):
            for j in range(1,len(b)+1):
                s[i,j]=max(s[i-1,j],s[i,j-1],s[i-1,j-1]+1 if abs(a[i-1]-b[j-1])<=t else 0)
        return s[-1,-1]
    seq=[np.array(s,dtype=int) for k in range(5) for s in combinations(range(5),k)]
    tests=0
    for a in seq:
        for b in seq:
            for tol in (0,1,2):
                i,j=match_indices(a,b,tol)
                assert len(i)==len(j)==dp(a,b,tol)
                assert len(set(i))==len(i) and len(set(j))==len(j)
                assert np.all(np.abs(a[i]-b[j])<=tol)
                tests+=1
    a=np.array([0,60]); b=np.array([30]); i,j=match_indices(a,b,45)
    assert len(i)==1 and 2*len(i)/(len(a)+len(b))==2/3
    print(f'Self-test passed: {tests} exhaustive matching cases plus duplicate-match example.')


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--data',type=Path); ap.add_argument('--tag',default='miguela_qrs_audit8400')
    ap.add_argument('--self-test',action='store_true'); a=ap.parse_args()
    if a.self_test: self_test(); return
    if a.data is None: ap.error('--data is required')
    if Path(a.tag).name!=a.tag or a.tag in ('','.','..'): ap.error('Use a simple tag name')
    data=a.data.expanduser().resolve()
    sys.path.insert(0,str(ROOT/'tracks'))
    import matplotlib; matplotlib.use('Agg')
    import scipy, wfdb
    import wfdb.processing as wp
    from ecg_cinc2017 import _rpeaks
    from ecg_team import ECGTeamTrack, rpeaks_pan_tompkins, _match_fraction
    from adapter import data_fingerprint
    trk=ECGTeamTrack()
    # Preflight before waveform load, not merely a post-load assertion.
    ids={p.stem for ext in ('*.hea','*.mat') for p in data.rglob(ext)}
    if ids & set(trk.meta.holdout_ids): raise SystemExit('Hold-out filenames found; refusing to read dataset.')
    if len(ids)!=sum(EXPECTED.values()): raise SystemExit(f'Expected 8408 training IDs on disk, found {len(ids)}.')
    # Use the known training-only dataset; no network, no prediction calls.
    recs=trk.load_cached(str(data)); trk.assert_no_holdout(recs)
    groups=[str(r.group) for r in recs]; counts=Counter(str(r.labels[0]) for r in recs)
    if counts!=EXPECTED or len(set(groups))!=len(groups) or set(groups)!=ids:
        raise SystemExit(f'Dataset validation failed: {dict(counts)}, {len(set(groups))} unique loaded IDs.')
    out=ROOT/'results'/a.tag
    out.mkdir(parents=True,exist_ok=False)
    def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
    try: commit=subprocess.check_output(['git','rev-parse','--short','HEAD'],cwd=ROOT,text=True).strip()
    except (OSError,subprocess.CalledProcessError): commit='unknown'
    manifest=dict(version=VERSION,commit=commit,data=str(data),fingerprint=data_fingerprint(str(data)),
        counts=dict(counts),ordered_records_sha256=hashlib.sha256('\n'.join(groups).encode()).hexdigest(),
        python=platform.python_version(),numpy=np.__version__,scipy=scipy.__version__,wfdb=wfdb.__version__,
        script_sha256=sha(__file__),team_sha256=sha(ROOT/'tracks'/'ecg_team.py'),
        supplied_sha256=sha(ROOT/'tracks'/'ecg_cinc2017.py'),tolerances_ms=TOLS,
        matching='maximum cardinality, earliest feasible pair, inclusive tolerance',
        both_empty_f1=1.0,status='running')
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2))
    print(f'Auditing {len(recs)} training records {dict(counts)}; no classifier training.',flush=True)
    t0=time.monotonic(); rows=[]; errors=[]; plot_errors=[]
    fields=['record','label','fs','duration_s','detector','tolerance_ms','tolerance_samples',
            'n_detected','n_xqrs','matched','unmatched_detected','unmatched_xqrs','agreement_f1','legacy_f1',
            'both_empty','xqrs_empty','detector_empty']
    with (out/'per_record.csv').open('w',newline='',encoding='utf-8') as cf, (out/'peak_indices.jsonl').open('w',encoding='utf-8') as pf:
        writer=csv.DictWriter(cf,fieldnames=fields); writer.writeheader()
        for k,r in enumerate(recs,1):
            rid,label=str(r.group),str(r.labels[0]); stage='signal'
            try:
                x=np.asarray(r.epochs['ecg'][0],float); fs=float(r.fs)
                if x.ndim!=1 or not np.all(np.isfinite(x)) or fs!=300 or len(x)==0:
                    raise ValueError('Invalid ECG signal or sampling rate')
                stage='XQRS'
                with contextlib.redirect_stdout(io.StringIO()): ref=valid_peaks(wp.xqrs_detect(x,fs=fs,verbose=False),len(x))
                stage='supplied'; simple=valid_peaks(_rpeaks(x,fs),len(x))
                stage='Pan-Tompkins'; pt=valid_peaks(rpeaks_pan_tompkins(x,fs),len(x))
                stage='matching'; peaks={'xqrs':ref,'supplied':simple,'pan_tompkins':pt}; rr=[]
                for d in DETECTORS:
                    for ms in TOLS:
                        tol=int(ms*fs/1000)
                        rr.append(dict(record=rid,label=label,fs=fs,duration_s=len(x)/fs,detector=d,
                            tolerance_ms=ms,tolerance_samples=tol,**scores(peaks[d],ref,tol,_match_fraction)))
                writer.writerows(rr); rows.extend(rr)
                pf.write(json.dumps(dict(record=rid,label=label,fs=fs,n_samples=len(x),
                                         **{d:p.tolist() for d,p in peaks.items()}))+'\n')
                if rid in EXAMPLES:
                    try: plot_example(out/f'{rid}_agreement.png',rid,label,x,fs,peaks)
                    except Exception as e: plot_errors.append(dict(record=rid,label=label,error=repr(e)))
            except Exception as e:
                errors.append(dict(record=rid,label=label,stage=stage,error=repr(e)))
                print(f'  skipped {rid} ({stage}): {e}',flush=True)
            if k%250==0 or k==len(recs):
                cf.flush(); pf.flush()
                print(f'{k}/{len(recs)} processed | {len(errors)} failed | {time.monotonic()-t0:.1f} s',flush=True)
    summary=summarize(rows)
    write_csv(out/'class_summary.csv',summary)
    write_csv(out/'errors.csv',errors,['record','label','stage','error'])
    write_csv(out/'plot_errors.csv',plot_errors)
    lines=['# Training-only QRS detector agreement audit','',f'Processed: {len(recs)}; paired valid: {len(rows)//6}; failures: {len(errors)}.',
        'XQRS is an independent detector, not annotated ground truth. Both-empty F1 = 1 to reproduce the original convention; empty counts reported separately.',
        'All means are per-record unless marked pooled. Unmatched peaks are disagreements, not verified false positives/negatives.',
        '', '| Class | Tolerance ms | Detector | n | Legacy F1 | Corrected F1 | Fraction < 0.8 | Changed | Legacy > 1 | Unmatched detector | Unmatched XQRS |',
        '|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|']
    for s in summary:
        lines.append(f"| {NAMES.get(s['label'],s['label'])} | {s['tolerance_ms']} | {s['detector']} | {s['n']} | {s['mean_legacy_f1']:.6f} | {s['mean_f1']:.6f} | {s['fraction_below_08']:.2%} | {s['changed_records']} | {s['legacy_above_1']} | {s['total_unmatched_detected']} | {s['total_unmatched_xqrs']} |")
    (out/'summary.md').write_text('\n'.join(lines)+'\n')
    if summary:
        plot_summary(out/'agreement_by_tolerance.png',summary); plot_distributions(out/'agreement_distributions.png',rows)
    manifest.update(status='complete' if not errors else 'complete_with_errors',valid_records=len(rows)//6,
                    failures=len(errors),plot_failures=len(plot_errors),elapsed_seconds=round(time.monotonic()-t0,1))
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2))
    print(f'Wrote {out} | {len(rows)//6} paired valid records; {len(errors)} failures.',flush=True)

if __name__=='__main__': main()
