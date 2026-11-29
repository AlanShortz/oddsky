"""Referee attack 2 (simulation half). Own simulator, no oddsky imports.
A Gaia-like star: visits cluster (the scanning law returns in groups: pairs of fields of view 106 min / 4.4 h apart,
groups every 20-70 d), ~9 CCD observations per transit (8-9, some lost), CCD noise sigma. DR2 = observations with
t<=668 d, DR3 = t<=1038 d. Catalogue-like quantities are then built three ways:
  plain   : unweighted mean, error = std/sqrt(n)
  weighted: inverse-variance weights (var ~ flux), error from weighted scatter (Carrasco et al. 2016 form)
  clipped : as weighted, after rejecting observations beyond 5 robust sigma of the median (what a robust pipeline does)
q = r / (A sqrt((n3-n2)/n2)), A^2 = s3^2 - sigma^2, s3 = 1.0857 sqrt(n3) err3/flux3, with CCD counts as the hunt does."""
import numpy as np
rng=np.random.default_rng(2026)
T2,T3=668.0,1038.0
def times():
    t=[];x=rng.uniform(0,40)
    while x<T3:
        k=rng.choice([1,2,2,3,4]);
        t+= list(x+np.cumsum(rng.choice([0.074,0.176,0.25],k)))
        x+=rng.uniform(20,70)
    t=np.array(t); return t[t<T3]
def catalogue(tt,mag_t,sigma,mode):
    nccd=rng.choice([9,9,9,9,8,8,7],len(tt)); to=np.repeat(tt,nccd); m=np.repeat(mag_t,nccd)+rng.normal(0,sigma,to.size)
    f=10**(-0.4*m)
    def mean_err(ff):
        if mode=="plain": return ff.mean(), ff.std()/np.sqrt(ff.size), ff.size
        if mode=="clipped":
            med=np.median(ff); sd=1.4826*np.median(np.abs(ff-med)); ff=ff[np.abs(ff-med)<5*max(sd,1e-9)]
        w=1/ff; mu=(w*ff).sum()/w.sum(); err=np.sqrt((w*(ff-mu)**2).sum()/((ff.size-1)*w.sum())); return mu,err,ff.size
    m3,e3,n3=mean_err(f); m2,e2,n2=mean_err(f[to<=T2])
    r=-2.5*np.log10(m3/m2); s3=1.0857*np.sqrt(n3)*e3/m3; a2=s3**2-sigma**2
    k=np.sqrt((n3-n2)/n2) if n3>n2 else np.nan
    # truth at transit level
    a=tt<=T2; r_true=mag_t.mean()-mag_t[a].mean(); A_true=mag_t.std(); q_true=r_true/(A_true*np.sqrt((len(tt)-a.sum())/a.sum())) if A_true>0 else np.nan
    return r,(r/(np.sqrt(a2)*k) if (a2>0 and s3>1.5*sigma) else np.nan),q_true,s3
models={
 "trend 20 mmag/yr":lambda t:0.020*t/365.25,
 "trend 60 mmag/yr":lambda t:0.060*t/365.25,
 "step 15 mmag at DR2 end":lambda t:0.015*(t>T2),
 "step 15 mmag at day 850":lambda t:0.015*(t>850),
 "step 15 mmag at day 400":lambda t:0.015*(t>400),
 "sine P=0.5 d amp 100 mmag":None,"sine P=30 d amp 30 mmag":None,"sine P=300 d amp 30 mmag":None,"sine P=700 d amp 30 mmag":None,"sine P=1500 d amp 30 mmag":None,"sine P=3000 d amp 30 mmag":None,
 "eclipses 0.4 mag, 4% duty":None,"dip 0.3 mag for 60 d in added year":lambda t:0.3*((t>800)&(t<860)),"dip 0.1 mag for 120 d in added year":lambda t:0.1*((t>750)&(t<870)),
 "flare-like: 2 transits -0.2 mag in added year":None,
 "white 20 mmag":None,"constant":lambda t:0*t}
sigma=0.004
print(f"{'model':45s} mode      med|q|  90%|q|  frac>1.0 frac>1.43 fracNaN | med|q_true| max|q_true| med|r|mmag")
for name,fn in models.items():
    for mode in ("plain","weighted","clipped"):
        Q=[];QT=[];R=[]
        for i in range(1500):
            tt=times()
            if (tt<=T2).sum()<8 or (tt>T2).sum()<4: continue
            if name.startswith("sine"):
                P=float(name.split("P=")[1].split()[0]); amp=float(name.split("amp")[1].split()[0])/1e3; mt=amp*np.sin(2*np.pi*tt/P+rng.uniform(0,2*np.pi))
            elif name.startswith("eclipses"):
                P=rng.uniform(1,5); ph=((tt/P+rng.uniform())%1); mt=0.4*(ph<0.04)
            elif name.startswith("flare"):
                mt=np.zeros(len(tt)); idx=np.where(tt>T2)[0]; mt[rng.choice(idx,min(2,len(idx)),replace=False)]=-0.2
            elif name.startswith("white"): mt=rng.normal(0,0.02,len(tt))
            else: mt=fn(tt)
            r,q,qt,s3=catalogue(tt,mt,sigma,mode); Q.append(q);QT.append(qt);R.append(r)
        Q=np.array(Q);QT=np.array(QT);R=np.array(R);fin=np.isfinite(Q);aq=np.abs(Q[fin])
        if len(aq)==0: print(f"{name:45s} {mode:8s}  (no star has detectable excess scatter)  fracNaN=1.00 | med|r|={1e3*np.median(np.abs(R)):.2f}");continue
        print(f"{name:45s} {mode:8s} {np.median(aq):6.2f} {np.quantile(aq,.9):6.2f} {np.mean(aq>1.0):8.2f} {np.mean(aq>1.43):8.2f} {1-fin.mean():7.2f} | {np.nanmedian(np.abs(QT)):6.2f} {np.nanmax(np.abs(QT)):6.2f} {1e3*np.median(np.abs(R)):8.2f}")
# analytic: linear trend, uniform sampling, f=T2/T3
f=T2/T3; print("analytic q for a linear trend, uniform sampling, T2/T3=%.4f: %.3f (README says 0.87, which is the value for T2/T3=0.5: %.3f)"%(f,np.sqrt(3*f*(1-f)),np.sqrt(3*.25)))
print("analytic: step at fraction g of the long interval (boundary at f): q = sqrt(f(1-g)/(g(1-f))) for g>=f:", {g:round(np.sqrt(f*(1-g)/(g*(1-f))),2) for g in (0.65,0.75,0.82,0.9)})
