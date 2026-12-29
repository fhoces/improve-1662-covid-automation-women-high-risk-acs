# COVID-19 and Implications for Automation (Chernoff and Warman, 2020): code of the census project

The report is [../IMPROVEMENT-REPORT.md](../IMPROVEMENT-REPORT.md). It says what was done, how it was checked, and how to run it.

- `code/run_all.py`: the chain, from the authors' index file and the survey counts to Table 2 and the Table 1 worker counts.
- `code/settings.py`: every choice, with its place in the paper, and the variants (diagnostics and planted errors).
- `code/fetch_api.py`, `code/census_api.py`: the 24 Census Bureau API tabulations; the key is read at run time and never written.
- `test/check.py`, `test/targets.tsv`, `test/table1_counts.tsv`: the printed numbers and the comparison.
- `log/frozen.txt`: the note written before any count was seen.
- `out/`: the results of each run and the checks.
