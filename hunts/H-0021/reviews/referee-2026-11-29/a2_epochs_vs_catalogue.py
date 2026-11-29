"""Referee attack 2 (empirical half): on the E1 stars, where DR3 transits exist, compare what the catalogue says about
scatter and counts with what the transits say. Own code. Reads work/epochs/*.csv (the investigators' VizieR downloads;
ten are refetched independently in a3_refetch.py)."""
import numpy as np, pandas as pd, warnings
from pathlib import Path
from scipy import stats as sps
warnings.filterwarnings("ignore")
H = Path(__file__).resolve().parents[2]; W = H/"work"
def rstd(x):
    x=np.asarray(x,float); x=x[np.isfinite(x)]; return 1.4826*np.median(np.abs(x-np.median(x)))
e=pd.read_csv(W/"e1_stars.csv",dtype={"source_id":"int64"}); e=e[e.status=="ok"]
s=pd.read_parquet(W/"stars.parquet",columns=["source_id","s3","s2","sigma_phot","phot_g_mean_flux","dr2_phot_g_mean_flux","phot_g_mean_mag","dr2_phot_g_mean_mag","c","matched_transits","dr2_matched_observations"])
e=e.merge(s,on="source_id")
T=2334.0
rows=[]
for x in e.itertuples():
    d=pd.read_csv(W/"epochs"/f"{x.source_id}.csv"); d=d[np.isfinite(d.FG)&(d.FG>0)]
    a=d[d.TimeG<=T]
    if len(a)<8 or len(d)-len(a)<8: continue
    F=d.FG.to_numpy(); Fa=a.FG.to_numpy()
    mag=-2.5*np.log10(F)
    r_un=-2.5*np.log10(F.mean()/Fa.mean())
    w=1/d.e_FG.to_numpy()**2; wa=1/a.e_FG.to_numpy()**2
    r_w=-2.5*np.log10((w*F).sum()/w.sum()/((wa*Fa).sum()/wa.sum()))
    wp=1/F; wpa=1/Fa   # photon-noise weights: var ~ flux
    r_p=-2.5*np.log10((wp*F).sum()/wp.sum()/((wpa*Fa).sum()/wpa.sum()))
    r_med=-2.5*np.log10(np.median(F)/np.median(Fa))
    # mean flux of all transits vs catalogue flux: which mean does the catalogue resemble?
    off_un=-2.5*np.log10(F.mean()/x.phot_g_mean_flux); off_p=-2.5*np.log10(((wp*F).sum()/wp.sum())/x.phot_g_mean_flux); off_med=-2.5*np.log10(np.median(F)/x.phot_g_mean_flux)
    off2_un=-2.5*np.log10(Fa.mean()/x.dr2_phot_g_mean_flux)
    A_ep=1.0857*F.std()/F.mean(); A_ep_rob=1.0857*rstd(F)/np.median(F)
    rows.append(dict(source_id=x.source_id,r=x.r,q=x.q,clean=x.clean,G=x.G,r_theirs=x.r_epoch,r_un=r_un,r_w=r_w,r_p=r_p,r_med=r_med,off_un=off_un,off_p=off_p,off_med=off_med,off2_un=off2_un,
        A_ep=A_ep,A_ep_rob=A_ep_rob,A_cat=np.sqrt(max(x.s3**2-x.sigma_phot**2,0)),s3=x.s3,s2=x.s2,sp=x.sigma_phot,n1=len(a),nt=len(d),n2c=x.n2_cat,n3c=x.n3_cat,mt3=x.matched_transits,mt2=x.dr2_matched_observations,
        n_first_dr3era=len(a)))
u=pd.DataFrame(rows); u.to_csv(Path(__file__).parent/"a2_epochs_vs_catalogue.csv",index=False)
print("stars",len(u),"max |my r_un - their r_epoch|",np.abs(u.r_un-u.r_theirs).max())
for c in ("r_un","r_w","r_p","r_med"):
    big=u[u[c].abs()>0.005]
    print(f"{c}: rho(r,{c})={sps.spearmanr(u.r,u[c]).statistic:.3f}  sign agree |x|>5mmag: {(np.sign(big.r)==np.sign(big[c])).mean():.3f} (n={len(big)})  robust scatter of r-x: {1e3*rstd(u.r-u[c]):.2f} mmag")
print("catalogue DR3 mean vs transit means (mmag, median / robust sd): unweighted %.2f/%.2f  1/F-weighted %.2f/%.2f  median %.2f/%.2f"%(1e3*u.off_un.median(),1e3*rstd(u.off_un),1e3*u.off_p.median(),1e3*rstd(u.off_p),1e3*u.off_med.median(),1e3*rstd(u.off_med)))
print("  rho(off_un, A_ep) = %.3f ; for A_ep>0.05: median off_un %.2f mmag, off_p %.2f"%(sps.spearmanr(u.off_un,u.A_ep).statistic,1e3*u.off_un[u.A_ep>0.05].median(),1e3*u.off_p[u.A_ep>0.05].median()))
# scatter: catalogue-inferred A vs transit rms
u["ratioA"]=u.A_cat/u.A_ep; u["ratioArob"]=u.A_cat/u.A_ep_rob
print("A_cat/A_epoch(rms) quantiles 5,25,50,75,95:",np.round(np.nanquantile(u.ratioA,[.05,.25,.5,.75,.95]),2))
print("A_cat/A_epoch(robust) quantiles:",np.round(np.nanquantile(u.ratioArob,[.05,.25,.5,.75,.95]),2))
print("frac A_cat < 0.7 A_epoch:",(u.ratioA<0.7).mean()," frac A_cat<0.5 A_ep:",(u.ratioA<0.5).mean())
# counts
u["k_cat"]=np.sqrt((u.n3c-u.n2c)/u.n2c); u["k_ep"]=np.sqrt((u.nt-u.n1)/u.n1)
print("sqrt((n3-n2)/n2): cat/epoch quantiles",np.round(np.quantile(u.k_cat/u.k_ep,[.05,.25,.5,.75,.95]),3))
print("n_obs per matched transit DR3 median %.2f (5-95%%: %s), DR2 %.2f (%s)"%((u.n3c/u.mt3).median(),np.round(np.quantile(u.n3c/u.mt3,[.05,.95]),2),(u.n2c/u.mt2).median(),np.round(np.quantile(u.n2c/u.mt2,[.05,.95]),2)))
print("epoch transits/ (n3c/9) median",(u.nt/(u.n3c/9)).median(), " first-part transits/(n2c/9)",(u.n1/(u.n2c/9)).median(), "5-95%",np.round(np.quantile(u.n1/(u.n2c/9),[.05,.95]),2))
# exact bound with epochs: |r_un| <= A_ep*k_ep (approximately, in mag) ; q from epochs
u["q_ep"]=u.r_un/(u.A_ep*u.k_ep); print("max |q_epoch| (must be <=1 up to mag/flux nonlinearity):",u.q_ep.abs().max())
u["q_cat_true"]=u.r/(u.A_ep*u.k_ep)
imp=u[u.q.abs()>1.43]; print("catalogue-'impossible' (|q|>1.43):",len(imp)," of these with r possible given the TRANSIT scatter (|r|<=A_ep k_ep):",(imp.q_cat_true.abs()<=1).sum(),"  median A_cat/A_ep:",round(imp.ratioA.median(),2), " sign agree:",(np.sign(imp.r)==np.sign(imp.r_un)).mean())
imp2=u[(u.q.abs()>1.43)&(u.r.abs()>0.005)]; print(" ... and |r|>5mmag:",len(imp2),"possible given transit scatter:",(imp2.q_cat_true.abs()<=1).sum(),"sign agree",(np.sign(imp2.r)==np.sign(imp2.r_un)).mean(), "frac r>0", (imp2.r>0).mean())
pos=u[(u.q.abs()<=1.43)&(u.r.abs()>0.005)]; print("possible & |r|>5:",len(pos),"sign agree",(np.sign(pos.r)==np.sign(pos.r_un)).mean(),"median r_un/r",np.median(pos.r_un/pos.r))
for lo,hi in ((0,.2),(.2,.4),(.4,.6),(.6,1.0),(1.0,1.43),(1.43,99)):
    y=u[(u.r.abs()>0.005)&(u.q.abs()>=lo)&(u.q.abs()<hi)]
    print(f"  |r|>5 & |q| {lo}-{hi}: n={len(y)} sign={(np.sign(y.r)==np.sign(y.r_un)).mean():.2f} med r_ep/r={np.median(y.r_un/y.r):.2f} medA_cat/A_ep={y.ratioA.median():.2f}")
# is q(cat) close to q(epoch)?
ok=u[np.isfinite(u.q)]
print("rho(q_cat,q_epoch)=%.3f ; rho(|q_cat|,|q_ep|)=%.3f"%(sps.spearmanr(ok.q,ok.q_ep).statistic,sps.spearmanr(ok.q.abs(),ok.q_ep.abs()).statistic))
# persistence proxy inside DR3: does |q| predict anything beyond r?  (none available: DR3 ends at the DR3 cutoff)
# 12-13 mag
print("by G: robust scatter r - r_un (mmag):",{k:round(1e3*rstd(v.r-v.r_un),2) for k,v in u.groupby(np.floor(u.G))})
print("r - r_un vs A_ep: rho(|r-r_un|,A_ep)=%.3f"%sps.spearmanr((u.r-u.r_un).abs(),u.A_ep).statistic)
