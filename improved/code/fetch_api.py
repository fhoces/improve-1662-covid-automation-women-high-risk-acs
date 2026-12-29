"""Weighted (PWGTP) and unweighted person counts of the 2017 ACS 5-year PUMS (2013-2017), all states, from the Census Bureau API.

One pull per age band and education band, rows OCCP x ESR x COW, columns SEX, employed persons only (ESR 1, 2, 4, 5; the frozen
sample and the variants are cut from these counts in run_all.py). Raw answers are kept in <api folder>/*.json; a pull is made only
when its file is missing. Usage alone: python3 -I code/fetch_api.py <inputs folder>
"""
import json, os, sys
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import census_api as C

AGES = {"under18": "16:17", "18to49": "18:49", "50to65": "50:65", "over65": "66:99"}
EDUC = {"hs_or_less": "1:17", "postsec_lt_ba": "18:20", "ba_plus": "21:24"}  # SCHL, footnote 18 of the paper
# SCHL 0 or blank (under 3 years) cannot occur at ages 16 and over.


def pulls():
    for a, ar in AGES.items():
        for e, er in EDUC.items():
            for wt in ["w", "n"]:
                params = ["tabulate=weight(PWGTP)" if wt == "w" else "tabulate", "col+SEX", "row+OCCP", "row+ESR", "row+COW",
                          f"AGEP={ar}", f"SCHL={er}", "ESR=1,2,4,5"]
                yield a, e, wt, params


def fetch_all(api_dir, max_total=100_000_000):
    os.makedirs(api_dir, exist_ok=True)
    key, total, log = None, 0, []
    for a, e, wt, params in pulls():
        f = os.path.join(api_dir, f"{a}_{e}_{wt}.json")
        log.append((os.path.basename(f), C.request_text(params)))
        if os.path.exists(f):
            continue
        key = key or C.read_key()
        j, n = C.get(params, key)
        total += n
        if total > max_total:
            sys.exit("STOP: the API pulls pass 100 MB in total")
        json.dump(j, open(f, "w"))
    pd.DataFrame(log, columns=["file", "request"]).to_csv(os.path.join(api_dir, "requests.tsv"), sep="\t", index=False)


def parse(path):
    j = json.load(open(path))
    head = j[0]
    sexes = [list(h.values())[0] for h in head if isinstance(h, dict)]
    names = [h for h in head if not isinstance(h, dict)]
    rows = []
    for r in j[1:]:
        vals, keys = r[:len(sexes)], dict(zip(names, r[len(sexes):]))
        for sx, v in zip(sexes, vals):
            if v:
                rows.append(dict(OCCP=float(keys["OCCP"]), SEX=float(sx), ESR=float(keys["ESR"]), COW=float(keys["COW"]), value=float(v)))
    return pd.DataFrame(rows)


def tabulation(api_dir):
    fetch_all(api_dir)
    parts = []
    for a, e, wt, _ in pulls():
        d = parse(os.path.join(api_dir, f"{a}_{e}_{wt}.json"))
        parts.append(d.assign(age=a, educ=e, kind=wt))
    d = pd.concat(parts)
    d = d[d.ESR.isin([1, 2, 4, 5])]
    tab = d.pivot_table(index=["OCCP", "SEX", "ESR", "COW", "age", "educ"], columns="kind", values="value", aggfunc="sum", fill_value=0)
    tab = tab.rename(columns={"w": "PWGTP", "n": "n"}).reset_index()
    return tab


if __name__ == "__main__":
    t = tabulation(os.path.join(sys.argv[1], "api"))
    print("cells", len(t))
