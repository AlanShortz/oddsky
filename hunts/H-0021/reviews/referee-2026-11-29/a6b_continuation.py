"""Referee attack 6, second half: a persistence statistic that does not share a baseline with r.
cont = mean(after T3) - mean(T2..T3]; agreement of sign(cont) with sign(r4). Also arm composition and E1 transfer."""
import numpy as np, pandas as pd
from pathlib import Path
H=Path(__file__).resolve().parents[2]
rng=np.random.default_rng(11); T0,T2,T3,T4=56863.0,57531.0,57901.0,58868.9
def drw(t,tau,sd):
    x=np.empty(len(t)); x[0]=rng.normal(0,sd)
    for i in range(1,len(t)):
        a=np.exp(-(t[i]-t[i-1])/tau); x[i]=a*x[i-1]+rng.normal(0,sd*np.sqrt(1-a*a))
    return x
W={"white 10 mmag":lambda t:rng.normal(0,0.010,len(t)),"heavy-tailed white":lambda t:0.010*rng.standard_t(3,len(t)),
"DRW tau=30 d":lambda t:drw(t,30,0.015),"DRW tau=300 d":lambda t:drw(t,300,0.015),"DRW tau=3000 d":lambda t:drw(t,3000,0.015),
"sine P=900 d":lambda t:0.02*np.sin(2*np.pi*t/900+rng.uniform(0,6.28)),"sine P=2500 d":lambda t:0.02*np.sin(2*np.pi*t/2500+rng.uniform(0,6.28)),
"step at a random time":lambda t:0.02*(t>rng.uniform(T0,T4)),"step at the DR2 boundary":lambda t:0.02*(t>T2),"linear trend":lambda t:rng.normal(0,0.02)*(t-T0)/365.25,
"excursion in the added year only":lambda t:0.03*((t>T2)&(t<=T3))}
print(f"{'world':36s} | selected |r4|>5 mmag:  n   late-agree  cont-agree | slow-arm q: n late cont | fast-arm q: n late cont")
for name,fn in W.items():
    R=[]
    for i in range(20000 if "white" in name else 6000):
        t=np.sort(rng.uniform(T0,T4,55)); m=fn(t)+rng.normal(0,0.0015,55); a=t<=T2; b=(t>T2)&(t<=T3); c=t>T3
        if a.sum()<8 or b.sum()<4 or c.sum()<8: continue
        r4=m[a|b].mean()-m[a].mean(); A=m[a|b].std(); q=r4/(A*np.sqrt(b.sum()/a.sum()))
        R.append((r4,m[c].mean()-m[a].mean(),m[c].mean()-m[b].mean(),q))
    r,l,ct,q=np.array(R).T; big=np.abs(r)>0.005; sl=big&(np.abs(q)>=0.6)&(np.abs(q)<=1.2); fa=big&(np.abs(q)<0.5)
    f=lambda s:(f"{s.sum():5d} {np.mean(np.sign(l[s])==np.sign(r[s])):.2f} {np.mean(np.sign(ct[s])==np.sign(r[s])):.2f}" if s.sum()>=20 else f"{s.sum():5d}  n/a  n/a")
    print(f"{name:36s} | {f(big):>48s} | {f(sl):>22s} | {f(fa):>22s}")
t=pd.read_csv(H/"predictions/dr4_targets.csv")
sl=t[t.arm=="slow"]; print("slow arm drawn: |q| in [0.6,1.0):",(sl.q.abs()<1.0).sum()," in [1.0,1.2]:",(sl.q.abs()>=1.0).sum(), " r>0 fraction by slice:", round((sl[sl.q.abs()<1].r>0).mean(),3), round((sl[sl.q.abs()>=1].r>0).mean(),3))
for arm,x in t.groupby("arm"):
    dn=(x.phot_g_n_obs-x.dr2_phot_g_n_obs); print(arm,"added CCD obs: min",dn.min(),"median",dn.median()," stars with added/8.4 < 4 transits:",(dn/8.4<4).sum()," <5:",(dn/8.4<5).sum(), " n2/8.7<8:",(x.dr2_phot_g_n_obs/8.7<8).sum(), "|r| quantiles mmag",np.round(1e3*np.quantile(x.r.abs(),[.1,.5,.9]),1), "s3/sigma_phot median",round((x.s3/x.sigma_phot).median(),2))
imp=t[t.arm=="impossible"]; print("impossible drawn: q NaN (no detectable excess scatter):",imp.q.isna().sum(),"; |q|>1.43:",(imp.q.abs()>1.43).sum())
# E1 transfer: what the E1 variables would give for arm-like selections (|r|>5 mmag; z not required there)
u=pd.read_csv(Path(__file__).parent/"a2_epochs_vs_catalogue.csv"); u=u[u.r.abs()>0.005]
ag=lambda x: (len(x), round((np.sign(x.r)==np.sign(x.r_un)).mean(),3), round(np.median(x.r_un/x.r),2))
print("E1 analogue  slow(0.6-1.2):",ag(u[u.q.abs().between(0.6,1.2)])," slow restricted to 0.6-1.0:",ag(u[(u.q.abs()>=0.6)&(u.q.abs()<1.0)])," 1.0-1.2:",ag(u[(u.q.abs()>=1.0)&(u.q.abs()<=1.2)])," fast(<0.5):",ag(u[u.q.abs()<0.5])," impossible(>1.43):",ag(u[u.q.abs()>1.43]))
