# -*- coding: utf-8 -*-
"""
11_ml_recategorization_trace.py
Reconstructs, record by record, what changed between the deposited versions of the Mercado Livre table
and tests which changes the keyword rules of Supplementary Script 1 (04c) can and cannot explain.
Inputs (data/processed/): dados_ml_unificados.csv, ml_recategorized_en.csv, ml_recategorized_en_final.csv,
                          ml_recategorized_scientific_final.csv
Output: output/ml_pipeline_trace.xlsx
Run from the repository root:  python scripts/11_ml_recategorization_trace.py
"""
import re, sys, unicodedata
from pathlib import Path
import numpy as np, pandas as pd

D = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("data/processed")
OUT = Path("output"); OUT.mkdir(exist_ok=True)

uni = pd.read_csv(D/"dados_ml_unificados.csv", low_memory=False) if (D/"dados_ml_unificados.csv").exists() else pd.read_csv(D/"ml_unified_listings.csv", low_memory=False)
en  = pd.read_csv(D/"ml_recategorized_en.csv", low_memory=False)
fin = pd.read_csv(D/"ml_recategorized_en_final.csv", low_memory=False)
sci = pd.read_csv(D/"ml_recategorized_scientific_final.csv", low_memory=False)

# ---- 04c rules (same patterns and order as Supplementary Script 1)
RULES = [("Health", r"hemocura|hepatox|rem[eé]dio|parar de fumar|sabonete|pomada|curativo|onico|micose|antipulgas|antissept|antissépt"),
         ("Food", r"alho|goiabada|chorizo|sal de cura"),
         ("Nutraceuticals", r"kombucha"),
         ("Tea", r"\b(ch[aá]|tea)\b"),
         ("Nutraceuticals", r"fitoter|funcional|capsul|c[aá]psul|gotas|xarope|extrato|comprim|s[ée]rum|syrup"),
         ("Nutraceuticals", r"a[cç]afr[aã]o|c[uú]rcuma|turmeric|gengibre|ginger"),
         ("Dietary Supplements", r"aliment[ií]cio|suplement|nutrac|bem[- ]?estar|sa[uú]de"),
         ("Seeds", r"sement|seed|semente"),
         ("Jardim e Ar Livre", r"garden|jardim|ar livre|outdoor"),
         ("Plants", r"plant|planta"),
         ("Spices", r"especi|spice")]
def rule04c(t):
    t = str(t).lower()
    for i, (c, p) in enumerate(RULES, 1):
        if re.search(p, t): return c, i
    return None, None
EXCL1 = r"licor|cura[cç]au|absinto|marula"
EXCL2 = r"kit c/ .*caixas|livro"

# ---- row keys (a listing can appear in several rows, one per category retrieved)
K = ["source", "ID", "CATEGORY_raw"]
for d in (en, fin): d["occ"] = d.groupby(K).cumcount()
K2 = K + ["occ"]
mg = en[K2 + ["TITLE", "TITLE_norm", "CATEGORY_final"]].merge(
        fin[K2 + ["CATEGORY_final"]], on=K2, how="left", suffixes=("_en", "_fin"), indicator=True)
mg["removed"] = mg["_merge"].eq("left_only")
mg["rule_04c"], mg["rule_no"] = zip(*mg.TITLE_norm.map(rule04c))

# ---- 1) flow counts
n_unified, n_en, n_fin, n_sci = len(uni), len(en), len(fin), len(sci)
dedup = sci.drop_duplicates(["source", "ID"])
flow = pd.DataFrame([
    ("Unified table (71 filtered sheets)", n_unified, uni[["source","ID"]].drop_duplicates().shape[0]),
    ("After first pass (ml_recategorized_en)", n_en, en[["source","ID"]].drop_duplicates().shape[0]),
    ("After exclusions + second pass (en_final)", n_fin, fin[["source","ID"]].drop_duplicates().shape[0]),
    ("After scientific-name detection (no row change)", n_sci, sci[["source","ID"]].drop_duplicates().shape[0]),
    ("Deduplicated by (source, ID)", len(dedup), len(dedup)),
], columns=["stage", "rows", "unique (source, ID)"])

# ---- 2) first pass
first = pd.crosstab(en.CATEGORY_raw, en.CATEGORY_final, margins=True)

# ---- 3) exclusions
ex = mg[mg.removed].copy()
ex["reason"] = np.where(ex.TITLE_norm.str.lower().str.contains(EXCL1), "liqueur/absinto/marula",
                np.where(ex.TITLE_norm.str.lower().str.contains(EXCL2), "box/book", "no rule matched"))
ex_tab = ex.reason.value_counts().rename_axis("reason").reset_index(name="rows")

# ---- 4) second pass: records marked 'To Review' in the first pass
tr = mg[(mg.CATEGORY_final_en == "To Review")].copy()
def status(r):
    if r.removed: return "removed (exclusion or no rule)"
    if r.rule_04c is None: return "reclassified, NOT explained by 04c rules"
    return "reclassified, 04c rule agrees" if r.rule_04c == r.CATEGORY_final_fin else "reclassified, 04c rule gives another category"
tr["status"] = tr.apply(status, axis=1)
second = tr.status.value_counts().rename_axis("status").reset_index(name="rows")
second_cat = pd.crosstab(tr[~tr.removed].CATEGORY_final_fin, tr[~tr.removed].status)

# ---- 5) category changes outside 'To Review' (the 1,747)
bo = mg[~mg.removed & (mg.CATEGORY_final_en != "To Review")].copy()
ch = bo[bo.CATEGORY_final_en != bo.CATEGORY_final_fin].copy()
ch["04c_rule_agrees"] = ch.rule_04c.eq(ch.CATEGORY_final_fin)
trans = pd.crosstab(ch.CATEGORY_final_en, ch.CATEGORY_final_fin, margins=True)
ch_sum = pd.DataFrame({"records changed": [len(ch)],
                       "changed rows with a 04c keyword match": [int(ch.rule_04c.notna().sum())],
                       "04c rule gives the deposited category": [int(ch["04c_rule_agrees"].sum())]})
# rows that matched a rule but kept their category (to see whether the rule set was applied to all rows)
keep = bo[bo.CATEGORY_final_en == bo.CATEGORY_final_fin]
keep_sum = pd.DataFrame({"unchanged rows": [len(keep)],
                         "with a 04c match": [int(keep.rule_04c.notna().sum())],
                         "04c match equals current category": [int((keep.rule_04c == keep.CATEGORY_final_fin).sum())]})

# ---- 6) does running 04c as published reproduce en_final?
d = en[~en.TITLE_norm.str.lower().str.contains(EXCL1)].copy()
d["cf"] = [c if c != "To Review" else (rule04c(t)[0] or "To Review") for c, t in zip(d.CATEGORY_final, d.TITLE_norm)]
d = d[~d.TITLE_norm.str.lower().str.contains(EXCL2)]
rep = pd.DataFrame([("Rows in deposited ml_recategorized_en_final.csv", n_fin),
                    ("Rows produced by running 04c on ml_recategorized_en.csv", int((d.cf != "To Review").sum())),
                    ("Unique (source, ID) in deposited file", fin[["source","ID"]].drop_duplicates().shape[0]),
                    ("Unique (source, ID) produced by 04c", d[d.cf != "To Review"][["source","ID"]].drop_duplicates().shape[0])],
                   columns=["check", "value"])

# ---- 7) deduplication
g = sci.groupby(["source", "ID"]).CATEGORY_final.nunique()
ded = pd.DataFrame([("Rows before deduplication", len(sci)), ("Unique (source, ID)", len(g)),
                    ("Pairs in more than one final category", int((g > 1).sum())),
                    ("Share of pairs in more than one category", round((g > 1).mean()*100, 2)),
                    ("Tea share keeping first row (%)", round((dedup.CATEGORY_final == "Tea").mean()*100, 2)),
                    ("Tea share keeping last row (%)", round((sci.drop_duplicates(["source","ID"], keep="last").CATEGORY_final == "Tea").mean()*100, 2))],
                   columns=["item", "value"])
same = fin[["source","ID","CATEGORY_raw","CATEGORY_final"]].reset_index(drop=True).equals(sci[["source","ID","CATEGORY_raw","CATEGORY_final"]].reset_index(drop=True))

with pd.ExcelWriter(OUT/"ml_pipeline_trace.xlsx") as xw:
    flow.to_excel(xw, sheet_name="1_flow_counts", index=False)
    first.to_excel(xw, sheet_name="2_first_pass")
    ex_tab.to_excel(xw, sheet_name="3_exclusions", index=False)
    ex[["source","ID","TITLE","CATEGORY_raw","CATEGORY_final_en","reason"]].to_excel(xw, sheet_name="3b_excluded_rows", index=False)
    second.to_excel(xw, sheet_name="4_second_pass", index=False)
    second_cat.to_excel(xw, sheet_name="4b_second_pass_by_cat")
    tr[["source","ID","TITLE","CATEGORY_raw","CATEGORY_final_fin","rule_04c","status"]].to_excel(xw, sheet_name="4c_to_review_rows", index=False)
    ch_sum.to_excel(xw, sheet_name="5_changed_1747", index=False)
    keep_sum.to_excel(xw, sheet_name="5b_unchanged_rows", index=False)
    trans.to_excel(xw, sheet_name="5c_transitions")
    ch[["source","ID","TITLE","CATEGORY_raw","CATEGORY_final_en","CATEGORY_final_fin","rule_04c","04c_rule_agrees"]].to_excel(xw, sheet_name="5d_changed_rows", index=False)
    rep.to_excel(xw, sheet_name="6_04c_replication", index=False)
    ded.to_excel(xw, sheet_name="7_dedup", index=False)
print(flow.to_string(index=False)); print(ex_tab.to_string(index=False)); print(second.to_string(index=False))
print(ch_sum.to_string(index=False)); print(keep_sum.to_string(index=False)); print(rep.to_string(index=False)); print(ded.to_string(index=False))
print("en_final and scientific_final identical in key/category columns:", same)
