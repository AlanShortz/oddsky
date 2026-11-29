"""Referee attack 4: is the |q| trend in T3 robust / trivial? Own code; own ASAS-SN reduction variants."""
import numpy as np, pandas as pd, warnings
from pathlib import Path
from scipy import stats as sps
warnings.filterwarnings("ignore")
H = Path(__file__).resolve().parents[2]; W = H/"work"
def rstd(x):
    x=np.asarray(x,float); return 1.4826*np.median(np.abs(x-np.median(x)))
t=pd.read_csv(W/"t3_stars.csv",dtype={"source_id":"int64"})
s=pd.read_parquet(W/"stars.parquet",columns=["source_id","q","phot_variable_flag","s3","sigma_phot","phot_g_mean_mag","bp_rp","phot_g_n_obs","dr2_phot_g_n_obs","clean"])
g=t.merge(s,on="source_id"); g=g[(g.arm!="control")&g.usable].copy()
print("usable",len(g),"flagged",(g.phot_variable_flag=="VARIABLE").sum(),"q finite",np.isfinite(g.q).sum(), "q NaN agree:", g[g.q.isna()].agree.mean() if g.q.isna().any() else None)
g=g[np.isfinite(g.q)].copy(); g["aq"]=g.q.abs(); g["ar"]=g.r.abs(); g["snr"]=g.ar/g.se_ground; g["A"]=np.sqrt(g.s3**2-g.sigma_phot**2)
def tab(x,edges,label):
    print(label)
    for lo,hi in zip(edges[:-1],edges[1:]):
        y=x[(x.aq>=lo)&(x.aq<hi)]
        if len(y): 
            ci=sps.binomtest(int(y.agree.sum()),len(y)).proportion_ci(0.9)
            print(f"   {lo:.2f}-{hi:.2f} n={len(y):3d} agree={y.agree.mean():.2f} [{ci.low:.2f},{ci.high:.2f}] med ground/gaia={np.median(y.r_ground/y.r):+.2f} med|r|={1e3*y.ar.median():.0f} med se={1e3*y.se_ground.median():.1f} med snr={y.snr.median():.0f} medG={y.G.median():.2f}")
tab(g,[0,.2,.4,.6,1,99],"README bins")
tab(g,[0,.3,.5,.7,.9,99],"shifted bins")
tab(g,list(np.quantile(g.aq,[0,.2,.4,.6,.8]))+[99],"quintiles")
tab(g,[0,.25,.5,.75,1.0,1.43,99],"quarter bins")
print("correlations: rho(|q|,|r|)=%.2f rho(|q|,G)=%.2f rho(|q|,snr)=%.2f rho(|q|,A)=%.2f rho(|q|,se)=%.2f rho(agree,|r|)=%.2f rho(agree,snr)=%.2f rho(agree,A)=%.2f rho(agree,|q|)=%.2f"%tuple(sps.spearmanr(a,b).statistic for a,b in [(g.aq,g.ar),(g.aq,g.G),(g.aq,g.snr),(g.aq,g.A),(g.aq,g.se_ground),(g.agree,g.ar),(g.agree,g.snr),(g.agree,g.A),(g.agree,g.aq)]))
# restricted
tab(g[g.se_ground<0.003],[0,.4,.6,1,99],"se_ground < 3 mmag")
tab(g[g.snr>10],[0,.4,.6,1,99],"|r|/se > 10")
tab(g[g.snr>20],[0,.4,.6,1,99],"|r|/se > 20")
tab(g[g.phot_variable_flag!="VARIABLE"],[0,.4,.6,99],"NOT flagged by DR3")
tab(g[g.phot_variable_flag=="VARIABLE"],[0,.2,.4,.6,1,99],"flagged only")
tab(g[g.cameras==1],[0,.4,.6,1,99],"one camera"); tab(g[g.cameras>1],[0,.4,.6,1,99],"2+ cameras")
tab(g[g.arm=="faded"],[0,.4,.6,1,99],"faded arm (r>0)"); tab(g[g.arm=="brightened"],[0,.4,.6,1,99],"brightened arm")
# within |r| terciles
for k,x in g.groupby(pd.qcut(g.ar,3)): tab(x,[0,.4,.6,99],f"|r| tercile {k}")
for k,x in g.groupby(pd.qcut(g.A,3)): tab(x,[0,.4,.6,99],f"A tercile {k}")
# logistic regression
class _M: pass
class sm:
    @staticmethod
    def add_constant(X): return X.assign(const=1.0)
    @staticmethod
    def Logit(y,X):
        class L:
            def fit(self,disp=0):
                Xa=X.to_numpy(float); ya=np.asarray(y,float); b=np.zeros(Xa.shape[1])
                for _ in range(100):
                    pr=1/(1+np.exp(-Xa@b)); Wd=pr*(1-pr); Hm=Xa.T@(Xa*Wd[:,None]); b=b+np.linalg.solve(Hm,Xa.T@(ya-pr))
                pr=1/(1+np.exp(-Xa@b)); cov=np.linalg.inv(Xa.T@(Xa*(pr*(1-pr))[:,None])); se=np.sqrt(np.diag(cov))
                m=_M(); m.params=pd.Series(b,index=X.columns); m.pvalues=pd.Series(2*sps.norm.sf(np.abs(b/se)),index=X.columns); m.llf=float((ya*np.log(pr)+(1-ya)*np.log(1-pr)).sum()); return m
        return L()
X=pd.DataFrame({"aq":g.aq.clip(upper=1.0),"logr":np.log10(g.ar),"logsnr":np.log10(g.snr),"G":g.G,"logA":np.log10(g.A)})
for cols in (["aq"],["logA"],["logsnr"],["aq","logr"],["aq","logsnr","G"],["aq","logA"],["logr","logA"],["aq","logr","logsnr","G"],["aq","logA","logsnr"]):
    try:
        m=sm.Logit(g.agree.astype(float),sm.add_constant(X[cols])).fit(disp=0); print("logit",cols,{c:(round(m.params[c],2),round(m.pvalues[c],4)) for c in cols}, "llf",round(m.llf,1))
    except Exception as e: print("logit failed",cols,e)
# classes
c=pd.read_csv(W/"classes.csv",dtype={"source_id":"int64"}); gc=g.merge(c,on="source_id",how="left"); gc["cls"]=gc.best_class_name.fillna("none")
print(gc.groupby("cls").agg(n=("agree","size"),agree=("agree","mean"),medq=("aq","median"),medr=("ar","median")).round(3))
for cls in ("LPV","ECL","RR"):
    x=gc[gc.cls==cls]
    if len(x)>10: tab(x,[0,.4,.6,99],f"class {cls} only")
tab(gc[~gc.cls.isin(["ECL","RR","CEP"])],[0,.2,.4,.6,1,99],"excluding ECL, RR, CEP")
# own ground reduction variants
T0,T2,T3=56863.4,57531.0,57901.0
def gd(df,variant):
    v=df[(df.flag=="")&(df.band=="V")&df.t_mjd.between(T0,T3)]
    parts=[]
    cams=[(None,v)] if variant=="pooled" else list(v.groupby("camera"))
    for _,cdf in cams:
        if variant=="pooled":
            cdf=cdf.assign(mag=cdf.mag-cdf.groupby("camera").mag.transform("median"))
        night=cdf.assign(n=np.floor(cdf.t_mjd)).groupby("n").mag.median()
        if variant!="noclip" and len(night)>3:
            night=night[np.abs(night-night.median())<5*max(rstd(night.to_numpy()),1e-3)]
        a=night[night.index<=T2]
        if len(a)<15 or len(night)-len(a)<8: continue
        sd=night.std() if variant=="noclip" else rstd(night.to_numpy())
        parts.append((night.mean()-a.mean(), sd*np.sqrt(1/len(a)-1/len(night)), len(night)))
    if not parts: return np.nan,np.nan
    d,e,n=map(np.array,zip(*parts))
    if variant=="bestcam":
        i=n.argmax(); return d[i],e[i]
    w=1/np.maximum(e,1e-4)**2; return (w*d).sum()/w.sum(), 1/np.sqrt(w.sum())
for variant in ("percam","noclip","bestcam","pooled"):
    rows=[]
    for x in g.itertuples():
        f=W/"asassn"/f"{x.source_id}.parquet"
        if not f.exists(): rows.append((np.nan,np.nan)); continue
        rows.append(gd(pd.read_parquet(f),variant))
    rg,se=map(np.array,zip(*rows)); y=g.assign(r_ground=rg,se_ground=se); y=y[np.isfinite(y.r_ground)&(y.se_ground<0.4*y.ar)].copy(); y["agree"]=np.sign(y.r_ground)==np.sign(y.r); y["snr"]=y.ar/y.se_ground
    if variant=="percam": print("my percam vs theirs: max diff", np.nanmax(np.abs(rg-g.r_ground.to_numpy())))
    print(f"variant {variant}: usable {len(y)} agree {y.agree.mean():.3f}")
    tab(y,[0,.2,.4,.6,1,99],f"  variant {variant}")
