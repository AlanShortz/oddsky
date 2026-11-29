"""Referee recompute, independent code (pandas/numpy only; no oddsky imports)."""
import json, numpy as np, pandas as pd
from pathlib import Path
from scipy import stats as sps
H = Path(__file__).resolve().parents[2]; W = H/"work"
def rstd(x):
    x=np.asarray(x,float); x=x[np.isfinite(x)]; return 1.4826*np.median(np.abs(x-np.median(x)))
s = pd.read_parquet(W/"stars.parquet")
print("rows", len(s), "cols", list(s.columns))
print("clean", s.clean.sum(), "primary", s.primary.sum())
# recompute clean independently
x=s.bp_rp.astype(float)
f=np.where(x<0.5,1.154360+0.033772*x+0.032277*x**2,np.where(x<4.0,1.162004+0.011464*x+0.049255*x**2-0.005879*x**3,1.057572+0.140537*x))
cst=s.phot_bp_rp_excess_factor-f; sig=0.0059898+8.817481e-12*s.phot_g_mean_mag**7.618399
clean=((s.ruwe<1.4)&(s.ipd_frac_multi_peak<=2)&~s.duplicated_source&~s.dr2_duplicated_source&s.bp_rp.notna()&(cst.abs()<3*sig)&(s.dr2_phot_g_n_obs>=70)&(s.phot_g_n_obs-s.dr2_phot_g_n_obs>=30))
print("my clean", clean.sum(), "agree", (clean==s.clean).all())
prim=clean&(s.phot_g_mean_mag>=12)&(s.phot_g_mean_mag<15); print("my primary", prim.sum())
# r recompute: cells
m=s.phot_g_mean_mag-s.dr2_phot_g_mean_mag
col=s.bp_rp.fillna(s.bp_rp.median())
ig=np.floor(s.phot_g_mean_mag/0.1).astype(int); ic=np.floor(col/0.1).astype(int)
d=pd.DataFrame(dict(m=m,ig=ig,ic=ic,pix=s.pixel,use=clean))
u=d[d.use]; cell=u.groupby(["ig","ic"]).m.agg(["size","median"]); row=u.groupby("ig").m.median()
j=d.join(cell,on=["ig","ic"]); c=np.where(j["size"].fillna(0)>=50,j["median"],d.ig.map(row)); c=np.where(np.isfinite(c),c,np.nanmedian(u.m))
rest=d.m-c; sky=rest[d.use].groupby(d.pix[d.use]).median(); c=c+d.pix.map(sky).fillna(0).to_numpy()
r=m-c
print("max |r - stored r|", np.nanmax(np.abs(r-s.r)))
s3=1.0857*np.sqrt(s.phot_g_n_obs)*s.phot_g_mean_flux_error/s.phot_g_mean_flux
print("max|s3 diff|", np.nanmax(np.abs(s3-s.s3)))
b5=np.floor(s.phot_g_mean_mag/0.5).astype(int)
rank=s3[clean].groupby(b5[clean]).rank(pct=True); quiet=pd.Series(False,index=s.index); quiet[rank.index]=rank<=1/3
print("T1:")
for k,g in s[prim&quiet].groupby(b5[prim&quiet]): print("  ",k*0.5,len(g),round(1e3*rstd(r[g.index]),3), "median m", round(1e3*np.median(m[g.index]),2))
# sigma_phot & z
gb=ig; sp=s3[clean].groupby(gb[clean]).quantile(0.25); cnt=s3[clean].groupby(gb[clean]).size(); sp=sp[cnt>=30]
sph=np.interp(gb,sp.index.to_numpy(),sp.to_numpy())
n2=s.dr2_phot_g_n_obs.astype(float); n3=s.phot_g_n_obs.astype(float)
vph=sph**2*(1/n2-1/n3); vph=np.where(n3>n2,vph,np.nan)
f2=np.full(len(s),np.nan)
for k in np.unique(b5):
    sel=(b5==k)&quiet&np.isfinite(r)
    if sel.sum()>=30: f2[b5==k]=max(rstd(r[sel])**2-np.nanmedian(vph[sel]),0)
z=r/np.sqrt(vph+f2)
print("max |z-stored| primary", np.nanmax(np.abs(z[prim]-s.z[prim])))
p=prim
print("primary n",p.sum(),"z>5",(z[p]>5).sum(),"z<-5",(z[p]<-5).sum(),"frac",(np.abs(z[p])>5).mean(), "gauss", 2*sps.norm.sf(5)*p.sum())
a2=s3**2-sph**2
q=np.where((s3>1.5*sph)&(n3>n2), r/np.sqrt(a2*(n3-n2)/n2), np.nan)
print("max |q-stored|", np.nanmax(np.abs(q-s.q)), "nan agree", (np.isnan(q)==s.q.isna()).all())
# T4
t=s[p&(s.phot_variable_flag!="VARIABLE")&(s.b.abs()>20)&(s.parallax_over_error>10)].copy()
t["MG"]=t.phot_g_mean_mag+5*np.log10(t.parallax/100); zz=pd.Series(z,index=s.index)[t.index]
red=t.bp_rp>1.0; ms=t.MG>2.0+2.9*t.bp_rp
G={"lum":red&(t.MG<-1),"clump":red&t.MG.between(0,1.5),"M":ms&(t.bp_rp>1.8),"FG":ms&t.bp_rp.between(0.5,0.8)}
for k,v in G.items(): print("T4",k,v.sum(),(zz[v].abs()>5).sum(),round((zz[v].abs()>5).mean(),4))
print("p_a", sps.fisher_exact([[ (zz[G['lum']].abs()>5).sum(), G['lum'].sum()-(zz[G['lum']].abs()>5).sum()],[(zz[G['clump']].abs()>5).sum(), G['clump'].sum()-(zz[G['clump']].abs()>5).sum()]],alternative="greater").pvalue)
print("variable flagged", (s.phot_variable_flag=="VARIABLE").sum())
# T2
c=pd.read_csv(W/"classes.csv",dtype={"source_id":"int64"}); print("classified",len(c),"unique",c.source_id.nunique())
dd=s.merge(c,on="source_id"); dd=dd[np.isfinite(dd.q)]; print("classified with q",len(dd))
for n,g in dd.groupby("best_class_name"):
    if len(g)>=5: print("  ",n,len(g),round(g.q.abs().median(),3))
sl=dd[dd.best_class_name=="LPV"]; fa=dd[dd.best_class_name.isin(["RR","ECL"])]
print("T2",len(sl),len(fa),sl.q.abs().median(),fa.q.abs().median(),sl.q.abs().median()/fa.q.abs().median())
print("T2 clean only:", sl[sl.clean].q.abs().median()/fa[fa.clean].q.abs().median(), len(sl[sl.clean]), len(fa[fa.clean]))
# T3
t3=pd.read_csv(W/"t3_stars.csv"); sel=t3[t3.arm!="control"]; uu=sel[sel.usable]
print("T3 status", t3.groupby(["arm","status"]).size().to_dict())
print("T3 usable",len(uu),"agree",uu.agree.sum(),uu.agree.mean(),"rho",sps.spearmanr(uu.r,uu.r_ground).statistic,"slope",np.polyfit(uu.r,uu.r_ground,1,w=1/uu.se_ground)[0], "binom p",sps.binomtest(int(uu.agree.sum()),len(uu),0.5,alternative="greater").pvalue)
cc=t3[(t3.arm=="control")&t3.r_ground.notna()]; print("controls",len(cc),1e3*cc.r_ground.median(),1e3*rstd(cc.r_ground),(cc.r_ground>0).mean())
print("usable recheck", ((sel.se_ground<0.4*sel.r.abs())==sel.usable).all(), "agree recheck", ((np.sign(sel.r_ground)==np.sign(sel.r))==sel.agree).all())
# E1
e=pd.read_csv(W/"e1_stars.csv"); print("E1 status",e.status.value_counts().to_dict())
ue=e[(e.status=="ok")&(e.n_first>=8)&(e.n_added>=8)&np.isfinite(e.r_epoch)]
def summ(x,colname="r_epoch"):
    big=x[x[colname].abs()>0.005]; bins=pd.qcut(x[colname],10,duplicates="drop"); med=x.groupby(bins,observed=True)[[colname,"r"]].median()
    return dict(n=len(x),rho=round(sps.spearmanr(x.r,x[colname]).statistic,4),slope=round(np.polyfit(med[colname],med.r,1)[0],4),nbig=len(big),sign=round((np.sign(big.r)==np.sign(big[colname])).mean(),4),scat=round(1e3*rstd(x.r-x[colname]),3))
print("E1 all",summ(ue)); print("E1 clean",summ(ue[ue.clean]))
def row(x): return dict(n=len(x),sign=round((np.sign(x.r)==np.sign(x.r_epoch)).mean(),4),med=round(np.median(x.r_epoch/x.r),3),rho=round(sps.spearmanr(x.r,x.r_epoch).statistic,3))
print("E1 |r|>5",row(ue[ue.r.abs()>.005])); print("  &|q|<=1",row(ue[(ue.r.abs()>.005)&(ue.q.abs()<=1)])); print("  |r|>10&|q|<=1",row(ue[(ue.r.abs()>.01)&(ue.q.abs()<=1)])); print("  |q|>1.43",row(ue[ue.q.abs()>1.43]))
print("  |r|>5 & q NaN", row(ue[(ue.r.abs()>.005)&ue.q.isna()]), " |r|>5&|q|>1", row(ue[(ue.r.abs()>.005)&(ue.q.abs()>1)]))
# transit count check: catalogue n_obs/9 vs epoch counts
print("E1 n_first/(n2_cat/9) median", np.median(ue.n_first/(ue.n2_cat/9)), "n_total/(n3_cat/9)", np.median((ue.n_first+ue.n_added)/(ue.n3_cat/9)))
print("ratio (n3-n2)/n2 cat vs epoch: median cat", np.median((ue.n3_cat-ue.n2_cat)/ue.n2_cat), "epoch", np.median(ue.n_added/ue.n_first), "rho", sps.spearmanr((ue.n3_cat-ue.n2_cat)/ue.n2_cat, ue.n_added/ue.n_first).statistic)
rat=np.sqrt(((ue.n3_cat-ue.n2_cat)/ue.n2_cat)/(ue.n_added/ue.n_first)); print("sqrt ratio cat/epoch quantiles", np.quantile(rat,[.05,.25,.5,.75,.95]))
# forecast populations
pp=s[s.primary&(s.phot_variable_flag!="VARIABLE")&s.bp_rp.between(0.5,2.0)&np.isfinite(s.z)].copy()
n2,n3=pp.dr2_phot_g_n_obs.astype(float),pp.phot_g_n_obs.astype(float)
pp["a_obs"]=np.sqrt(np.clip(pp.s3**2-pp.sigma_phot**2,0,None)); pp["a_min"]=pp.r.abs()/np.sqrt((n3-n2)/n2)
big=(pp.z.abs()>5)&(pp.r.abs()>0.005)
arms={"slow":pp[big&(pp.a_obs>=0.7*pp.a_min)&pp.q.abs().between(0.6,1.2)],"fast":pp[big&(pp.a_obs>=0.7*pp.a_min)&(pp.q.abs()<0.5)],"impossible":pp[big&(pp.a_obs<0.7*pp.a_min)],"control":pp[pp.z.abs()<1]}
print("pop",len(pp),"changed",big.sum(),{k:len(v) for k,v in arms.items()})
print("r>0 frac population:",{k:round((v.r>0).mean(),3) for k,v in arms.items()})
print("impossible with q NaN:", arms["impossible"].q.isna().sum(), " changed-possible-but-in-no-arm:", (big&(pp.a_obs>=0.7*pp.a_min)).sum()-len(arms["slow"])-len(arms["fast"]))
print("bp_rp strictness: n with bp_rp==0.5 or 2.0", ((pp.bp_rp==0.5)|(pp.bp_rp==2.0)).sum())
tg=pd.read_csv(H/"predictions/dr4_targets.csv",dtype={"source_id":"int64"})
print("targets",tg.arm.value_counts().to_dict(),"unique ids",tg.source_id.is_unique)
for k,v in arms.items():
    sub=tg[tg.arm==k]; print(k,"all in arm pop:",sub.source_id.isin(v.source_id).all(), "r>0 drawn",round((sub.r>0).mean(),3), "med|r| mmag", round(1e3*sub.r.abs().median(),2), "med G", round(sub.phot_g_mean_mag.median(),2), "med bp_rp", round(sub.bp_rp.median(),2))
    samp=v.sample(min(300,len(v)),random_state=21); print("   redraw matches:", set(samp.source_id)==set(sub.source_id))
mm=tg.merge(s[["source_id","r","z","q","phot_g_mean_mag"]],on="source_id",suffixes=("","_s")); print("target r/z/q match parquet:", np.nanmax(np.abs(mm.r-mm.r_s)), np.nanmax(np.abs(mm.z-mm.z_s)), np.nanmax(np.abs(mm.q-mm.q_s)))
# colour/mag of arms (calibration suspicion)
for k,v in arms.items(): print(k,"bp_rp quantiles",np.round(np.quantile(v.bp_rp,[.1,.5,.9]),2),"G",np.round(np.quantile(v.phot_g_mean_mag,[.1,.5,.9]),2), "frac G<13", round((v.phot_g_mean_mag<13).mean(),3), "frac bp_rp>1.8", round((v.bp_rp>1.8).mean(),3))
