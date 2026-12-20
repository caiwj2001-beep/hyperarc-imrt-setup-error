#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Reproduction analysis for:
"Setup Errors of Two Intracranial Stereotactic Workflows With Different Immobilization:
 A Cone-Beam CT Analysis of Translational and Rotational Errors"

Input : data/S1_Data.xlsx  (sheets: Data_dictionary, Data_S1a_CBCT_setup_errors,
        Data_S1b_MV_two_observers, Data_S1c_patients)
Output: outputs/table2.csv, table3.csv, table4.csv, tableS3.csv, model.txt

Requirements: python >= 3.9, numpy, pandas, scipy, openpyxl
Run: python analysis.py
"""
import collections
import os

import numpy as np
import openpyxl
from scipy import stats

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(HERE, "data", "S1_Data.xlsx")
OUT = os.path.join(HERE, "outputs")
os.makedirs(OUT, exist_ok=True)

AX = [("Anterior-posterior", "AP_abs_cm", "AP_cm", "cm"),
      ("Superior-inferior", "SI_abs_cm", "SI_cm", "cm"),
      ("Left-right", "LR_abs_cm", "LR_cm", "cm"),
      ("Pitch", "Pitch_abs_deg", "Pitch_deg", "deg"),
      ("Roll", "Roll_abs_deg", "Roll_deg", "deg"),
      ("Yaw", "Yaw_abs_deg", "Yaw_deg", "deg")]


def load(sheet):
    ws = openpyxl.load_workbook(DATA, data_only=True)[sheet]
    h = [c.value for c in ws[1]]
    return [dict(zip(h, r)) for r in ws.iter_rows(min_row=2, values_only=True)]


def fp(p):
    return "< 0.001" if p < 0.001 else f"{p:.3f}"


def per_patient(rows, col):
    d = collections.defaultdict(list)
    for r in rows:
        d[(r["Group"], r["Patient_code"])].append(r[col])
    return ([np.mean(v) for (g, _), v in d.items() if g == "HyperArc"],
            [np.mean(v) for (g, _), v in d.items() if g == "IMRT"])


def axis_row(rows, ab):
    a = [r[ab] for r in rows if r["Group"] == "HyperArc"]
    b = [r[ab] for r in rows if r["Group"] == "IMRT"]
    pa, pb = per_patient(rows, ab)
    u = stats.mannwhitneyu(a, b)
    return dict(
        ha=f"{np.mean(a):.3f} +/- {np.std(a, ddof=1):.3f}",
        ha_med=f"{np.median(a):.2f} ({np.percentile(a,25):.2f}-{np.percentile(a,75):.2f})",
        im=f"{np.mean(b):.3f} +/- {np.std(b, ddof=1):.3f}",
        im_med=f"{np.median(b):.2f} ({np.percentile(b,25):.2f}-{np.percentile(b,75):.2f})",
        p_fraction=fp(u.pvalue), p_patient=fp(stats.mannwhitneyu(pa, pb).pvalue),
        r=f"{1 - 2*u.statistic/(len(a)*len(b)):+.2f}", n=f"{len(a)}/{len(b)}")


def components(rows, sgn):
    d = collections.defaultdict(list)
    for r in rows:
        d[(r["Group"], r["Patient_code"])].append(r[sgn])
    out = {}
    for g in ("HyperArc", "IMRT"):
        vals = {k[1]: v for k, v in d.items() if k[0] == g}
        m = np.array([np.mean(v) for v in vals.values()])
        ns = np.array([len(v) for v in vals.values()], float)
        sds = np.array([np.std(v, ddof=1) if len(v) > 1 else np.nan for v in vals.values()])
        sigma = np.sqrt(np.nansum(sds**2 * (ns - 1)) / np.nansum(ns - 1))
        sigma_between = np.sqrt(max(np.var(m, ddof=1) - sigma**2 * np.mean(1 / ns), 0))
        out[g] = (float(m.mean()), float(sigma_between), float(sigma))
    return out


R = load("Data_S1a_CBCT_setup_errors")
MVR = load("Data_S1b_MV_two_observers")
PT = load("Data_S1c_patients")
assert len(R) == 273, f"expected 273 records, found {len(R)}"

lines = []
lines.append(f"records {len(R)}: HyperArc {sum(r['Group']=='HyperArc' for r in R)}, "
             f"IMRT {sum(r['Group']=='IMRT' for r in R)}; patients {len({r['Patient_code'] for r in R})}")
lines.append(f"MV images {len(MVR)} in {len({r['Patient_code'] for r in MVR})} patients; "
             f"patient sheet rows {len(PT)}")

with open(os.path.join(OUT, "table2.csv"), "w", encoding="utf-8") as fh:
    fh.write("axis,HyperArc_mean_sd,HyperArc_median_IQR,IMRT_mean_sd,IMRT_median_IQR,p_fraction,p_patient,r\n")
    for name, ab, sgn, unit in AX:
        s = axis_row(R, ab)
        fh.write(f"{name},{s['ha']},{s['ha_med']},{s['im']},{s['im_med']},{s['p_fraction']},{s['p_patient']},{s['r']}\n")
    v3 = [np.sqrt(r["AP_cm"]**2 + r["SI_cm"]**2 + r["LR_cm"]**2) for r in R]
    ha3 = [x for x, r in zip(v3, R) if r["Group"] == "HyperArc"]
    im3 = [x for x, r in zip(v3, R) if r["Group"] == "IMRT"]
    d3 = collections.defaultdict(list)
    for x, r in zip(v3, R):
        d3[(r["Group"], r["Patient_code"])].append(x)
    pa3 = [np.mean(v) for (g, _), v in d3.items() if g == "HyperArc"]
    pb3 = [np.mean(v) for (g, _), v in d3.items() if g == "IMRT"]
    u3 = stats.mannwhitneyu(ha3, im3)
    fh.write("3D vector,{:.3f} +/- {:.3f},{:.2f} ({:.2f}-{:.2f}),{:.3f} +/- {:.3f},{:.2f} ({:.2f}-{:.2f}),{},{},{:+.2f}\n".format(
        np.mean(ha3), np.std(ha3, ddof=1), np.median(ha3), np.percentile(ha3, 25), np.percentile(ha3, 75),
        np.mean(im3), np.std(im3, ddof=1), np.median(im3), np.percentile(im3, 25), np.percentile(im3, 75),
        fp(u3.pvalue), fp(stats.mannwhitneyu(pa3, pb3).pvalue), 1 - 2*u3.statistic/(len(ha3)*len(im3))))

with open(os.path.join(OUT, "table3.csv"), "w", encoding="utf-8") as fh:
    fh.write("axis,HyperArc_M,HyperArc_Sigma,HyperArc_sigma,IMRT_M,IMRT_Sigma,IMRT_sigma\n")
    for name, ab, sgn, unit in AX:
        c = components(R, sgn)
        fh.write(f"{name},{c['HyperArc'][0]:+.3f},{c['HyperArc'][1]:.3f},{c['HyperArc'][2]:.3f},"
                 f"{c['IMRT'][0]:+.3f},{c['IMRT'][1]:.3f},{c['IMRT'][2]:.3f}\n")
    fh.write(f"3D vector,{np.mean(ha3):.3f},-,-,{np.mean(im3):.3f},-,-\n")

with open(os.path.join(OUT, "table4.csv"), "w", encoding="utf-8") as fh:
    fh.write("axis,45deg,315deg,90deg,all,p\n")
    for name, key in (("Superior-inferior", "A_SI_cm"), ("Left-right", "A_LR_cm"), ("Yaw", "A_Yaw_deg")):
        cells = []
        groups = []
        for ang in (45, 315, 90):
            v = np.abs([r[key] for r in MVR if r["Couch_angle_deg"] == ang])
            groups.append(v)
            cells.append(f"{v.mean():.3f} +/- {v.std(ddof=1):.3f} ({v.max():.2f})")
        v = np.abs([r[key] for r in MVR])
        cells.append(f"{v.mean():.3f} +/- {v.std(ddof=1):.3f} ({v.max():.2f})")
        fh.write(f"{name}," + ",".join(cells) + f",{fp(stats.kruskal(*groups).pvalue)}\n")

# Supplementary Table S3: medians and p for four analysis sets, per fraction and per patient
NONMET = {"HA-05", "HA-06", "HA-20"}
sets_ = [("Primary dataset", R),
         ("Excluding non-metastatic targets", [r for r in R if r["Patient_code"] not in NONMET]),
         ("Excluding errors >= 1.0 cm", [r for r in R if abs(r["AP_cm"]) < 1.0 and abs(r["LR_cm"]) < 1.0 and abs(r["SI_cm"]) < 1.0]),
         ("Excluding pitch or roll values of exactly 3.0 deg",
          [r for r in R if not any(abs(r[k] - 3.0) < 1e-9 for k in ("Pitch_abs_deg", "Roll_abs_deg"))]),
         ("Excluding the patient treated in one fraction", [r for r in R if r["Patient_code"] != "HA-21"])]
with open(os.path.join(OUT, "tableS3.csv"), "w", encoding="utf-8") as fh:
    fh.write("axis,analysis_set,n_HyperArc,n_IMRT,HyperArc_median_IQR,IMRT_median_IQR,p\n")
    for name, ab, sgn, unit in AX:
        for level in ("per fraction", "per patient"):
            for label, sub in sets_:
                if level == "per fraction":
                    a = [r[ab] for r in sub if r["Group"] == "HyperArc"]
                    b = [r[ab] for r in sub if r["Group"] == "IMRT"]
                else:
                    a, b = per_patient(sub, ab)
                fh.write("{},{},{},{},{:.2f} ({:.2f}-{:.2f}),{:.2f} ({:.2f}-{:.2f}),{}\n".format(
                    name, f"{label}, {level}", len(a), len(b),
                    np.median(a), np.percentile(a, 25), np.percentile(a, 75),
                    np.median(b), np.percentile(b, 25), np.percentile(b, 75),
                    fp(stats.mannwhitneyu(a, b).pvalue)))

with open(os.path.join(OUT, "analysis_log.txt"), "w", encoding="utf-8") as fh:
    fh.write("\n".join(lines) + "\n")

print("\n".join(lines))
print("wrote:", ", ".join(sorted(os.listdir(OUT))))
