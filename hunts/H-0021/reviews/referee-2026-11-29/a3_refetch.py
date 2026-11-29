"""Referee attack 3: refetch primary data independently. 16 forecast targets (4 per arm) from the ARI mirror (DR3 row,
dr2_neighbourhood, DR2 row), ids handled as strings end to end; 10 E1 stars' epoch photometry from VizieR."""
import io, time, sys, csv
import httpx, numpy as np, pandas as pd
from pathlib import Path
HERE=Path(__file__).parent; H=HERE.parents[1]
UA="referee-check/0.1 (astronomy research; small sequential queries)"
ARI="https://gaia.ari.uni-heidelberg.de/tap/sync"
def tap(q):
    r=httpx.post(ARI,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",QUERY=q),timeout=120,headers={"User-Agent":UA}); r.raise_for_status()
    return pd.read_csv(io.StringIO(r.text),dtype=str)
t=pd.read_csv(H/"predictions/dr4_targets.csv",dtype=str)
print("all ids 18-19 digit strings:",t.source_id.str.fullmatch(r"\d{15,19}").all()," any id divisible by 1024 (float-rounding symptom):",sum(int(i)%1024==0 for i in t.source_id), " ids > 2^53:",sum(int(i)>2**53 for i in t.source_id))
pick=pd.concat([g.sample(4,random_state=7) for _,g in t.groupby("arm")])
ids=",".join(pick.source_id)
d3=tap(f"SELECT source_id, phot_g_mean_mag, phot_g_mean_flux, phot_g_mean_flux_error, phot_g_n_obs, bp_rp, phot_variable_flag, ruwe FROM gaiadr3.gaia_source WHERE source_id IN ({ids})"); time.sleep(2)
nb=tap(f"SELECT dr3_source_id, dr2_source_id, angular_distance FROM gaiadr3.dr2_neighbourhood WHERE dr3_source_id IN ({ids})"); time.sleep(2)
d2=tap(f"SELECT source_id, phot_g_mean_mag, phot_g_n_obs FROM gaiadr2.gaia_source WHERE source_id IN ({','.join(nb.dr2_source_id)})")
print("asked",len(pick),"DR3 rows",len(d3),"neighbour rows",len(nb),"DR2 rows",len(d2))
s=pd.read_parquet(H/"work/stars.parquet",columns=["source_id","dr2_source_id","c","dr2_phot_g_mean_mag","m"]); s["source_id"]=s.source_id.astype(str); s["dr2_source_id"]=s.dr2_source_id.astype(str)
rows=[]
for x in pick.itertuples():
    a=d3[d3.source_id==x.source_id]; n=nb[nb.dr3_source_id==x.source_id]; st=s[s.source_id==x.source_id].iloc[0]
    if len(a)!=1: rows.append(dict(id=x.source_id,arm=x.arm,problem=f"{len(a)} DR3 rows")); continue
    a=a.iloc[0]; b=d2[d2.source_id.isin(n.dr2_source_id)]
    m_mine=float(a.phot_g_mean_mag)-float(b.iloc[0].phot_g_mean_mag) if len(b)==1 else np.nan
    rows.append(dict(id=x.source_id,arm=x.arm,n_nb=len(n),dr2_id_ok=(len(n)==1 and n.iloc[0].dr2_source_id==st.dr2_source_id),
        dG3=float(a.phot_g_mean_mag)-float(x.phot_g_mean_mag),n3_ok=int(float(a.phot_g_n_obs))==int(float(x.phot_g_n_obs)),n2_ok=(len(b)==1 and int(float(b.iloc[0].phot_g_n_obs))==int(float(x.dr2_phot_g_n_obs))),
        m_mine_mmag=1e3*m_mine,m_theirs_mmag=1e3*st.m,c_mmag=1e3*st.c,r_mine_mmag=1e3*(m_mine-st.c),r_theirs_mmag=1e3*float(x.r),flag=a.phot_variable_flag,ruwe=a.ruwe,sep=n.iloc[0].angular_distance if len(n) else None))
out=pd.DataFrame(rows); pd.set_option("display.width",250); pd.set_option("display.max_columns",30); print(out.to_string()); out.to_csv(HERE/"a3_refetch_targets.csv",index=False)
# E1 epochs
e=pd.read_csv(H/"work/e1_stars.csv",dtype={"source_id":str}); e=e[(e.status=="ok")&(e.n_first>=8)&(e.n_added>=8)].sample(10,random_state=7)
rows=[]
for x in e.itertuples():
    r=httpx.get("https://vizier.cfa.harvard.edu/viz-bin/asu-tsv",params={"-source":"I/355/epphot","Source":x.source_id,"-out.max":"2000","-out":["Source","TimeG","FG","e_FG","Gmag","noisyFlag"]},timeout=120,headers={"User-Agent":UA})
    lines=[ln for ln in r.text.splitlines() if ln and not ln.startswith("#")]
    hdr=lines[0].split("\t"); data=[ln.split("\t") for ln in lines[3:]]
    d=pd.DataFrame(data,columns=hdr); ok_id=(d.Source.str.strip()==x.source_id).all()
    F=pd.to_numeric(d.FG,errors="coerce").to_numpy(); tm=pd.to_numeric(d.TimeG,errors="coerce").to_numpy(); g=np.isfinite(F)&(F>0)
    F,tm=F[g],tm[g]; a=tm<=2334.0
    mine=-2.5*np.log10(F.mean()/F[a].mean())
    alt=-2.5*np.log10(F.mean()/F[tm<=2334.48].mean())   # the DR2 interval ended 23 May 2016 11:35 UTC, not 00:00
    rows.append(dict(id=x.source_id,ids_match=ok_id,rows=len(d),n_first=a.sum(),n_first_theirs=x.n_first,n_added=(~a).sum(),r_epoch_mine_mmag=1e3*mine,r_epoch_theirs_mmag=1e3*x.r_epoch,r_cat_mmag=1e3*x.r,transits_in_last_half_day=int(((tm>2334.0)&(tm<=2334.48)).sum()),r_epoch_cut_2334p48=1e3*alt))
    time.sleep(1.5)
o=pd.DataFrame(rows); print(o.to_string()); o.to_csv(HERE/"a3_refetch_epochs.csv",index=False)
