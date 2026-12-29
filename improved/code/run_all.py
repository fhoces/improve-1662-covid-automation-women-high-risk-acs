"""Study 1662: share of employed women and men in occupations with both posted indexes at least 0.5 (Table 2, row Overall).

Usage: python3 -I code/run_all.py <inputs folder> [<out folder>] [--variant=NAME]
The inputs folder holds the authors' ONETforACS2013_2017_RTI_Risk3_share.xlsx and the ACS 2013-2017 5-year PUMS counts. These come
either as the Census API tabulations saved in <inputs>/api/ (fetched by code/fetch_api.py when missing; needs a free key in
~/.config/census/key) or as Census Bureau person files (csv_pus.zip or csv_pXX.zip; every psam_p*.csv inside is read).
Choices are in settings.py; the frozen note is log/frozen.txt. Variants (planted errors and diagnostics) change one setting.
"""
import glob, io, os, sys, zipfile
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import settings as S

COLS = ["OCCP", "SEX", "ESR", "COW", "AGEP", "SCHL", "PWGTP"]


def agegroup(a):
    return pd.cut(a, [-1, 17, 49, 65, 200], labels=["under18", "18to49", "50to65", "over65"]).astype(str)


def educgroup(s):
    return pd.cut(s.fillna(0), [-1, 17, 20, 24], labels=["hs_or_less", "postsec_lt_ba", "ba_plus"]).astype(str)


def tabulate(zips, tab_path):
    """Weighted and unweighted person counts by OCCP, SEX, ESR, COW, age group, education group. Cached in out/."""
    if os.path.exists(tab_path):
        return pd.read_csv(tab_path)
    parts = []
    for z in zips:
        with zipfile.ZipFile(z) as zf:
            names = [n for n in zf.namelist() if os.path.basename(n).lower().startswith(("psam_p", "ss")) and n.lower().endswith(".csv")]
            if not names:
                sys.exit(f"STOP: no person CSV (psam_p*.csv) inside {os.path.basename(z)}")
            for n in names:
                with zf.open(n) as fh:
                    for ch in pd.read_csv(io.TextIOWrapper(fh), usecols=COLS, chunksize=500_000, dtype="float64"):
                        ch = ch[ch.ESR.isin([1, 2, 4, 5])]  # employed (civilian or armed forces); the rest never enters any variant
                        ch = ch.assign(age=agegroup(ch.AGEP), educ=educgroup(ch.SCHL), n=1.0)
                        g = ch.groupby(["OCCP", "SEX", "ESR", "COW", "age", "educ"], dropna=False)[["PWGTP", "n"]].sum().reset_index()
                        parts.append(g)
    tab = pd.concat(parts).groupby(["OCCP", "SEX", "ESR", "COW", "age", "educ"], dropna=False)[["PWGTP", "n"]].sum().reset_index()
    tab.to_csv(tab_path, index=False)
    return tab


def compute(tab, idx, cfg):
    t = tab.copy()
    t = t[t.ESR.isin(cfg["esr"])]
    t = t[~t.COW.isin(cfg["cow_drop"])]
    t = t[t.age.isin(cfg["ages"])]
    t["w"] = t["n"] if cfg["unweighted"] else t["PWGTP"]
    ix = idx.copy()
    if cfg["shift_merge"]:
        ix[["rti_0_1", "transrisk_0_1"]] = ix[["rti_0_1", "transrisk_0_1"]].shift(1).bfill()
    t = t.merge(ix[["occ", "occsoc", "occupationtitle", "rti_0_1", "transrisk_0_1"]], left_on="OCCP", right_on="occ", how="left")
    matched = t.occ.notna()
    cut = cfg["cut"]
    hi_r, hi_t = t.rti_0_1 >= cut, t.transrisk_0_1 >= cut
    t["both"] = (hi_r & hi_t) if not cfg["one_index_only"] else hi_r
    t["both04"] = (t.rti_0_1 >= 0.4) & (t.transrisk_0_1 >= 0.4)
    t["low"] = (t.rti_0_1 < cut) & (t.transrisk_0_1 < cut)
    if cfg["unmatched"] == "drop":
        t = t[matched]
    else:  # diagnostics only: keep unmatched persons with a fixed indicator
        val = cfg["unmatched"] == "high"
        for c in ["both", "both04"]:
            t.loc[~matched, c] = val
        t.loc[~matched, "low"] = False
    return t


def wmean(t, col, mask=None):
    s = t if mask is None else t[mask]
    return float((s[col].astype(float) * s.w).sum() / s.w.sum())


def results(t):
    r = {}
    for sx, lab in [(2, "female"), (1, "male")]:
        m = t.SEX == sx
        r[f"{lab}_both05"] = wmean(t, "both", m)
        r[f"{lab}_automation"] = wmean(t.dropna(subset=["rti_0_1"]), "rti_0_1", m[t.rti_0_1.notna()])
        r[f"{lab}_transmission"] = wmean(t.dropna(subset=["transrisk_0_1"]), "transrisk_0_1", m[t.transrisk_0_1.notna()])
        r[f"{lab}_both04"] = wmean(t, "both04", m)
        r[f"{lab}_bothlt05"] = wmean(t, "low", m)
        for e in ["hs_or_less", "postsec_lt_ba", "ba_plus"]:
            r[f"{lab}_both05_{e}"] = wmean(t, "both", m & (t.educ == e))
        for a in ["18to49", "50to65"]:
            r[f"{lab}_both05_age{a}"] = wmean(t, "both", m & (t.age == a))
        nonmed = ~t.occsoc.astype(str).str[:2].isin(S.MEDICAL_SOC_MAJOR)
        r[f"{lab}_both05_nonmedical"] = wmean(t, "both", m & nonmed)
    r["all_both05"] = wmean(t, "both")
    r["all_bothlt05"] = wmean(t, "low")
    return r


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    one = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--variant=")), None)
    variants = [one] if one else ["frozen"] + list(S.VARIANTS)
    if not args:
        sys.exit(__doc__)
    inp = args[0]
    out = args[1] if len(args) > 1 else os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "out")
    os.makedirs(out, exist_ok=True)
    xl = os.path.join(inp, S.INDEX_FILE)
    if not os.path.exists(xl):
        sys.exit(f"STOP: missing the authors' index file {S.INDEX_FILE} in {inp}")
    zips = sorted(glob.glob(os.path.join(inp, "csv_p*.zip")))
    idx = pd.read_excel(xl)
    if zips:
        tab = tabulate(zips, os.path.join(out, "tabulation.csv"))
    else:
        import fetch_api
        tab = fetch_api.tabulation(os.path.join(inp, "api"))
    for variant in variants:
        run_variant(tab, idx, variant, out)


def run_variant(tab, idx, variant, out):
    cfg = dict(S.FROZEN, **S.VARIANTS.get(variant, {}))
    t = compute(tab, idx, cfg)
    r = results(t)
    # weighted counts by posted occupation, for the Table 1 checks
    cnt = t.groupby(["occ", "occupationtitle"]).w.sum().reset_index().rename(columns={"w": "weighted_count"})
    cnt.to_csv(os.path.join(out, f"counts_{variant}.csv"), index=False)
    pd.Series(r, name="value").to_csv(os.path.join(out, f"results_{variant}.csv"), index_label="name")
    unm = tab[tab.ESR.isin([1, 2]) & ~tab.COW.isin([8]) & tab.age.isin(["18to49", "50to65"]) & ~tab.OCCP.isin(idx.occ)]
    print(f"variant={variant} persons_in_tab={tab.n.sum():.0f} unmatched_weight_share="
          f"{unm.PWGTP.sum() / tab[tab.ESR.isin([1, 2]) & ~tab.COW.isin([8]) & tab.age.isin(['18to49', '50to65'])].PWGTP.sum():.4f}")
    for k in ["female_both05", "male_both05"]:
        print(k, round(r[k], 4))


if __name__ == "__main__":
    main()
