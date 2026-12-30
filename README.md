# Improvement of "COVID-19 and Implications for Automation" (Chernoff and Warman)

NBER Working Paper 27249, July 2020, revised November 2020.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code, written by the
census project, that joins the authors' posted occupation indexes to public counts of the 2013 to 2017 American Community Survey and
computes Table 2 of the paper, with checks against the printed numbers. Everything is in `improved/`. It holds none of the authors'
materials and no input data.

The census project files it at level 5 of 6. The form fixed before the run gives 0.2436 and 0.1206, within 1 percent of the printed
values: a match under the census match rule since 29 December 2026 (within 10 percent), a miss under the earlier rule, which also asked for
the printed digits. The level rests on the form fixed before the run; since 30 December 2026 it carries no mark "form chosen after the miss". A run found after that
miss (armed-forces members with a civilian occupation kept) gives the printed digits and stays on record as a diagnostic.

## Where to get the original materials

- **The paper**: https://www.nber.org/papers/w27249. The authors published no code. Section 2 of the report lists the places searched.
- **The authors' indexes** (public, no sign-in): the Google Drive folder linked from Casey Warman's web site,
  https://drive.google.com/drive/folders/15okKOsQdmpCLumlzSkljEuFhiMOXQCHr, file `ONETforACS2013_2017_RTI_Risk3_share.xlsx`
  (the checksum is in `improved/inputs/SOURCES.tsv`).
- **American Community Survey 2013 to 2017, 5-year public use microdata** (public): the Census Bureau's API,
  https://api.census.gov/data/2017/acs/acs5/pums. A free key from the Census Bureau is needed. The code reads it from a local file at run
  time; the 24 requests, with the key left out, are listed in `improved/inputs/SOURCES.tsv` (about 11 MB in all).

## Running

Python 3 with pandas and openpyxl. From `improved/`, with the authors' index file in `inputs/` and a Census API key in
`~/.config/census/key` (or a key file named in `CENSUS_KEY_FILE`):

    python3 code/run_all.py inputs out    # fetches the 24 tabulations once into inputs/api/, then the frozen run and every variant
    python3 test/check.py out             # compares with the printed numbers, writes out/checks.txt

`test/check.py` exits with code 1 for the frozen run, because the main cells miss under the rule fixed before the run (see the report).
