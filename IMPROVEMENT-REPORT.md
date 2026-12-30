# Improvement report: COVID-19 and Implications for Automation

| | |
|---|---|
| Study | COVID-19 and Implications for Automation |
| Authors | Alex W. Chernoff and Casey Warman, 2020 |
| Version used | NBER Working Paper 27249, July 2020, revised November 2020, https://www.nber.org/papers/w27249 |
| Census score before | 3 of 6: code not published (the authors posted their two occupation indexes, no code) |
| Census score after | 5 of 6: the chain runs from the authors' posted indexes and public files; the frozen form matches under the 10 percent match rule (notes of 29 and 30 December 2026 below); a form found afterwards also gives the printed digits; mark "our code, from the authors' indexes and the Census Bureau's public survey counts" |
| Date | 29 December 2026 |
| Done by | Opus, under the census project's improvement protocol |
| Cost | 5.37 dollars at API list prices: 3.32 for the searches, the code and its checks and 2.05 for the second check and this repository |

## 1. Summary
The authors posted their indexes of automation potential and viral transmission risk by occupation, but no code and no survey extract. This improvement adds code that joins the posted indexes to public counts of the 2013 to 2017 American Community Survey from the Census Bureau and computes Table 2 of the paper. Under the sample rule fixed before the run, the main number lands within 0.3 percent of the printed one but rounds to the next digit: the frozen form misses. A form found after the miss, which keeps members of the armed forces who report a civilian occupation, gives the printed digits and all 30 printed worker counts of Table 1 exactly. Under the census project's rule for a form found after a miss that gives the printed main numbers, the study is filed at level 5, with the mark "form chosen after the miss" (ruling of the project lead, 29 December 2026). The miss of the frozen form stays on record.

## 2. What the authors published
Two index files and a readme, in a public Google Drive folder linked from Casey Warman's web site (https://drive.google.com/drive/folders/15okKOsQdmpCLumlzSkljEuFhiMOXQCHr). One file gives the indexes by 6-digit SOC code, and the other gives them by the occupation codes of the 2013 to 2017 American Community Survey. The census project's searches of 25 December 2026 (GitHub, Zenodo, DataCite, Hugging Face, the NBER and Bank of Canada pages) found no code. The journal page (Applied Economics, 2023), the live NBER page and the July 2020 version refused the script and were not read. OSF and Harvard Dataverse also refused the searches.

## 3. What was improved
Code that runs from the posted index file to Table 2 (folder `code/`). It takes weighted person counts of the 2013 to 2017 ACS 5-year public use microdata from the Census Bureau's API, as 24 small tabulations by occupation, employment status, class of worker and sex, split by age band and education band. It then applies the paper's sample (employed, not in unpaid family businesses, not in the military, ages 18 to 65), joins the indexes by occupation code, and computes the weighted shares. Besides the main cells it computes the rest of the Overall row of Table 2, the Non-medical, education and age rows, the two shares in the text, and the worker counts of Table 1. These come out of the same run.

## 4. How it was checked
The rule was fixed before any count was seen: within 4 percent and the same direction. In addition, because a wrong variant of the sample also falls inside the 4 percent band, the number must round to the printed three decimals.

| Number | Ours | Printed | Result |
|---|---|---|---|
| Women in occupations with both indexes at least 0.5 (Table 2, Overall) | 0.2436 | 0.243 | Miss: in the band, rounds to 0.244 |
| Men, same | 0.1206 | 0.120 | Miss: in the band, rounds to 0.121 |
| Other cells of the Overall row (8 cells) | within 1.5 percent | Table 2 | Passed |
| Share of workers in high-risk occupations (text, page 5) | 0.179 | "around 17.9%" | Passed |
| Share in low-risk occupations (text, page 5) | 0.318 | "a little less than 32%" | Passed |
| Non-medical, education and age rows, both indexes at least 0.5 (12 cells) | within 1 percent | Table 2 | Passed |
| Worker counts of Table 1 (30 occupations) | 9 equal to the person, 29 within 4 percent | Table 1 | 29 of 30 passed |

Four planted errors were run through the same checks: no weights, no age filter, indexes joined one row off, and the cut-off on one index only. Each fails, either by the 4 percent band of the main cells or by the Table 1 counts. A second run from a clean copy gave identical files.

Forms run after the result:
- Keeping members of the armed forces who report a civilian occupation gives 0.2435 and 0.1204 (unrounded 0.24350 and 0.12043), which round to the printed 0.243 and 0.120, and all 30 Table 1 counts equal to the person. This form was chosen after the miss. It sets the level at 5 under the census project's rule for such forms; the frozen form above remains the result fixed in advance. The paper says that workers "in the military" are excluded. This reading suggests the exclusion worked through the military occupation codes, which have no index.
- Ten residual "all other" occupation codes of the survey (0.7 percent of the weighted sample) have no index in the posted file. Counting them as not at risk gives 0.2419 and 0.1198. Counting them as at risk gives 0.2489 and 0.1262.

## 5. What it does not do
It does not rebuild the two indexes from O*NET. They are the authors' scores, taken as posted. It does not compute the rows by pay, because the paper does not say which earnings measure enters the state medians. It does not draw the maps by commuting zone or the comparison of 25 countries.

## 6. Choices the paper does not state
- The occupation codes of the survey are joined one to one to the posted codes. All 464 posted codes exist in the survey.
- The ten survey codes without an index are left out.
- "In the military" is read as members of the armed forces (employment status codes 4 and 5). This is the frozen choice. It decides the third decimal; the form found after the miss keeps armed-forces members with a civilian occupation (see section 4).
- Ages 18 to 65 are inclusive. The weight is the person weight. "High risk" means both indexes are at least 0.5, on the posted three-decimal values.
The list with each place in the paper is in `out/choices.tsv`, and the note fixed before the run is in `log/frozen.txt`.

## 7. How to get the data
- The authors' index file: the public Google Drive folder above, no sign-in.
- The survey counts: the Census Bureau's API for the 2017 ACS 5-year public use microdata (https://api.census.gov/data/2017/acs/acs5/pums). It needs a free key from the Census Bureau, which the code reads from a local file at run time. The 24 requests, with the key left out, are listed in `inputs/SOURCES.tsv`. In total they return about 11 MB.
- The repository holds no data.

## 8. How to run it
Python 3 with pandas and openpyxl. From the folder `improved/`, put the posted file `ONETforACS2013_2017_RTI_Risk3_share.xlsx` in `inputs/` and a Census API key in `~/.config/census/key` (or name the key file in `CENSUS_KEY_FILE`). Then run:
`python3 code/run_all.py inputs out` (fetches the tabulations once into `inputs/api/`, then computes the frozen run and every variant)
`python3 test/check.py out` (writes `out/checks.txt`)

## 9. Files
- `code/`: `run_all.py` (the chain), `settings.py` (every choice and variant), `fetch_api.py` and `census_api.py` (the survey counts).
- `test/`: the printed targets and the checks.
- `log/frozen.txt`: the note fixed before the run.
- `out/`: results of each run (`results_*.csv`), the checks of each run (`checks*.txt`) and `choices.tsv`.
- `inputs/SOURCES.tsv`: the address and checksum of each input. The inputs themselves are not in the repository.

## Note of 29 December 2026: the 10 percent match rule

On 29 December 2026 the project lead changed the census project's match rule: a re-run number matches when it is within 10 percent of the printed number and in the same direction. The condition that it also round to the printed digits was dropped, and a printed bound is compared as the printed number. The rules for a match stated in this file are those in force when it was written (within 4 percent, and in some cases rounding to the printed digits). Under the new rule the level of this study, 5 of 6, does not change. Under this rule the frozen form, 0.2436 and 0.1206 against 0.243 and 0.120, matches on its own; as section 4 says, a wrong variant of the sample also falls inside the band. The level is 5 under either form.

## Note of 30 December 2026: the mark "form chosen after the miss" dropped

On 30 December 2026 the project lead dropped the mark "form chosen after the miss" for this study. Under the match rule in force since 29 December 2026 (within 10 percent of the printed number, same direction) the form fixed before the run matches on its own: 0.2436 and 0.1206 against the printed 0.243 and 0.120, both within 1 percent. The level rests on that form. The run found after the earlier miss, which keeps armed-forces members with a civilian occupation (0.2435 and 0.1204, the printed digits and all 30 counts of Table 1), stays on record as a diagnostic. The level, 5 of 6, does not change.
