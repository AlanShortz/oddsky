"""Referee attack 6, third part: median(late / r4) among stars selected with |r4| > 5 mmag, per world.
White noise gives about 1 (shared DR2-era mean); a step that lasts gives (Na+Nb)/Nb, about 2.8; a trend more."""
import numpy as np
rng=np.random.default_rng(13); T0,T2,T3,T4=56863.0,57531.0,57901.0,58868.9
def drw(t,tau,sd):
    x=np.empty(len(t)); x[0]=rng.normal(0,sd)
    for i in range(1,len(t)):
        a=np.exp(-(t[i]-t[i-1])/tau); x[i]=a*x[i-1]+rng.normal(0,sd*np.sqrt(1-a*a))
    return x
W={"white 10 mmag":lambda t:rng.normal(0,0.010,len(t)),"heavy-tailed white":lambda t:0.010*rng.standard_t(3,len(t)),
"DRW tau=30 d":lambda t:drw(t,30,0.015),"DRW tau=300 d":lambda t:drw(t,300,0.015),"DRW tau=3000 d":lambda t:drw(t,3000,0.015),
"sine P=900 d":lambda t:0.02*np.sin(2*np.pi*t/900+rng.uniform(0,6.28)),"sine P=1500 d":lambda t:0.02*np.sin(2*np.pi*t/1500+rng.uniform(0,6.28)),"sine P=2500 d":lambda t:0.02*np.sin(2*np.pi*t/2500+rng.uniform(0,6.28)),
"step at a random time":lambda t:0.02*(t>rng.uniform(T0,T4)),"step at the DR2 boundary":lambda t:0.02*(t>T2),"linear trend":lambda t:rng.normal(0,0.02)*(t-T0)/365.25,
"excursion in the added year only":lambda t:0.03*((t>T2)&(t<=T3))}
for name,fn in W.items():
    R=[]
    for i in range(30000 if "white" in name else 6000):
        t=np.sort(rng.uniform(T0,T4,55)); m=fn(t)+rng.normal(0,0.0015,55); a=t<=T2; b=(t>T2)&(t<=T3); c=t>T3
        if a.sum()<8 or b.sum()<4 or c.sum()<8: continue
        r4=m[a|b].mean()-m[a].mean(); A=m[a|b].std(); R.append((r4,m[c].mean()-m[a].mean(),r4/(A*np.sqrt(b.sum()/a.sum()))))
    r,l,q=np.array(R).T; big=np.abs(r)>0.005; sl=big&(np.abs(q)>=0.6)&(np.abs(q)<=1.0); fa=big&(np.abs(q)<0.5)
    f=lambda s: f"n={s.sum():5d} median late/r4={np.median(l[s]/r[s]):5.2f}" if s.sum()>=20 else f"n={s.sum():5d} n/a"
    print(f"{name:34s} all selected: {f(big)} | slow (0.6-1.0): {f(sl)} | fast (<0.5): {f(fa)}")
