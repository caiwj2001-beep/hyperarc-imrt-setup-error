"""Participant-flow figure (Figure 1). Run from the repository root: python code/flow_figure.py"""
# -*- coding: utf-8 -*-
"""Figure 1: participant flow diagram (STROBE item 13)."""
import os
os.makedirs("outputs", exist_ok=True)
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Rectangle

plt.rcParams["font.family"] = "serif"
plt.rcParams["font.serif"] = ["Times New Roman", "DejaVu Serif"]
FIG = 8.0
fig, ax = plt.subplots(figsize=(FIG, FIG * 0.78), dpi=400)
ax.set_xlim(0, 10)
ax.set_ylim(0, 7.8)
ax.axis("off")


def box(x, y, w, h, title, body="", fs=10, bold_title=True):
    ax.add_patch(Rectangle((x, y), w, h, fill=False, lw=1.1, ec="black"))
    if body:
        ax.text(x + w / 2, y + h * 0.66, title, ha="center", va="center", fontsize=fs,
                fontweight="bold" if bold_title else "normal")
        ax.text(x + w / 2, y + h * 0.30, body, ha="center", va="center", fontsize=fs - 0.5, linespacing=1.35)
    else:
        ax.text(x + w / 2, y + h / 2, title, ha="center", va="center", fontsize=fs,
                fontweight="bold" if bold_title else "normal", linespacing=1.35)


def arrow(x1, y1, x2, y2):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=12,
                                 lw=1.0, color="black", shrinkA=0, shrinkB=0))


# eligibility
box(2.2, 6.55, 5.6, 1.0, "Assessed for eligibility",
    "77 patients receiving intracranial stereotactic or\nconventional radiotherapy, January-August 2025", fs=9.6)
# exclusion (right)
box(8.05, 5.75, 1.9, 1.35, "Excluded (n = 21)", "conventional fractionation;\nno per-fraction pre-treatment\nCBCT; incomplete treatment",
    fs=7.6, bold_title=True)
arrow(7.8, 7.05, 8.05, 6.7)
arrow(5.0, 6.55, 5.0, 5.95)
# included
box(2.0, 4.75, 6.0, 1.2, "Included: 56 patients, 273 kilovoltage CBCT records",
    "26 patients treated with HyperArc and 30 with conventional IMRT;\nall patients had a pre-treatment CBCT before every delivered fraction",
    fs=9.2)
# branch arrows
arrow(3.6, 4.75, 3.0, 4.05)
arrow(6.4, 4.75, 7.0, 4.05)
# two groups
box(0.95, 3.05, 4.1, 1.0, "HyperArc: 26 patients", "139 pre-treatment CBCT records", fs=9.4)
box(4.95, 3.05, 4.1, 1.0, "Conventional IMRT: 30 patients", "134 pre-treatment CBCT records", fs=9.4)
# subsets from HyperArc
arrow(2.3, 3.05, 2.3, 2.35)
arrow(6.15, 3.05, 6.15, 2.42)
box(0.55, 1.35, 3.5, 1.0, "Non-coplanar MV imaging: 6 patients",
    "69 images: 45\u00b0 n = 25, 315\u00b0 n = 22, 90\u00b0 n = 23\u2013? "  # placeholder replaced below
    , fs=8.6)
box(4.35, 1.30, 3.65, 1.10, "Post-treatment CBCT: 9 images",
    "5 randomly selected patients, 9 imaged fractions\n(one image after each of those fractions)", fs=8.4)
# analysis box
box(1.55, 0.08, 6.9, 0.98, "Analyses",
    "Primary: per-patient mean error, 26 vs 30 patients (one value per patient)\n"
    "Secondary: per-fraction comparison, 273 CBCT records\n"
    "Subsets: descriptive only, no testing", fs=8.4)
arrow(2.3, 1.30, 2.9, 1.07)
arrow(6.15, 1.30, 6.5, 1.07)

# fix the MV box text properly
for t in ax.texts:
    if t.get_text().startswith("69 images"):
        t.set_text("69 images: 45\u00b0 n = 25, 315\u00b0 n = 22, 90\u00b0 n = 22")

plt.subplots_adjust(0, 0, 1, 1)
out = "outputs/Figure_1_flow.tif"
import os
os.makedirs(os.path.dirname(out), exist_ok=True)
fig.savefig(out, dpi=400, format="tiff", pil_kwargs={"compression": "tiff_lzw"}, facecolor="white")
fig.savefig(out.replace("_flow.tif", "_flow_preview.png"), dpi=150, facecolor="white")
print("saved", out)
