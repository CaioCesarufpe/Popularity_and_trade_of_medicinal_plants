"""10_ml_anvisa_gt_comparison.py
Entry-level comparison of the three sources (Mercado Livre, ANVISA, Google Trends).
Reproduces the tests reported in Results (Fisher's exact and two-sided Mann-Whitney U):
  (1) presence of title-verified listings x valid ANVISA registration (Fisher);
  (2) number of title-verified listings, entries with x without valid registration (Mann-Whitney);
  (3) number of title-verified listings, 23 entries eligible for the interrupted time series
      (sufficient search signal before Feb 2009) x the other 48 entries (Mann-Whitney).
Inputs : entries_three_dimensions.csv  (08_ml_title_audit.py; columns label, anvisa, status)
         ml_listings_title_audit.csv   (08_ml_title_audit.py; columns source, named)
Outputs: ml_anvisa_gt_tests.csv, ml_anvisa_gt_entry_counts.csv
Usage  : python 10_ml_anvisa_gt_comparison.py [entries.csv] [audit.csv] [outdir]
"""
import sys, os, unicodedata
import pandas as pd
from scipy.stats import fisher_exact, mannwhitneyu

ENT = sys.argv[1] if len(sys.argv) > 1 else "entries_three_dimensions.csv"
AUD = sys.argv[2] if len(sys.argv) > 2 else "ml_listings_title_audit.csv"
OUT = sys.argv[3] if len(sys.argv) > 3 else "."
os.makedirs(OUT, exist_ok=True)


def norm(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode()
    return s.lower().strip()


ent = pd.read_csv(ENT)
aud = pd.read_csv(AUD)
ent["key"] = ent["label"].map(norm)
aud["key"] = aud["source"].map(norm)
named = aud["named"].astype(str).str.lower().isin(["true", "1"])
verified = aud[named].groupby("key").size()
unmatched = sorted(set(verified.index) - set(ent["key"]))
if unmatched:
    raise SystemExit(f"Labels in audit file without an entry: {unmatched}")

ent["verified"] = ent["key"].map(verified).fillna(0).astype(int)
ent["present"] = ent["verified"] > 0
ent["valid_registration"] = ent["anvisa"].isin(["V", "C/V"])
ent["eligible_its"] = ent["status"].eq("eligible")
assert len(ent) == 71

A, B = ent[ent.valid_registration], ent[~ent.valid_registration]
table = [[int(A.present.sum()), int((~A.present).sum())],
         [int(B.present.sum()), int((~B.present).sum())]]
E, O = ent[ent.eligible_its], ent[~ent.eligible_its]

rows = [
    ("entries_total", len(ent)),
    ("listings_title_verified_total", int(ent.verified.sum())),
    ("entries_with_verified_listings", int(ent.present.sum())),
    ("valid_registration_entries", len(A)),
    ("valid_registration_with_verified", table[0][0]),
    ("no_valid_registration_entries", len(B)),
    ("no_valid_registration_with_verified", table[1][0]),
    ("pct_with_verified_valid", round(100 * table[0][0] / len(A), 1)),
    ("pct_with_verified_no_valid", round(100 * table[1][0] / len(B), 1)),
    ("fisher_exact_p", fisher_exact(table)[1]),
    ("median_verified_valid", A.verified.median()),
    ("median_verified_no_valid", B.verified.median()),
    ("mannwhitney_registration_p", mannwhitneyu(A.verified, B.verified, alternative="two-sided")[1]),
    ("verified_listings_no_valid_registration", int(B.verified.sum())),
    ("pct_verified_listings_no_valid_registration", round(100 * B.verified.sum() / ent.verified.sum(), 1)),
    ("eligible_its_entries", len(E)),
    ("median_verified_eligible_its", E.verified.median()),
    ("median_verified_other_entries", O.verified.median()),
    ("mannwhitney_eligibility_p", mannwhitneyu(E.verified, O.verified, alternative="two-sided")[1]),
]
pd.DataFrame(rows, columns=["metric", "value"]).to_csv(os.path.join(OUT, "ml_anvisa_gt_tests.csv"), index=False)
ent[["label", "renisus_entry", "anvisa", "status", "verified", "present", "valid_registration", "eligible_its"]] \
    .to_csv(os.path.join(OUT, "ml_anvisa_gt_entry_counts.csv"), index=False)
print(pd.DataFrame(rows, columns=["metric", "value"]).to_string(index=False))
