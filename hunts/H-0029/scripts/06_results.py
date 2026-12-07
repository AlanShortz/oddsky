"""H-0029 step 6: every published number, generated from the collected tables. Writes hunts/H-0029/work/*,
hunts/H-0029/RESULTS.md, and the two catalogues the `period_audit` tool reads.

    python hunts/H-0029/scripts/06_results.py COLLECTED_DIR VSX_PARQUET ZTF_CSV [FULL_TABLE_OUT]

COLLECTED_DIR holds verdicts.parquet, trials.parquet and nullfake.parquet (04_collect.py). FULL_TABLE_OUT, if given,
receives the per-entry table (every judged entry) that the hosted observatory serves.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HUNT = Path(__file__).resolve().parents[1]
ROOT = HUNT.parents[1]
WORK = HUNT / "work"
CAT = ROOT / "src" / "oddsky" / "catalogues"
FULL_URL = "https://github.com/AlanShortz/oddsky/releases/download/h0029-data/h0029_period_audit.parquet"
ERRORS = ["CONTRADICTED", "MISIDENTIFIED"]
JUDGED = ["CONFIRMED", "CONFIRMED_SECONDARY", "IMPRECISE", "CONTRADICTED", "MISIDENTIFIED", "NOT_SEEN"]
ORDER = ["CONFIRMED", "CONFIRMED_SECONDARY", "IMPRECISE", "CONTRADICTED", "MISIDENTIFIED", "NOT_SEEN", "ALIAS", "INSTRUMENTAL",
         "INCONCLUSIVE", "UNTESTABLE"]
INDEPENDENT = "family != 'gaia_dr3'"


def pct(a, b) -> str:
    return f"{100 * a / b:.2f}%" if b else "n/a"


def ci95(k: int, n: int) -> tuple[float, float]:
    """Wilson interval for k of n."""
    if n == 0:
        return (np.nan, np.nan)
    p, z = k / n, 1.96
    d = 1 + z**2 / n
    c = (p + z**2 / (2 * n)) / d
    h = z * np.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def table(df: pd.DataFrame, by: str) -> pd.DataFrame:
    t = df.groupby(by)["verdict"].value_counts().unstack(fill_value=0)
    for v in ORDER:
        if v not in t:
            t[v] = 0
    t = t[ORDER]
    t["entries"] = t.sum(axis=1)
    t["judged"] = t[JUDGED].sum(axis=1)
    t["wrong"] = t[ERRORS].sum(axis=1)
    t["wrong_of_judged"] = (t["wrong"] / t["judged"]).round(4)
    return t.sort_values("entries", ascending=False)


def md_table(t: pd.DataFrame, cols: list[str]) -> str:
    head = "| " + " | ".join([t.index.name or ""] + cols) + " |\n|" + "---|" * (len(cols) + 1) + "\n"
    rows = []
    for i, r in t.iterrows():
        cells = []
        for c in cols:
            x = r[c]
            cells.append(f"{x:.2%}" if c == "wrong_of_judged" else f"{int(x):,}")
        rows.append(f"| {i} | " + " | ".join(cells) + " |")
    return head + "\n".join(rows)


def main(collected: str, vsx_path: str, ztf_csv: str, full_out: str | None = None) -> None:
    c = Path(collected)
    v = pd.read_parquet(c / "verdicts.parquet")
    tr = pd.read_parquet(c / "trials.parquet")
    nf = pd.read_parquet(c / "nullfake.parquet")
    vsx = pd.read_parquet(vsx_path, columns=["OID", "RAJ2000", "DEJ2000", "max", "min", "n_max"])
    v = v.merge(vsx, on="OID", how="left")
    # amendment A3 (made after seeing one crowded bulge shard): NOT_SEEN needs a light curve with no structured
    # variation either (R2 at DR4's best period under R2_STRONG); otherwise it is INCONCLUSIVE. The prediction
    # document's verdict is kept as verdict_prereg.
    v["verdict_prereg"] = v["verdict"]
    v.loc[(v["verdict"] == "NOT_SEEN") & (v["r2_best"] >= 0.25), "verdict"] = "INCONCLUSIVE"
    v["crowded"] = v["n_neigh"].fillna(0) > 0
    v["period_proposed"] = np.where(v["verdict"].isin(["CONTRADICTED", "IMPRECISE", "ALIAS", "INSTRUMENTAL", "INCONCLUSIVE"]), 1 / v["f_best"], np.nan)
    WORK.mkdir(parents=True, exist_ok=True)
    n_vsx = int(pd.read_parquet(vsx_path, columns=["l_Period"]).query("l_Period == ''").shape[0])

    coh = v[v["type_class"] == "coherent"]
    ind_all = coh.query(INDEPENDENT)
    ind = ind_all[~ind_all["crowded"]]          # A3: the headline is uncrowded; crowded entries are reported apart
    table(ind_all.assign(field=np.where(ind_all["crowded"], "crowded (DR4 neighbour within 5\")", "uncrowded")),
          "field").to_csv(WORK / "verdicts_by_crowding_coherent_independent.csv")
    by_family = table(coh[~coh["crowded"]], "family")
    by_class = table(v, "type_class")
    by_family.to_csv(WORK / "verdicts_by_family_coherent.csv")
    by_class.to_csv(WORK / "verdicts_by_type_class.csv")
    table(v, "family").to_csv(WORK / "verdicts_by_family_all.csv")
    by_type = table(ind.assign(t1=ind["Type"].str.split("|").str[0].str.rstrip(":")), "t1")
    by_type[by_type["entries"] >= 500].to_csv(WORK / "verdicts_by_type_coherent_independent.csv")
    gbin = pd.cut(ind["phot_g_mean_mag"], [0, 10, 12, 14, 16, 17, 18, 19, 20, 22])
    by_g = table(ind.assign(G=gbin.astype(str)), "G")
    by_g.to_csv(WORK / "verdicts_by_G_coherent_independent.csv")

    # method checks
    trc = tr[tr["type_class"] == "coherent"] if "type_class" in tr else tr
    # (A2) the plants that mean something are on stars whose true period came out CONFIRMED
    true_ok = set(v.loc[v["verdict"] == "CONFIRMED", "OID"])
    plants = dict(n=int(len(tr)), n_coherent=int(len(trc)))
    for kind in ("random", "alias", "multiple"):
        k_all = trc[trc["kind"] == kind] if "kind" in trc else trc.iloc[0:0]
        k = k_all[k_all["OID"].isin(true_ok)]
        n_k = len(k)
        conf = int(k["verdict"].isin(["CONFIRMED", "CONFIRMED_SECONDARY"]).sum())
        caught = int(k["verdict"].isin(ERRORS).sum())
        plants[kind] = dict(n_all=int(len(k_all)), n_true_confirmed=n_k, confirmed=conf, caught=caught,
                            false_confirmation_rate=conf / max(1, n_k), false_confirmation_ci95=ci95(conf, n_k),
                            sensitivity=caught / max(1, n_k), verdicts=k["verdict"].value_counts().to_dict())
    rnd = plants["random"]
    plants["false_confirmation_rate"] = rnd["false_confirmation_rate"]
    plants["false_confirmation_ci95"] = rnd["false_confirmation_ci95"]
    plants["sensitivity"] = rnd["sensitivity"]
    noise = dict(n=int(len(nf)), verdicts=nf["verdict"].value_counts().to_dict(),
                 confirmed=int(nf["verdict"].isin(["CONFIRMED", "CONFIRMED_SECONDARY"]).sum()),
                 contradicted=int(nf["verdict"].isin(ERRORS).sum()))
    noise["false_confirmation_rate"] = noise["confirmed"] / max(1, len(nf))
    noise["false_contradiction_rate"] = noise["contradicted"] / max(1, len(nf))
    noise["false_contradiction_ci95"] = ci95(noise["contradicted"], len(nf))
    z = pd.read_csv(ztf_csv) if Path(ztf_csv).exists() else pd.DataFrame(columns=["side"])
    dec = z[z["side"].isin(["DR4", "VSX"])]
    ztf = dict(n=int(len(z)), sides=z["side"].value_counts().to_dict(), decided=int(len(dec)),
               dr4=int((dec["side"] == "DR4").sum()))
    ztf["precision"] = ztf["dr4"] / max(1, ztf["decided"])
    ztf["precision_ci95"] = ci95(ztf["dr4"], ztf["decided"])
    gold = {}
    for fam in ("kepler", "k2", "corot", "tess", "ogle"):
        g = coh[coh["family"] == fam]
        j = g["verdict"].isin(JUDGED).sum()
        gold[fam] = dict(entries=int(len(g)), judged=int(j), wrong=int(g["verdict"].isin(ERRORS).sum()),
                         wrong_of_judged=float(g["verdict"].isin(ERRORS).sum() / max(1, j)))
    checks = {
        "a_planted_false_confirmation_le_2pct": plants["false_confirmation_rate"] <= 0.02,
        "b_noise_false_contradiction_le_0.5pct": noise["false_contradiction_rate"] <= 0.005,
        "c_ztf_sides_with_dr4_ge_80pct": ztf["precision"] >= 0.80 and ztf["decided"] >= 30,
        "d_kepler_wrong_le_2pct": gold["kepler"]["wrong_of_judged"] <= 0.02,
    }
    method = dict(planted_wrong_periods=plants, noise=noise, ztf_referee=ztf, gold=gold, failure_conditions_pass=checks,
                  fit_to_publish_corrections=all(checks.values()))
    (WORK / "method.json").write_text(json.dumps(method, indent=1, default=float))

    # corrections: coherent entries that DR4 contradicts or misidentifies (every family), and coherent NOT_SEEN
    keep = ["OID", "Name", "RAJ2000", "DEJ2000", "Type", "family", "period", "verdict", "period_proposed", "daily_alias", "multiple", "near",
            "r2_best", "amp_best", "r2_cat", "p_cat_resid", "n", "n_visits", "phot_g_mean_mag", "source_id",
            "neigh_source_id", "neigh_p", "n_close", "n_neigh", "crowded", "phot_variable_best_class"]
    corr = coh[coh["verdict"].isin(ERRORS + ["IMPRECISE", "NOT_SEEN"])][keep].copy()
    corr = corr.rename(columns={"RAJ2000": "ra", "DEJ2000": "dec", "period": "period_vsx", "phot_g_mean_mag": "G",
                                "phot_variable_best_class": "dr4_class"})
    corr["vsx_url"] = "https://www.aavso.org/vsx/index.php?view=detail.top&oid=" + corr["OID"].astype(str)
    # the ZTF referee could only check stars it does not saturate on; brighter than G = 12 the verdict is unrefereed
    corr["refereed_range"] = (corr["G"] >= 12) & (corr["dec"] > -28)
    corr = corr.sort_values(["verdict", "family", "Name"])
    corr.to_csv(WORK / "corrections.csv", index=False, float_format="%.8g")
    uc = corr[(corr["verdict"] == "CONTRADICTED") & ~corr["crowded"] & (corr["family"] != "gaia_dr3")]
    fam_alias = uc.groupby("family").agg(contradicted=("OID", "size"), daily_alias=("daily_alias", lambda x: int((x != 0).sum())),
                                         multiple=("multiple", lambda x: int((x > 0).sum())))
    fam_alias["daily_alias_share"] = (fam_alias["daily_alias"] / fam_alias["contradicted"]).round(3)
    fam_alias.sort_values("contradicted", ascending=False).to_csv(WORK / "contradictions_by_family_uncrowded.csv")
    alias = corr[(corr["verdict"] == "CONTRADICTED") & (corr["daily_alias"] != 0)]
    da = dict(contradicted=int((corr["verdict"] == "CONTRADICTED").sum()), daily_alias=int(len(alias)),
              by_j=alias["daily_alias"].value_counts().sort_index().to_dict(),
              by_family=alias["family"].value_counts().to_dict())

    # refined periods: coherent CONFIRMED entries whose DR4 period is at least 10 times more precise than VSX's
    from oddsky.sky.vsx_audit import period_precision

    conf = coh[coh["verdict"] == "CONFIRMED"].copy()
    conf["vsx_precision"] = conf["period_text"].astype(str).map(period_precision)
    refined_rows = conf[conf["period_dr4_err"] * 10 <= conf["vsx_precision"]]
    refined = int(len(refined_rows))
    refined_rows[["OID", "Name", "family", "Type", "period", "period_text", "period_dr4", "period_dr4_err"]].rename(
        columns={"period": "period_vsx", "period_text": "period_vsx_text"}).to_parquet(WORK / "refined_periods.parquet", index=False)

    summary = dict(
        vsx_version="2026-10-18 (VizieR B/vsx/vsx, CfA mirror)", vsx_entries_with_period=n_vsx,
        matched_and_judged=int(len(v)), by_type_class=v["type_class"].value_counts().to_dict(),
        verdicts_all=v["verdict"].value_counts().to_dict(),
        coherent=dict(entries=int(len(coh)), verdicts=coh["verdict"].value_counts().to_dict()),
        coherent_independent=dict(entries=int(len(ind)), judged=int(ind["verdict"].isin(JUDGED).sum()),
                                  confirmed=int(ind["verdict"].isin(["CONFIRMED", "CONFIRMED_SECONDARY"]).sum()),
                                  wrong=int(ind["verdict"].isin(ERRORS).sum()),
                                  contradicted=int((ind["verdict"] == "CONTRADICTED").sum()),
                                  misidentified=int((ind["verdict"] == "MISIDENTIFIED").sum()),
                                  not_seen=int((ind["verdict"] == "NOT_SEEN").sum()),
                                  imprecise=int((ind["verdict"] == "IMPRECISE").sum())),
        coherent_independent_crowded=dict(entries=int(ind_all["crowded"].sum()),
                                          verdicts=ind_all[ind_all["crowded"]]["verdict"].value_counts().to_dict()),
        not_seen_reclassified_A3=int(((v["verdict_prereg"] == "NOT_SEEN") & (v["verdict"] != "NOT_SEEN")).sum()),
        gaia_dr3_coherent=dict(entries=int((coh["family"] == "gaia_dr3").sum()),
                               verdicts=coh.query("family == 'gaia_dr3'")["verdict"].value_counts().to_dict()),
        daily_alias=da, refined_periods=refined, corrections_rows=int(len(corr)),
        uncrowded_independent_contradictions=dict(total=int(len(uc)), daily_alias=int((uc["daily_alias"] != 0).sum()),
                                                  multiple=int((uc["multiple"] > 0).sum()),
                                                  brighter_than_G12=int((uc["G"] < 12).sum())))
    (WORK / "summary.json").write_text(json.dumps(summary, indent=1, default=float))

    figure(by_family, ztf)
    write_results(summary, method, by_family, by_class, by_type, by_g, da)
    package(corr, summary, method)
    if full_out:
        full(v, full_out)
    print(json.dumps(summary["coherent_independent"]), json.dumps(checks))


def figure(by_family: pd.DataFrame, ztf: dict) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    t = by_family[(by_family["judged"] >= 200)]
    if t.empty:          # a small test run
        t = by_family[by_family["judged"] > 0]
    t = t.sort_values("wrong_of_judged")
    fig, ax = plt.subplots(figsize=(8, 0.38 * len(t) + 1.4), dpi=150)
    y = np.arange(len(t))
    lo, hi = zip(*[ci95(int(w), int(j)) for w, j in zip(t["wrong"], t["judged"], strict=True)], strict=True)
    ax.barh(y, 100 * t["wrong_of_judged"], color="#3b6ea8", height=0.6)
    ax.errorbar(100 * t["wrong_of_judged"], y, xerr=[100 * (t["wrong_of_judged"] - lo), 100 * (np.array(hi) - t["wrong_of_judged"])],
                fmt="none", ecolor="#222", lw=0.8, capsize=2)
    ax.set_yticks(y, [f"{i}  ({int(j):,})" for i, j in zip(t.index, t["judged"], strict=True)])
    ax.set_xlabel("periods Gaia DR4 contradicts or places on another star, % of entries it could judge")
    ax.set_title("VSX periods of eclipsing and pulsating stars, checked against Gaia DR4\n(by the survey that named the star; entries DR4 could judge in brackets)",
                 fontsize=9, loc="left")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    fig.text(0.01, 0.005, f"ZTF sides with DR4 in {ztf['dr4']} of {ztf['decided']} decided contradictions it could check. "
             "Gaia DR3 entries are not independent of DR4.", fontsize=7, color="#444")
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(WORK / "wrong_by_family.png")
    plt.close(fig)


def write_results(s, m, by_family, by_class, by_type, by_g, da) -> None:
    ci = s["coherent_independent"]
    p, nz, z, g = m["planted_wrong_periods"], m["noise"], m["ztf_referee"], m["gold"]
    cols = ["entries", "judged", "CONFIRMED", "CONFIRMED_SECONDARY", "IMPRECISE", "CONTRADICTED", "MISIDENTIFIED", "NOT_SEEN",
            "INCONCLUSIVE", "UNTESTABLE", "wrong_of_judged"]
    lines = [
        "# H-0029 results (generated by scripts/06_results.py; do not edit)", "",
        f"VSX {s['vsx_version']}: {s['vsx_entries_with_period']:,} entries with a period and no limit flag; "
        f"{s['matched_and_judged']:,} matched to a Gaia DR4 source with a light curve and judged.", "",
        "## 1. Headline: coherent types, not from Gaia DR3, uncrowded", "",
        "Uncrowded: no other Gaia DR4 source within 5 arcsec less than 4 mag fainter than the matched star "
        f"(amendment A3). Crowded entries ({s['coherent_independent_crowded']['entries']:,}) are in section 3b.", "",
        f"{ci['entries']:,} entries. DR4 could judge {ci['judged']:,} (CONFIRMED, CONFIRMED_SECONDARY, IMPRECISE, "
        f"CONTRADICTED, MISIDENTIFIED or NOT_SEEN). Confirmed: {ci['confirmed']:,} ({pct(ci['confirmed'], ci['judged'])}). "
        f"Contradicted: {ci['contradicted']:,}; misidentified (the period is on a neighbour): {ci['misidentified']:,}; "
        f"together {pct(ci['wrong'], ci['judged'])} of judged entries. Not seen at all: {ci['not_seen']:,}.", "",
        f"Imprecise (DR4's period within 10/T of the catalogued one, outside its quoted precision): {ci['imprecise']:,}.", "",
        f"Of the {s['uncrowded_independent_contradictions']['total']:,} contradictions in this headline set, "
        f"{s['uncrowded_independent_contradictions']['daily_alias']:,} are daily aliases (the catalogued frequency is DR4's "
        f"plus a whole number of cycles per day, the ground-based error Gaia cannot make) and "
        f"{s['uncrowded_independent_contradictions']['multiple']:,} are whole multiples of DR4's period. "
        f"{s['uncrowded_independent_contradictions']['brighter_than_G12']:,} are brighter than G = 12, where ZTF saturates "
        "and could not referee them.", "",
        md_table(pd.read_csv(WORK / "contradictions_by_family_uncrowded.csv", index_col=0)
                 .assign(daily_alias_share=lambda d: d["daily_alias_share"] * 100), ["contradicted", "daily_alias", "multiple"]), "",
        f"Daily aliases among all {da['contradicted']:,} contradicted coherent entries (every family, crowded or not), by "
        f"cycles per day: {da['by_j']}.", "",
        "## 2. The method's own error rates (PREREGISTRATION.md section 6)", "",
        "- **Planted wrong periods** (coherent entries whose true period DR4 confirmed):",
        *[f"  - {k}: {p[k]['n_true_confirmed']:,} plants. Confirmed anyway: {p[k]['confirmed']:,} "
          f"({p[k]['false_confirmation_rate']:.2%}, 95% up to {p[k]['false_confirmation_ci95'][1]:.2%}). Caught as "
          f"contradicted or misidentified: {p[k]['caught']:,} ({p[k]['sensitivity']:.1%}). Verdicts: {p[k]['verdicts']}."
          for k in ("random", "alias", "multiple")],
        f"- **Noise** (DR4 NON_VARIABLE stars against VSX periods): {nz['n']:,} series. Confirmed: {nz['confirmed']:,} "
        f"({nz['false_confirmation_rate']:.3%}); contradicted: {nz['contradicted']:,} ({nz['false_contradiction_rate']:.3%}, "
        f"95% up to {nz['false_contradiction_ci95'][1]:.3%}). All verdicts: {nz['verdicts']}.",
        f"- **ZTF as referee**: {z['n']} sampled contradictions; {z['sides']}. ZTF sides with DR4 in {z['dr4']} of "
        f"{z['decided']} decided ({z['precision']:.1%}, 95% {z['precision_ci95'][0]:.1%} to {z['precision_ci95'][1]:.1%}).",
        "- **Gold families** (coherent; periods from years of space photometry or a decade of OGLE): "
        + "; ".join(f"{k} {g[k]['wrong']:,} wrong of {g[k]['judged']:,} judged ({g[k]['wrong_of_judged']:.2%})" for k in g) + ".", "",
        "Failure conditions (all must pass for corrections to be proposed): "
        + ", ".join(f"{k}: {'pass' if ok else 'FAIL'}" for k, ok in m["failure_conditions_pass"].items()) + ".", "",
        "## 3. By the survey that named the star (coherent types, uncrowded)", "", md_table(by_family, cols), "",
        "## 3b. Crowded against uncrowded (coherent, not Gaia DR3)", "",
        md_table(pd.read_csv(WORK / "verdicts_by_crowding_coherent_independent.csv", index_col=0), cols), "",
        f"Amendment A3 turned {s['not_seen_reclassified_A3']:,} NOT_SEEN verdicts (all families and types) into "
        "INCONCLUSIVE: their light curves have structured variation (R2 >= 0.25 at DR4's best period), so 'no "
        "variation at all' is not what DR4 shows. `verdict_prereg` in the full table keeps the original.", "",
        "## 4. By type class (all families)", "", md_table(by_class, cols), "",
        "## 5. By VSX type (coherent, not Gaia DR3, uncrowded; types with at least 500 entries)", "",
        md_table(by_type[by_type["entries"] >= 500], cols), "",
        "## 6. By Gaia G (coherent, not Gaia DR3, uncrowded)", "", md_table(by_g, cols), "",
        "## 7. Files", "",
        "- `work/corrections.csv`: every coherent entry DR4 contradicts, misidentifies or does not see, with the "
        "proposed period or source and a link to the VSX page.",
        "- `work/method.json`, `work/summary.json`, `work/verdicts_by_*.csv`, `work/wrong_by_family.png`.",
        f"- Every judged entry: {FULL_URL} (and the `period_audit` tool).", ""]
    (HUNT / "RESULTS.md").write_text("\n".join(lines))


def package(corr: pd.DataFrame, s: dict, m: dict) -> None:
    out = corr.copy()
    out["name_key"] = out["Name"].str.replace(" ", "", regex=False).str.upper()
    out = out.sort_values("dec")
    out.to_parquet(CAT / "h0029_corrections.parquet", index=False, row_group_size=20_000)
    ci = s["coherent_independent"]
    meta = dict(
        what="Hunt H-0029: Gaia DR4's 66 months of space photometry against every period in AAVSO's VSX.",
        headline=(f"Eclipsing binaries, RR Lyrae, Cepheids, delta Scuti and other coherent types, not from Gaia DR3 and "
                  f"with no other Gaia source within 5 arcsec: "
                  f"{ci['judged']:,} entries judged, {ci['confirmed']:,} confirmed, {ci['contradicted']:,} contradicted, "
                  f"{ci['misidentified']:,} on a neighbouring star, {ci['not_seen']:,} not seen."),
        method={"planted_wrong_periods_confirmed": m["planted_wrong_periods"]["false_confirmation_rate"],
                "planted_wrong_periods_caught": m["planted_wrong_periods"]["sensitivity"],
                "planted_daily_aliases_caught": m["planted_wrong_periods"]["alias"]["sensitivity"],
                "noise_contradicted": m["noise"]["false_contradiction_rate"],
                "ztf_sides_with_dr4": m["ztf_referee"]["precision"],
                "ztf_decided": m["ztf_referee"]["decided"],
                "kepler_wrong_of_judged": m["gold"]["kepler"]["wrong_of_judged"],
                "fit_to_publish_corrections": m["fit_to_publish_corrections"]},
        caveats=[
            "Not reviewed by a professional astronomer, and nothing has been submitted to VSX. A verdict is evidence for "
            "VSX's moderators and the original authors, not a correction they have accepted.",
            "Gaia DR3 entries are not independent: DR3's 34 months are the first half of DR4's 66.",
            "Spotted rotators, semi-regulars and unclassified variables need not keep a period for 66 months; they are "
            "never reported as contradicted.",
            "The family is the survey that named the star; the period may have been measured by another.",
            "A CONTRADICTED period is one DR4 does not see while it sees a strong other period. Multi-periodic stars and "
            "blends can do this; the neighbour test catches blends only within 5 arcsec.",
            "Crowded entries (another DR4 source within 5 arcsec) carry `crowded`; Gaia's photometry of a star with a "
            "neighbour depends on the scan angle, and MISIDENTIFIED exists only among them. ZTF could referee neither "
            "crowded southern fields nor stars brighter than G = 12 (`refereed_range`).",
            "VSX changes daily; this is the 2026-10-18 VizieR copy."],
        full_table_url=FULL_URL,
        hunt_page="https://oddsky.ai/hunt/H-0029")
    (CAT / "h0029_period_audit.json").write_text(json.dumps(meta, indent=1, default=float))


def full(v: pd.DataFrame, out: str) -> None:
    cols = {"OID": "OID", "Name": "Name", "RAJ2000": "ra", "DEJ2000": "dec", "Type": "Type", "family": "family",
            "type_class": "type_class", "period": "period_vsx", "verdict": "verdict", "period_dr4": "period_dr4",
            "period_dr4_err": "period_dr4_err", "period_proposed": "period_proposed", "daily_alias": "daily_alias", "multiple": "multiple",
            "r2_cat": "r2_cat", "p_cat": "p_cat", "r2_best": "r2_best", "amp_best": "amp_best", "n": "n",
            "phot_g_mean_mag": "G", "source_id": "source_id", "neigh_source_id": "neigh_source_id",
            "phot_variable_best_class": "dr4_class", "crowded": "crowded", "verdict_prereg": "verdict_prereg"}
    f = v[list(cols)].rename(columns=cols)
    f["name_key"] = f["Name"].str.replace(" ", "", regex=False).str.upper()
    for col in ("family", "type_class", "verdict", "dr4_class", "verdict_prereg"):
        f[col] = f[col].astype(str)
    for col in ("p_cat", "r2_cat", "r2_best", "amp_best", "G", "period_dr4_err"):
        f[col] = f[col].astype("float32")
    f = f.sort_values("dec")
    f.to_parquet(out, index=False, row_group_size=50_000, compression="zstd")
    print(f"full table: {len(f):,} rows -> {out}")


if __name__ == "__main__":
    main(*sys.argv[1:5])
