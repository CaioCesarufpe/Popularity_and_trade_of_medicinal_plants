# -*- coding: utf-8 -*-
# =============================================================================
# 08_ml_title_audit.py   (added in revision; updated for the final database of 9,995 listings)
# Purpose : (i) count records at every step of the Mercado Livre pipeline; (ii) check whether the title of each
#           deduplicated record names the RENISUS entry it was assigned to (vernacular names or scientific name);
#           (iii) build the entry-level table that crosses Google Trends, Mercado Livre and ANVISA.
# Inputs  : data/raw/ml_sheets/*.xlsx, data/processed/ml_*.csv (including ml_brutos_unificados.csv, ml_recategorized_scientific_final.csv
#           and ml_recategorized_scientific_final_v2.csv, the output of 04f), data/raw/ANVISA_RESULTS.xlsx,
#           data/raw/renisus_knowledge_graph_ids.csv, its_revision_eligibility.csv and its_revision_main.csv (script 07)
# Usage   : python 08_ml_title_audit.py <repository root> <folder with script 07 outputs> <output folder>
# =============================================================================
import sys, re, glob, os, unicodedata
import pandas as pd
REPO, ITS, OUT = sys.argv[1:4]; os.makedirs(OUT, exist_ok=True)
def norm(s):
    s = unicodedata.normalize("NFKD", str(s).lower().strip())
    return "".join(c for c in s if not unicodedata.combining(c))
# label -> regular expression applied to the accent-free, lower-case title. Order = order of the RENISUS list.
PATTERNS = {
"milefolio": r"mil.{0,2}folio|mil.{0,3}folhas|achillea", "alho": r"\balhos?\b|allium sat", "babosa": r"babosa|\baloe",
"colonia": r"alpinia|(?<!capim )(?<!capim-)colonia", "acajaiba": r"caju|anacardium|acajaiba", "abacaxi": r"abacaxi|ananas com",
"pau-ferro": r"pau.{0,2}ferro|juca\b|caesalpinia fer|libidibia", "cajuru": r"cajuru|crajiru|pariri|arrabidaea|fridericia",
"absinto": r"absinto|losna|artemisia absinth", "carqueja amarga": r"carqueja|baccharis", "pata-de-vaca": r"pata.{0,4}vaca|bauhinia",
"picao preto": r"picao|bidens", "calendula": r"calendula", "andiroba": r"andirob|carapa guian", "guacatonga": r"guacatonga|casearia syl|bugre",
"camomila": r"camomil|matricaria|chamomil", "mastruco": r"mastru[cz]|erva.{0,4}santa maria|chenopodium|dysphania", "copaifera": r"copaif|copaib",
"baleeira": r"baleeira|balieira|cordia (verb|cura)|varronia", "cana-do-brejo": r"cana.{0,4}brejo|cana.{0,4}macaco|\bcostus",
"marassacaca": r"sacaca|croton (caju|zehn)|canela.{0,4}cunha", "acafrao": r"acafrao|curcuma|turmeric|curcumin", "alcachofra": r"alcachofra|cynara",
"veronica": r"veronica|dalbergia sub", "marupa": r"marupa|eleutherine", "cavalinha": r"cavalinha|equisetum", "mulungu": r"mulungu|erythrina",
"eucalipto azul": r"eucalipt|eucalyptus", "pitangueira": r"pitang|eugenia unif", "erva-doce": r"erva.{0,2}doce|funcho|foeniculum|fennel",
"soja": r"\bsoja\b|glycine|\bsoy", "garra-do-diabo": r"garra.{0,4}diabo|harpagophytum", "pinhao-roxo": r"pinhao.{0,2}roxo|jatropha",
"chamba": r"\bchamba\b|justicia pect|\banador\b", "folha da fortuna": r"folha.{0,4}fortuna|kalanchoe|bryophyllum|saiao|coirama",
"urtiga-branca": r"lamium|urtiga.{0,2}branca", "alecrim-pimenta": r"alecrim.{0,3}pimenta|lippia (sidoides|origanoides)",
"malva-das-boticas": r"\bmalva", "espinheira-santa": r"espinheira.{0,2}santa|maytenus|monteverdia", "poejo": r"poejo|mentha pul",
"menta": r"\bmentas?\b|hortela|\bmentha|peppermint", "guaco": r"guaco|mikania", "melao-sao-caetano": r"mel(ao|oes).{0,4}s(ao|\.)?.{0,2}caetano|momordica",
"amora": r"amora|amoreira|\bmorus", "alfavacao": r"alfavac|ocimum grat", "babassu": r"baba[cs]{1,2}u|orbignya|attalea", "maracuja": r"maracuj|passiflora",
"abacate": r"abacat|persea", "salsa": r"\bsalsa\b|salsinha|petroselinum", "erva-pombinha": r"quebra.{0,2}pedra|phyllanthus|erva.{0,2}pombinha",
"tanchagem": r"tanchagem|tan[sc]agem|transagem|plantago", "sete-dores": r"sete.{0,2}dores|boldo|plectranthus|coleus",
"erva-de-bicho": r"erva.{0,4}bicho|polygonum|persicaria", "beldroega": r"beldroega|portulaca", "goiaba": r"goiab|psidium guaj",
"roma": r"\bromas?\b|romanzeira|romazeira|punica|pomegranate", "cascara-sagrada": r"cascara.{0,2}sagrada|rhamnus|frangula", "arruda": r"arruda|ruta grav",
"chorao-aurea": r"chorao|salix|salgueiro", "aroeira": r"aroeir|arueir|schinus", "jurubeba-verdadeira": r"jurubeba|solanum pan",
"arnica-brasileira": r"arnica|solidago", "barbatimao": r"barbatim|stryphnodendron", "jambolao": r"jambol|jamel|syzygium (cumini|jamb)",
"ipe-roxo": r"ipe.{0,2}roxo|tabebuia|handroanthus|pau.{0,3}arco", "chinchilho": r"chinchilho|tagetes min|cravo.{0,4}defunto",
"trevo-vermelho": r"trevo.{0,2}vermelho|trifolium|red clover", "unha-de-gato": r"unha.{0,4}gato|uncaria",
"boldo-africano": r"boldo.{0,4}(african|baian)|vernonia cond|gymnanthemum|aluma", "assa-peixe": r"assa.{0,2}peixe|vernonia (poly|rufi)",
"gengibre": r"gengibre|ginger|zingiber"}
P = lambda f: os.path.join(REPO, "data", "processed", f)
uni, pre, rec = (pd.read_csv(P(f), dtype=str) for f in ("ml_unified_listings.csv", "ml_recategorized_scientific_final.csv", "ml_recategorized_scientific_final_v2.csv"))
raw = pd.read_csv(P("ml_brutos_unificados.csv"), dtype=str)
n_raw = int(raw.BY_POPULAR_NAME.isin(["TRUE", "FALSE"]).sum())   # one malformed row (no BY_POPULAR_NAME) is not counted as a record
sheets = {norm(os.path.splitext(os.path.basename(f))[0]): pd.read_excel(f, dtype=str) for f in glob.glob(os.path.join(REPO, "data", "raw", "ml_sheets", "*.xlsx"))}
ded = rec.drop_duplicates(["source", "ID"]).copy()
ded["label"], ded["title"] = ded.source.map(norm), ded.TITLE.map(norm)
ded["named"] = [bool(re.search(PATTERNS[a], b)) for a, b in zip(ded.label, ded.title)]
ver = ded[ded.named]
flow = [("Raw records", n_raw), ("Filtered spreadsheets", sum(len(d) for d in sheets.values())), ("Spreadsheets without records", sum(len(d) == 0 for d in sheets.values())),
        ("Unified table", len(uni)), ("Labels in the unified table", uni.source.map(norm).nunique()), ("After exclusion rules", len(pre)), ("After focal-group review", len(rec)), ("Deduplicated (label, listing ID)", len(ded)), ("Distinct listing IDs", ded.ID.nunique()),
        ("Labels", ded.label.nunique()), ("Title names the entry", len(ver)), ("Labels with a title naming the entry", ver.label.nunique())]
pd.DataFrame(flow, columns=["step", "n"]).to_csv(os.path.join(OUT, "ml_record_flow.csv"), index=False)
cat = pd.DataFrame({"all": ded.CATEGORY_final.value_counts(), "named": ver.CATEGORY_final.value_counts()}).fillna(0).astype(int).sort_values("all", ascending=False)
cat.to_csv(os.path.join(OUT, "ml_categories.csv"), index_label="category")
ded["scientific"] = ded.SCIENTIFIC_MATCH_TYPE.fillna("none")
nom = pd.DataFrame({"all": ded.scientific.value_counts(), "named": ded[ded.named].scientific.value_counts()}); nom.to_csv(os.path.join(OUT, "ml_nomenclature.csv"), index_label="scientific_name_in_title")
ids = pd.read_csv(os.path.join(REPO, "data", "raw", "renisus_knowledge_graph_ids.csv"))
anv = pd.read_excel(os.path.join(REPO, "data", "raw", "ANVISA_RESULTS.xlsx"), header=None).iloc[1:, :2]
ent = pd.DataFrame({"gt_column": ids.gt_column, "renisus_entry": ids.scientific_name_renisus.str.strip(), "label": list(PATTERNS), "anvisa": anv[1].fillna("none").str.strip().values, "anvisa_name": anv[0].values})
assert all(a.split()[0] == b.split()[0] for a, b in zip(ent.renisus_entry, ent.anvisa_name))
for c, d in (("rows_after_manual_filter", uni.assign(label=uni.source.map(norm))), ("records", ded), ("records_named", ver)):
    ent[c] = ent.label.map(d.groupby("label").size()).fillna(0).astype(int)
el = pd.read_csv(os.path.join(ITS, "its_revision_eligibility.csv")); ent = ent.merge(el, on="gt_column")
mn = pd.read_csv(os.path.join(ITS, "its_revision_main.csv"))[["gt_column", "slope_change", "q"]]; ent = ent.merge(mn, on="gt_column", how="left")
ent["trend_change"] = ["not assessed" if pd.isna(q) else "none detected" if q >= .05 else "positive" if b > 0 else "negative" for b, q in zip(ent.slope_change, ent.q)]
GENUS = set("aloe alpinia bauhinia copaifera cordia costus croton maytenus mentha mikania passiflora persea phyllanthus polygonum syzygium vernonia".split())
def short(g, e):
    w = re.sub(r"[*(),]", " ", e).split(); return "Morus sp." if g == "morus" else w[0] + " spp." if g in GENUS else " ".join(w[:2])
ent["short"] = [short(g, e) for g, e in zip(ent.gt_column, ent.renisus_entry)]
ent.drop(columns="anvisa_name").to_csv(os.path.join(OUT, "entries_three_dimensions.csv"), index=False)
pd.DataFrame({"label": list(PATTERNS), "renisus_entry": ent.renisus_entry, "pattern": list(PATTERNS.values())}).to_csv(os.path.join(OUT, "ml_title_dictionary.csv"), index=False)
ded[["source", "ID", "TITLE", "CATEGORY_final", "SCIENTIFIC_MATCH_TYPE", "named"]].to_csv(os.path.join(OUT, "ml_listings_title_audit.csv"), index=False)
print(dict(flow)); print(cat); print(nom); print(ent.trend_change.value_counts())
