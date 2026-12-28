# -*- coding: utf-8 -*-
# 09_revised_figures.py  -  Figures 1-4 of the revised manuscript (170 mm wide, TIFF, 400 dpi); Figure 1 updated for the final database
# Usage: python 09_revised_figures.py <repository root> <folder with outputs of scripts 07 and 08> <output folder> [figures, e.g. 1,4]
# fig2_fits.csv (fitted trends of Figure 2) is written by 07b_export_figure2_fits.R
import sys, os, numpy as np, pandas as pd, matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Patch
from matplotlib.lines import Line2D
REPO, TAB, OUT = sys.argv[1:4]; os.makedirs(OUT, exist_ok=True)
FIGS = set(sys.argv[4].split(",")) if len(sys.argv) > 4 else set("1234")
mpl.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.labelsize": 9, "axes.titlesize": 9, "axes.titlelocation": "left", "legend.fontsize": 8,
    "legend.frameon": False, "xtick.labelsize": 7.5, "ytick.labelsize": 7.5, "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": .8, "savefig.dpi": 400, "figure.facecolor": "white", "axes.facecolor": "white", "savefig.facecolor": "white", "figure.autolayout": False})
W = 170/25.4; BLUE, ORANGE, GREY, LIGHT = "#0072B2", "#D55E00", "#6B6B6B", "#BDBDBD"
def save(fig, n):
    from PIL import Image
    p = os.path.join(OUT, f"Figure_{n}.tif"); fig.savefig(p, pil_kwargs={"compression": "tiff_lzw"})
    Image.open(p).convert("RGB").save(p, compression="tiff_lzw", dpi=(400, 400))   # RGB, no alpha channel; 170 mm wide at 400 dpi
    fig.savefig(os.path.join(OUT, f"Figure_{n}.png"), dpi=130); plt.close(fig)
def letter(ax, L, x, y): ax.text(x, y, L, transform=ax.transAxes, fontsize=11, fontweight="bold", ha="left", va="bottom")
def it(x):
    g, s = x.split(" ", 1); return rf"$\it{{{g}}}$ {s}" if s in ("spp.", "sp.") else rf"$\it{{{g}\ {s}}}$"
E = pd.read_csv(os.path.join(TAB, "entries_three_dimensions.csv")); short = dict(zip(E.gt_column, E.short))
if "1" in FIGS:
    # Figure 1: record flow
    fl = pd.read_csv(os.path.join(TAB, "ml_record_flow.csv")).set_index("step").n
    dec = pd.read_csv(os.path.join(REPO, "data", "processed", "ml_manual_decisions.csv"))
    RAW, fil, exc, rev, ded, ids, ver = (fl[k] for k in ("Raw records", "Filtered spreadsheets", "After exclusion rules", "After focal-group review", "Deduplicated (label, listing ID)", "Distinct listing IDs", "Title names the entry"))
    n_change, n_noent = int((dec.action == "change").sum()), int((E.records == 0).sum())
    fig = plt.figure(figsize=(W, 6.6)); ax = fig.add_axes([.01, .01, .98, .98]); ax.set_xlim(-.5, 100.5); ax.set_ylim(0, 100); ax.axis("off")
    def box(x, y, w, h, t, fc="white"): ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=1.2", fc=fc, ec="black", lw=.9)); ax.text(x + w/2, y + h/2, t, ha="center", va="center", fontsize=8)
    ar = lambda a, b, c="black": ax.annotate("", xy=b, xytext=a, arrowprops=dict(arrowstyle="-|>", lw=.9, color=c, shrinkA=0, shrinkB=0))
    H = 10.5
    main = [(89, "71 RENISUS entries, each searched with its scientific\nname, common names and synonyms, in ten categories\nand without a category filter"), (74, f"Raw records\nn = {RAW:,}"), (59, f"After manual filtering\nn = {fil:,} ({fl['Labels in the unified table']} labels)"),
            (44, f"After exclusion rules and recategorization\nn = {exc:,}"), (29, f"After review of products outside the focal group\nn = {rev:,}"), (14, f"Deduplicated analytical database\nn = {ded:,} records ({ids:,} listing IDs)")]
    for y, t in main: box(0, y, 54, H, t, "#DCEBF5" if y == 14 else "#F2F2F2")
    side = [f"{RAW-fil:,} records removed by hand\n({fl['Spreadsheets without records']} entries left without records)", f'{fil-exc} records removed: liqueurs and\ntitles with "absinto" (31), boxes and books (10),\nno assignable category (4)',
            f"{exc-rev} records removed in the review\n({n_change} further records reclassified;\n{n_noent} entries now without records)", f"{rev-ded:,} repeated (label, listing ID)\npairs removed"]
    for (a, _), (b, _) in zip(main[:-1], main[1:]): ar((27, a), (27, b + H))
    for (a, _), t in zip(main[1:5], side): ar((27, a - 2.25), (59, a - 2.25), GREY); ax.text(60, a - 2.25, t, ha="left", va="center", fontsize=8)
    box(0, 0, 44, 10.5, f"Title names the entry\nn = {ver:,} ({100*ver/ded:.1f}%); {fl['Labels with a title naming the entry']} entries", "#DCEBF5"); box(52, 0, 44, 10.5, f"Title does not name the entry\nn = {ded-ver:,} ({100*(ded-ver)/ded:.1f}%)")
    ar((27, 14), (22, 10.5)); ar((38, 14), (66, 10.5)); ax.text(58, 12.2, "Title audit", fontsize=8, va="center"); save(fig, 1)
if "2" in FIGS:
    # Figure 2: example series
    g = pd.read_excel(os.path.join(REPO, "data", "raw", "gtrends_monthly_raw.xlsx")); g["date"] = pd.to_datetime(g.date); F = pd.read_csv(os.path.join(TAB, "fig2_fits.csv"), parse_dates=["date"]); bd = pd.Timestamp("2009-02-01")
    fig, axs = plt.subplots(2, 2, figsize=(W, 4.9)); fig.subplots_adjust(left=.085, right=.985, top=.93, bottom=.17, hspace=.45, wspace=.2)
    for ax, (k, nm, n2), L in zip(axs.flat, [("allium", "Allium sativum", "positive change"), ("glycine", "Glycine max", "positive change"), ("bauhinia", "Bauhinia spp.", "negative change"), ("kalanchoe", "Kalanchoe pinnata", "no signal before 2009")], "ABCD"):
        ax.plot(g.date, g[k], color=LIGHT, lw=.9); ax.axvline(bd, color="black", lw=.8, ls=":")
        q = F[F.gt_column == k]
        if len(q):
            a, b = q[q.date < bd], q[q.date >= bd]; ax.plot(a.date, a.trend, color=BLUE, lw=1.8, zorder=4); ax.plot(b.date, b.trend, color=BLUE, lw=1.8, zorder=4); ax.plot(b.date, b.counter, color=ORANGE, lw=1.4, ls=(0, (4, 2)), zorder=3)
        ax.set_title(f"{it(nm)}: {n2}", fontsize=8.5); letter(ax, L, -.13, 1.04); ax.set_ylim(-4, 106); ax.set_yticks([0, 50, 100]); ax.set_xlim(pd.Timestamp("2003-06-01"), pd.Timestamp("2024-07-01")); ax.set_xticks([pd.Timestamp(f"{y}-01-01") for y in (2005, 2010, 2015, 2020)]); ax.set_xticklabels([2005, 2010, 2015, 2020])
    for a in axs[:, 0]: a.set_ylabel("Google Trends index")
    for a in axs[1]: a.set_xlabel("Year")
    fig.legend(handles=[Line2D([], [], color=LIGHT, lw=1.2, label="Monthly index"), Line2D([], [], color=BLUE, lw=1.8, label="Fitted trend"), Line2D([], [], color=ORANGE, lw=1.4, ls=(0, (4, 2)), label="Earlier trend, extended"), Line2D([], [], color="black", lw=.8, ls=":", label="February 2009")], loc="lower center", ncol=4); save(fig, 2)
if "3" in FIGS:
    # Figure 3: direction by specification and alternative break dates
    S = pd.read_csv(os.path.join(TAB, "its_revision_direction_by_specification.csv")).set_index("gt_column"); B = pd.read_csv(os.path.join(TAB, "its_revision_placebo_breaks.csv"), parse_dates=["date"])
    nm = dict(main="Main model", lag3="Lag 3", lag6="Lag 6", lag12="Lag 12", lag24="Lag 24", lag_auto="Automatic lag", beta="Beta regression", ols="OLS, seasonal", ols_original="OLS, not seasonal", no_season="No seasonal terms", symmetric="Symmetric window", pre_pandemic="Pre-pandemic window", platform="Platform changes")
    S = S[list(nm)]; order = S.assign(k=S.main*100 + S.sum(axis=1)).sort_values("k").index
    fig = plt.figure(figsize=(W, 7)); ax = fig.add_axes([.265, .41, .725, .54]); bx = fig.add_axes([.265, .105, .725, .135])
    ax.axvspan(-.5, .5, color="#EEEEEE", zorder=0)
    for i, e in enumerate(order):
        for j, c in enumerate(S.columns):
            v = S.loc[e, c]; ax.plot(j, i, marker="^" if v > 0 else "v" if v < 0 else ".", ms=6.5 if v else 3, color=BLUE if v > 0 else ORANGE if v < 0 else "#9A9A9A", ls="none")
    ax.set_xlim(-.6, 12.6); ax.set_ylim(-.7, 22.7); ax.set_xticks(range(13)); ax.set_xticklabels(nm.values(), rotation=40, ha="right"); ax.set_yticks(range(23)); ax.set_yticklabels([it(short[e]) for e in order]); ax.tick_params(length=0)
    ax.legend(handles=[Line2D([], [], marker="^", ls="none", color=BLUE, ms=6.5, label="Positive change"), Line2D([], [], marker="v", ls="none", color=ORANGE, ms=6.5, label="Negative change"), Line2D([], [], marker=".", ls="none", color="#9A9A9A", ms=5, label="None detected")], loc="lower center", bbox_to_anchor=(.5, 1), ncol=3); letter(ax, "A", -.35, 1.02)
    p0 = B[B.month == 62].iloc[0]; bx.plot(B.date, B.n_bh, color=GREY, lw=1.3); bx.plot(p0.date, p0.n_bh, "o", color=ORANGE, ms=6); bx.text(p0.date, 1.4, f"RENISUS: {p0.n_bh}", fontsize=8, ha="center"); bx.set_ylim(0, 23); bx.set_yticks([0, 10, 20]); bx.set_ylabel("Entries with\na change (of 23)"); bx.set_xlabel("Month in which the break is placed"); letter(bx, "B", -.35, 1.05); save(fig, 3)
if "4" in FIGS:
    # Figure 4: records per entry by registration
    E["valid"] = E.anvisa.isin(["V", "C/V"]); fig, axs = plt.subplots(1, 2, figsize=(W, 7.8), sharex=True); fig.subplots_adjust(left=.245, right=.985, top=.95, bottom=.105, wspace=.74)
    for ax, v, L, t in zip(axs, (True, False), "AB", (f"Valid registration ({E.valid.sum()})", f"No valid registration ({(~E.valid).sum()})")):
        q = E[E.valid == v].sort_values(["records_named", "records"]); y = np.arange(len(q)); ax.barh(y, q.records_named, color=BLUE, height=.72); ax.barh(y, q.records - q.records_named, left=q.records_named, color="white", edgecolor=GREY, lw=.7, height=.72)
        z = q.records.values == 0; ax.plot(np.full(z.sum(), 22), y[z], marker="x", ls="none", color=GREY, ms=3.8, mew=1); ax.set_yticks(y); ax.set_yticklabels([it(s) + (" ‡" if c == "C" else "") for s, c in zip(q.short, q.anvisa)], fontsize=7.2); ax.set_ylim(-.8, len(q) - .2); ax.set_xlim(0, 1120); ax.set_xticks([0, 500, 1000]); ax.set_title(t); ax.set_xlabel("Records on Mercado Livre"); ax.tick_params(axis="y", length=0); letter(ax, L, -.72, 1.005)
    fig.legend(handles=[Patch(fc=BLUE, label="Title names the entry"), Patch(fc="white", ec=GREY, label="Title does not name the entry"), Line2D([], [], marker="x", ls="none", color=GREY, ms=4, label="No records")], loc="lower center", ncol=3); save(fig, 4)
