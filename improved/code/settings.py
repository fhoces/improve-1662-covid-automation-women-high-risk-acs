"""Every choice of the build, with its place in the paper (NBER WP 27249, revised November 2020). Frozen in log/frozen.txt."""

INDEX_FILE = "ONETforACS2013_2017_RTI_Risk3_share.xlsx"  # posted by the authors; merged on its column occ

# SOC major groups removed in the Non-medical row (footnote 15, printed page 8)
MEDICAL_SOC_MAJOR = ["29", "31"]

FROZEN = dict(
    esr=[1, 2],              # employed, civilians only: "employed workers", "exclude ... the military" (page 5)
    cow_drop=[8],            # "exclude workers in unpaid family businesses" (page 5)
    ages=["18to49", "50to65"],  # "between ages 18 and 65", inclusive (page 5; notes of Tables 1 and 2)
    unweighted=False,        # person weight PWGTP ("weighted counts", notes of Tables 1 and 2)
    cut=0.5,                 # "greater than or equal to 0.5" (page 5)
    unmatched="drop",        # OCCP codes absent from the posted file have no index (log/frozen.txt)
    shift_merge=False,
    one_index_only=False,
)

# Diagnostics (reported after the result) and planted errors (tests that must fail)
VARIANTS = {
    "D1_unmatched_zero": dict(unmatched="zero"),
    "D2_unmatched_high": dict(unmatched="high"),
    "D3_with_armed_forces": dict(esr=[1, 2, 4, 5]),
    "T1_unweighted": dict(unweighted=True),
    "T2_no_age_filter": dict(ages=["under18", "18to49", "50to65", "over65"]),
    "T3_shifted_merge": dict(shift_merge=True),
    "T4_one_index_only": dict(one_index_only=True),
}
