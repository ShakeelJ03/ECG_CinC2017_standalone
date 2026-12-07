"""Independent training-only feature experiments; no changes to the frozen pipeline.
Copy into experiments/ and run from the repository root. See --help.
"""
from __future__ import annotations
import argparse
import csv
import hashlib
import json
import platform
import subprocess
import sys
from pathlib import Path
import numpy as np

VERSION = '1.1'
PLAN = {
    'M01': ('E13', 'One-to-one detector agreement (bSQI only)'),
    'M02': ('E14', 'Replace QRS core width by bounded derivative-energy width'),
    'M03': ('E14', 'Replace full-window beat correlation by QRS-only correlation'),
    'M04': ('E14', 'Replace self-inclusive beat correlations by leave-one-out correlations'),
    'M05': ('E14', 'Preserve genuine RR adjacency across invalid intervals'),
    'M06': ('E14', 'Regularised short-record sample entropy and COSEn'),
    'M07': ('E14', 'Replace SD2 and its ratio by direct Poincare-coordinate spread'),
}
CFG = {'E14': {'qrs':'pt','feature_set':'base+rr+morph','clf':'hgb','seed':0},
       'E13': {'qrs':'pt','feature_set':'base+rr+morph+sqi','seed':0}}


def one_to_one(a, b, tol):
    """Maximum cardinality matching of sorted peaks within tolerance, each used once."""
    a, b = np.sort(np.asarray(a)), np.sort(np.asarray(b))
    i = j = hits = 0
    while i < len(a) and j < len(b):
        if a[i] < b[j] - tol:
            i += 1
        elif b[j] < a[i] - tol:
            j += 1
        else:
            hits += 1; i += 1; j += 1
    # Preserve the original both-empty convention to isolate the matching change.
    return 2.0 * hits / (len(a)+len(b)) if len(a)+len(b) else 1.0


def corr(a, b):
    a, b = np.asarray(a), np.asarray(b)
    if np.std(a) == 0 or np.std(b) == 0:
        return 0.0
    return float(np.clip(np.nan_to_num(np.corrcoef(a,b)[0,1]),-1,1))


def energy_width(template, r, fs):
    """5%-95% cumulative squared derivative energy in R +/-120 ms, in ms.
    This is a bounded shape proxy, NOT a clinical QRS onset/offset delineator.
    """
    v = np.asarray(template, float)
    h = int(round(0.120*fs))
    lo, hi = max(0,r-h), min(len(v),r+h+1)
    e = np.gradient(v)[lo:hi]**2
    if not np.all(np.isfinite(e)) or e.sum() <= 1e-18:
        return 0.0
    c = np.cumsum(e)/e.sum()
    a, b = np.searchsorted(c,[0.05,0.95],side='left')
    return float((b-a)*1000/fs)


def template_parts(x, pk, fs, team):
    """Exactly the original morphology alignment, polarity, and baseline steps."""
    x = team._bp(np.asarray(x,float),fs,0.5,40,order=2)
    a,b = int(team.PRE*fs),int(team.POST*fs)
    pk = np.asarray([p for p in pk if p-a>=0 and p+b<len(x)],int)
    if len(pk)<4: return None,None,a
    x = x*(1.0 if np.median(x[pk])>=0 else -1.0)
    beats = np.stack([x[p-a:p+b] for p in pk])
    beats -= np.median(beats[:,:int(.05*fs)],axis=1,keepdims=True)
    tpl = np.median(beats,axis=0)
    if abs(tpl[a])<1e-9: return None,None,a
    return beats,tpl,a


def direct_poincare(rr):
    rr=np.asarray(rr,float); rr=rr[(rr>.2)&(rr<3.)]
    if len(rr)<4: return None
    sd1=float(np.std((rr[1:]-rr[:-1])/np.sqrt(2)))
    sd2=max(float(np.std((rr[1:]+rr[:-1])/np.sqrt(2))),1e-6)
    return sd2,sd1/sd2



# M05 and M06 are independent alternatives, both referenced to unchanged E14.
CONTINUITY_NAMES = ['poincare_sd1','poincare_sd2','poincare_ratio','dRR_median_rel',
                    'dRR_frac_gt10','dRR_frac_gt20','sampen_rr','cosen','lorenz_occupied',
                    'lorenz_origin_frac','dRR_autocorr1','rr_autocorr1','turning_point_ratio','premature_frac']


def entropy_counts(rr, r, valid=None):
    """m=1; common eligible starts for length-1 and length-2 templates.
    Count unordered distinct pairs (no self matches), matching team._sampen.
    If valid is supplied, templates must be genuinely consecutive and valid.
    """
    rr=np.asarray(rr,float)
    valid=np.ones(len(rr),bool) if valid is None else np.asarray(valid,bool)
    starts=np.flatnonzero(valid[:-1]&valid[1:]); t=rr[starts]; u=rr[starts+1]
    B=A=0
    for k in range(len(t)-1):
        match=np.abs(t[k+1:]-t[k])<=r
        B+=int(match.sum()); A+=int((match & (np.abs(u[k+1:]-u[k])<=r)).sum())
    return len(starts),B,A


def regularised_entropy(rr):
    """Jeffreys-prior posterior predictive match probability (A+.5)/(B+1).
    Retains original m=1 and r=0.2*std+1e-6; invalid groups remain zeros.
    A zero denominator now maps to log(2), not a length-dependent upper bound.
    This is an experimental smoothed feature, not the original SampEn estimator.
    """
    rr=np.asarray(rr,float); rr=rr[(rr>.2)&(rr<3.)]
    if len(rr)<4: return None, (len(rr),0,0,0,False)
    r=.2*np.std(rr)+1e-6; n,B,A=entropy_counts(rr,r)
    se=-np.log((A+.5)/(B+1.))
    return (float(se),float(se+np.log(2*r)-np.log(np.mean(rr)))), (len(rr),n,B,A,A==0 or B==0)


def safe_corr(x,y):
    return corr(x,y) if len(x)>=2 else 0.


def continuity_features(rr, team):
    """Recalculate sequence-dependent features only when the original mask removes an interval.
    Keep the team's SD2 variance expression (M07 is a separate test). Non-sequential
    summaries and baseline features are not altered. Undefined sequential quantities
    return zero (Lorenz origin=1 for no pairs), following existing conventions.
    """
    rr=np.asarray(rr,float); valid=(rr>.2)&(rr<3.); kept=rr[valid]
    if len(kept)<4 or valid.all(): return None
    med=np.median(kept); pair=valid[:-1]&valid[1:]; left=rr[:-1][pair]; right=rr[1:][pair]
    raw_d=np.diff(rr); d=raw_d[pair]
    if len(d):
        sd1=np.std(d)/np.sqrt(2); sd2=np.sqrt(max(2*np.var(kept)-np.var(d)/2,1e-12))
        dmed=np.median(abs(d))/med; f10=np.mean(abs(d)>.1*med); f20=np.mean(abs(d)>.2*med)
    else: sd1=sd2=dmed=f10=f20=0.
    r=.2*np.std(kept)+1e-6; n,B,A=entropy_counts(rr,r,valid)
    se=(-np.log(A/B) if A and B else np.log(n*(n-1)/2) if n>=2 else 0.)
    cosen=se+np.log(2*r)-np.log(np.mean(kept))
    triple=valid[:-2]&valid[1:-1]&valid[2:]
    dl=raw_d[:-1][triple]; dr=raw_d[1:][triple]
    if len(dl):
        pts=np.column_stack([dl,dr]); cells=np.floor(pts/.04).astype(int)
        occupied=len({tuple(c) for c in cells})/len(cells); origin=np.mean(np.all(abs(pts)<.02,axis=1))
        tp=np.mean(dl*dr<0)
    else: occupied=tp=0.; origin=1.
    # Local medians stay within each contiguous valid segment.
    runs=np.split(np.flatnonzero(valid),np.flatnonzero(np.diff(np.flatnonzero(valid))>1)+1)
    flags=[]
    for run in runs:
        v=rr[run]
        for j in range(len(v)-1):
            local=np.median(v[max(0,j-4):j+5]); flags.append(v[j]<.85*local and v[j+1]>1.10*local)
    prem=float(np.mean(flags)) if flags else 0.
    return team._finite([sd1,sd2,sd1/sd2 if sd2 else 0.,dmed,f10,f20,se,cosen,occupied,origin,
                         safe_corr(dl,dr),safe_corr(left,right),tp,prem])


def self_test():
    # The original nearest-neighbour count gives 4/3 for this example.
    assert np.isclose(one_to_one([0,60],[30],45),2/3)
    assert one_to_one([0,60],[30],45)==one_to_one([30],[0,60],45)
    assert one_to_one([],[],45)==1 and one_to_one([],[10],45)==0
    assert one_to_one([0,100],[0,100],1)==1
    fs=300; t=(np.arange(225)-90)/fs
    def wave(s): return np.exp(-.5*(t/s)**2)
    narrow=energy_width(wave(.012),90,fs); wide=energy_width(wave(.035),90,fs)
    assert 0<narrow<wide<=240
    assert energy_width(np.zeros(225),90,fs)==0
    assert np.isclose(corr([1,2,3],[1,2,3]),1) and corr([1,1],[1,2])==0
    rr=np.array([.5,1.0,.6,.9]); sd2,ratio=direct_poincare(rr)
    assert np.isclose(sd2,np.std((rr[:-1]+rr[1:])/np.sqrt(2)))
    assert np.isfinite(ratio) and direct_poincare([.5,.6]) is None
    n,B,A=entropy_counts([.8,.8,.8,.8],.01); assert (n,B,A)==(3,3,3)
    n,B,A=entropy_counts([.8,.8,4.,.8,.8],.01,[1,1,0,1,1]); assert (n,B,A)==(2,1,1)
    v,diag=regularised_entropy([.4,.7,1.1,1.6]); assert np.isclose(v[0],np.log(2)) and diag[-1]
    assert regularised_entropy([.5,.6])[0] is None
    from types import SimpleNamespace
    team=SimpleNamespace(_finite=lambda v: np.nan_to_num(v))
    assert continuity_features([.8,.81,.82,.83],team) is None
    v=continuity_features([.8,.82,4.,.65,.67],team); assert np.isclose(v[0],0) and np.isclose(v[3],.02/.735)
    print(f'Self-tests passed: bSQI=2/3; narrow/wide energy width={narrow:.1f}/{wide:.1f} ms; direct SD2={sd2:.6f} s.')


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--data',default='data_cache/ecg_cinc2017')
    ap.add_argument('--tag',default='miguela_improvements431')
    ap.add_argument('--only',nargs='+',choices=list(PLAN),default=['M02'])
    ap.add_argument('--jobs',type=int,default=-1)
    ap.add_argument('--self-test',action='store_true')
    args=ap.parse_args()
    if args.self_test: self_test(); return
    if Path(args.tag).name!=args.tag or args.tag in ('','.','..'): ap.error('Use a simple tag.')
    if 'holdout' in args.data.lower(): ap.error('Training data only.')
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    from harness import Harness,ROOT,save
    import ecg_team as team
    from ecg_cinc2017 import _rpeaks
    import sklearn,scipy
    root=Path(ROOT)
    out=root/'results'/args.tag/'feature_improvements'
    out.mkdir(parents=True,exist_ok=True)
    # Separate cache avoids contaminating existing team features. H.run itself is unchanged.
    class MatrixHarness(Harness):
        override=None
        def features(self,cfg):
            if self.override is not None: return self.override
            return super().features(cfg)
    H=MatrixHarness(args.data,cache_dir=str(out/'reference_cache'),n_jobs=args.jobs)
    if len(set(H.groups))!=len(H.groups): raise ValueError('Expected one row per unique recording.')
    H.trk.assert_no_holdout(H.recs)
    try: commit=subprocess.check_output(['git','rev-parse','--short','HEAD'],cwd=root,text=True).strip()
    except (OSError,subprocess.CalledProcessError): commit='unknown'
    def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
    manifest={'version':VERSION,'commit':commit,'data':str(Path(args.data).resolve()),
              'fingerprint':str(H.fingerprint),'counts':H.counts,'ordered_records_sha256':hashlib.sha256('\n'.join(map(str,H.groups)).encode()).hexdigest(),
              'python':platform.python_version(),'numpy':np.__version__,'scipy':scipy.__version__,'sklearn':sklearn.__version__,
              'script_sha256':sha(__file__),'team_sha256':sha(team.__file__),'harness_sha256':sha(Path(__file__).with_name('harness.py'))}
    mp=out/'manifest.json'
    if mp.exists() and json.loads(mp.read_text())!=manifest:
        raise ValueError('Existing tag has a different dataset/code/environment. Choose a new --tag.')
    mp.write_text(json.dumps(manifest,indent=2))
    requested=list(dict.fromkeys(args.only))
    for ref in dict.fromkeys(PLAN[i][0] for i in requested):
        ids=[i for i in requested if PLAN[i][0]==ref]; cfg=CFG[ref]
        H.override=None; X,names=H.features(cfg); X=np.asarray(X,float); names=list(names)
        assert X.shape==(len(H.y),len(names))
        matrices={i:X.copy() for i in ids}; idx={n:j for j,n in enumerate(names)}
        changed_cols={'M01':['bsqi'],'M02':['qrs_width_ms'],'M03':['beat_corr_mean','beat_corr_p10'],
                      'M04':['beat_corr_mean','beat_corr_p10'],'M05':CONTINUITY_NAMES,'M06':['sampen_rr','cosen'],'M07':['poincare_sd2','poincare_ratio']}
        track=team.ECGTeamTrack(cfg=cfg)
        entropy_diag=[]
        for k,r in enumerate(H.recs):
            rec=track.preprocess(r,cfg); x=rec.epochs['ecg'][0]; fs=rec.fs
            pk=team.rpeaks_pan_tompkins(x,fs); rr=np.diff(pk)/fs
            if 'M01' in ids:
                simple=_rpeaks(x,fs); tol=int(.15*fs)
                original=team._match_fraction(pk,simple,tol)
                if not np.isclose(original,X[k,idx['bsqi']],rtol=1e-7,atol=1e-9):
                    raise RuntimeError(f'bSQI reference mismatch: {r.group}')
                matrices['M01'][k,idx['bsqi']]=one_to_one(pk,simple,tol)
            if 'M05' in ids or 'M06' in ids:
                orig=team.rr_features(rr)
                if not np.allclose(orig,X[k,[idx[n] for n in team.RR_NAMES]],rtol=1e-7,atol=1e-9):
                    raise RuntimeError(f'RR reference mismatch: {r.group}')
                if 'M05' in ids:
                    v=continuity_features(rr,team)
                    if v is not None: matrices['M05'][k,[idx[n] for n in CONTINUITY_NAMES]]=v
                if 'M06' in ids:
                    v,diag=regularised_entropy(rr)
                    if v is not None:
                        # Verify our match counts reproduce the team's original estimator.
                        l,n,B,A,fallback=diag
                        old=(-np.log(A/B) if A and B else np.log(n*(n-1)/2))
                        assert np.isclose(old,orig[team.RR_NAMES.index('sampen_rr')])
                        matrices['M06'][k,[idx['sampen_rr'],idx['cosen']]]=v
                    entropy_diag.append([r.group,H.y[k],*diag])
            if 'M07' in ids:
                orig=team.rr_features(rr); j=team.RR_NAMES.index('poincare_sd2')
                if not np.isclose(orig[j],X[k,idx['poincare_sd2']],rtol=1e-7,atol=1e-9):
                    raise RuntimeError(f'RR reference mismatch: {r.group}')
                v=direct_poincare(rr)
                if v is not None: matrices['M07'][k,[idx['poincare_sd2'],idx['poincare_ratio']]]=v
            if any(i in ids for i in ('M02','M03','M04')):
                beats,tpl,a=template_parts(x,pk,fs,team)
                if beats is not None:
                    # Confirm the reference feature matrix uses identical template processing.
                    c0=[corr(bt,tpl) for bt in beats]
                    if not np.isclose(np.mean(c0),X[k,idx['beat_corr_mean']],rtol=1e-7,atol=1e-9):
                        raise RuntimeError(f'Morphology reference mismatch: {r.group}')
                    if 'M02' in ids: matrices['M02'][k,idx['qrs_width_ms']]=energy_width(tpl,a,fs)
                    if 'M03' in ids:
                        h=int(round(.08*fs)); sl=slice(a-h,a+h+1)
                        cc=[corr(bt[sl],tpl[sl]) for bt in beats]
                        matrices['M03'][k,[idx['beat_corr_mean'],idx['beat_corr_p10']]]=[np.mean(cc),np.percentile(cc,10)]
                    if 'M04' in ids:
                        cc=[corr(bt,np.median(np.delete(beats,j,axis=0),axis=0)) for j,bt in enumerate(beats)]
                        matrices['M04'][k,[idx['beat_corr_mean'],idx['beat_corr_p10']]]=[np.mean(cc),np.percentile(cc,10)]
            if (k+1)%500==0: print(f'Feature alternatives: {k+1}/{len(H.recs)}')
        if 'M06' in ids:
            with (out/'M06_entropy_diagnostics.csv').open('w',newline='') as f:
                w=csv.writer(f); w.writerow(['record','label','rr_retained','eligible_templates','B_matches','A_matches','original_fallback']); w.writerows(entropy_diag)
        H.override=(X,names); base=H.run(cfg,name=f'{ref} reference (fresh CV)'); base.update({'id':ref,'manifest':manifest})
        save(base,str(out/f'{ref}_reference.json'))
        for i in ids:
            Y=matrices[i]; cols=[idx[n] for n in changed_cols[i]]
            unchanged=[j for j in range(len(names)) if j not in cols]
            assert np.array_equal(X[:,unchanged],Y[:,unchanged]) and np.isfinite(Y).all()
            H.override=(Y,names); res=H.run(cfg,name=f'{i} {PLAN[i][1]}'); v=H.compare(res,base)
            res.update({'id':i,'ref':ref,'hypothesis':PLAN[i][1],'replaced_features':changed_cols[i],
                        'vs_ref':v,'manifest':manifest,'changed_records':int(np.any(~np.isclose(X[:,cols],Y[:,cols]),axis=1).sum())})
            save(res,str(out/f'{i}.json'))
            with (out/f'{i}_feature_changes.csv').open('w',newline='') as f:
                w=csv.writer(f); w.writerow(['record','label']+[z for n in changed_cols[i] for z in (n+'_original',n+'_alternative')])
                for k in range(len(Y)): w.writerow([H.groups[k],H.y[k]]+[z for j in cols for z in (X[k,j],Y[k,j])])
            print(f"    vs {ref}: delta {v['delta']:+.3f}, SE {v['se']:.3f}, noise floor {v['noise_floor']:.3f}, wins {v['wins']}/{v['n']} -> {v['verdict']}")
    lines=['# Independent feature experiments (training only)','',f'Code commit: {commit}; records: {len(H.y)}; class counts: {H.counts}.','',
           '| ID | Reference | Macro-F1 (SD) | Delta | SE | Noise floor | Wins | F1 N/A/O/~ | Verdict |','|---|---|---:|---:|---:|---:|---:|---|---|']
    for i in PLAN:
        p=out/f'{i}.json'
        if not p.exists(): continue
        r=json.loads(p.read_text()); m=r['mean']; v=r['vs_ref']; b=json.loads((out/f"{r['ref']}_reference.json").read_text())
        f1='/'.join(f'{m["f1_"+c]:.3f}' for c in ('N','A','O','~'))
        lines.append(f"| {i} | {r['ref']} {b['mean']['macro_f1']:.3f} | {m['macro_f1']:.3f} ({r['sd']['macro_f1']:.3f}) | {v['delta']:+.3f} | {v['se']:.3f} | {v['noise_floor']:.3f} | {v['wins']}/{v['n']} | {f1} | {v['verdict']} |")
    (out/'comparison.md').write_text('\n'.join(lines)+'\n')
    print(f'Wrote {out / "comparison.md"}')

if __name__=='__main__': main()
