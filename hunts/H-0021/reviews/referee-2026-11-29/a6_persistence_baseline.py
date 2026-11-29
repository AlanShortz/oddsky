"""Referee attack 6: what does F5/F6 'persistence' (sign(late) == sign(r)) come out as in worlds where nothing persists?
late = mean(after T3) - mean(up to T2); r4 = mean(up to T3) - mean(up to T2). Both subtract the same DR2-era mean.
Uses the SEALED grader's reduce() unchanged (imported from the predictions directory)."""
import importlib.util, numpy as np, pandas as pd
from pathlib import Path
H=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location("g",H/"predictions/dr4_release_difference_grade.py"); g=importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
rng=np.random.default_rng(7); T0,T2,T3,T4=56863.0,g.T2,g.T3,58868.9
def drw(t,tau,sd):
    x=np.empty(len(t)); x[0]=rng.normal(0,sd)
    for i in range(1,len(t)):
        a=np.exp(-(t[i]-t[i-1])/tau); x[i]=a*x[i-1]+rng.normal(0,sd*np.sqrt(1-a*a))
    return x
def world(name,t):
    n=len(t)
    if name=="white 10 mmag": return rng.normal(0,0.010,n)
    if name=="heavy-tailed white (t3) 10 mmag": return 0.010*rng.standard_t(3,n)
    if name=="one dip (0.05 mag, 150 d) at a random time": 
        s=rng.uniform(T0,T4-150); return 0.05*((t>s)&(t<s+150))
    if name=="one dip (0.05 mag, 150 d) inside the DR2 era":
        s=rng.uniform(T0,T2-150); return 0.05*((t>s)&(t<s+150))
    if name=="one excursion (0.03 mag) filling the added year only": return 0.03*((t>T2)&(t<=T3))*rng.choice([-1,1])
    if name.startswith("DRW"): return drw(t,float(name.split("tau=")[1].split()[0]),0.015)
    if name.startswith("sine"): return 0.02*np.sin(2*np.pi*(t-T0)/float(name.split("P=")[1].split()[0])+rng.uniform(0,2*np.pi))
    if name=="step at a random time": return 0.02*(t>rng.uniform(T0,T4))*rng.choice([-1,1])
    if name=="linear trend": return rng.normal(0,0.02)*(t-T0)/365.25
print(f"{'world (nothing but this process)':52s} {'all: persist':>12s} | {'slow arm 0.6<=|q|<=1.2: n, persist':>34s} | {'fast arm |q|<0.5 & |r|>5mmag: n, persist':>40s} | slow-fast")
for name in ["white 10 mmag","heavy-tailed white (t3) 10 mmag","one dip (0.05 mag, 150 d) at a random time","one dip (0.05 mag, 150 d) inside the DR2 era","one excursion (0.03 mag) filling the added year only","DRW tau=30 d","DRW tau=300 d","DRW tau=3000 d","sine P=400 d","sine P=900 d","sine P=1500 d","sine P=2500 d","step at a random time","linear trend"]:
    rows=[]
    for i in range(20000 if "white" in name else 6000):
        t=np.sort(rng.uniform(T0,T4,55)); m=13+world(name,t)+rng.normal(0,0.0015,55)
        red=g.reduce(pd.DataFrame({"t_mjd":t,"mag":m}))
        if red is None: continue
        d3=t<=T3; a=t<=T2; A=m[d3].std(); q=red["r4"]/(A*np.sqrt((d3.sum()-a.sum())/a.sum()))
        rows.append((red["r4"],red["late"],q))
    r,l,q=np.array(rows).T; per=np.sign(r)==np.sign(l)
    big=np.abs(r)>0.005; slow=big&(np.abs(q)>=0.6)&(np.abs(q)<=1.2); fast=big&(np.abs(q)<0.5)
    f=lambda sel: f"{sel.sum():6d}, {per[sel].mean():.2f}" if sel.sum()>=20 else f"{sel.sum():6d},  n/a"
    diff=per[slow].mean()-per[fast].mean() if slow.sum()>=20 and fast.sum()>=20 else np.nan
    print(f"{name:52s} {per.mean():12.2f} | {f(slow):>34s} | {f(fast):>40s} | {diff:+.2f}")
