"""Quantify cross-analyte clinical coherence of labsynth v0.1 contents (all 12).

Run from a worktree of tag labsynth-v0.1 (v0.1 is no longer on the main branch)."""
import json, glob
from collections import Counter
c = Counter(); n = Counter(); examples = []
for f in sorted(glob.glob("datasets/labsynth/v0.1/content/*.json")):
    d = json.load(open(f, encoding="utf-8"))
    v = {r["key"]: r for r in d["rows"]}
    num = lambda k: float(v[k]["value_num"]) if k in v and v[k]["value_num"] else None
    si = d["unit_system"] == "si"
    # red-cell indices: MCV = HCT/RBC*10 (HCT in %), MCH = HGB/RBC*10 (HGB g/dL)
    if all(k in v for k in ("RBC", "HGB", "HCT", "MCV", "MCH")):
        rbc, hgb, hct = num("RBC"), num("HGB"), num("HCT")
        if si: hgb, hct = hgb / 10, hct * 100
        n["rbc_indices"] += 1
        mcv_calc, mch_calc = hct / rbc * 10, hgb / rbc * 10
        if abs(mcv_calc - num("MCV")) / num("MCV") > 0.10 or abs(mch_calc - num("MCH")) / num("MCH") > 0.10:
            c["rbc_indices"] += 1; examples.append((d["content_id"], "MCV calc %.0f vs %.1f; MCH calc %.1f vs %.1f" % (mcv_calc, num("MCV"), mch_calc, num("MCH"))))
    if all(k in v for k in ("NEUT_PCT", "LYMPH_PCT", "MONO_PCT", "EOS_PCT")):
        n["diff_sum"] += 1
        s = sum(num(k) for k in ("NEUT_PCT", "LYMPH_PCT", "MONO_PCT", "EOS_PCT"))
        if not 95 <= s <= 101: c["diff_sum"] += 1; examples.append((d["content_id"], "differential sums to %.1f%%" % s))
    if all(k in v for k in ("WBC", "NEUT_PCT", "NEUT_ABS")):
        n["anc"] += 1
        calc = num("WBC") * num("NEUT_PCT") / 100
        if abs(calc - num("NEUT_ABS")) / calc > 0.10: c["anc"] += 1; examples.append((d["content_id"], "ANC calc %.2f vs printed %.2f" % (calc, num("NEUT_ABS"))))
    if all(k in v for k in ("CHOL", "HDL", "NONHDL")):
        n["nonhdl"] += 1
        calc = num("CHOL") - num("HDL")
        if abs(calc - num("NONHDL")) > (0.15 if si else 5): c["nonhdl"] += 1; examples.append((d["content_id"], "non-HDL calc %.1f vs %.1f" % (calc, num("NONHDL"))))
    if all(k in v for k in ("CHOL", "HDL", "TRIG", "LDL")):
        n["ldl_friedewald"] += 1
        calc = num("CHOL") - num("HDL") - num("TRIG") / (2.2 if si else 5)
        if abs(calc - num("LDL")) > (0.3 if si else 10): c["ldl_friedewald"] += 1; examples.append((d["content_id"], "LDL(calc) Friedewald %.1f vs printed %.1f" % (calc, num("LDL"))))
    if "U_GLU" in v and "GLU" in v:
        n["glycosuria"] += 1
        g = num("GLU") * (18 if si else 1)
        if v["U_GLU"]["qual_value"] != "Negative" and g < 180: c["glycosuria"] += 1; examples.append((d["content_id"], "urine glucose %s with serum glucose %.0f mg/dL" % (v["U_GLU"]["qual_value"], g)))
    if "U_BLD" in v and "U_RBC" in v:
        n["blood_vs_rbc"] += 1
        if (v["U_BLD"]["qual_value"] == "Negative") != (num("U_RBC") <= 2): c["blood_vs_rbc"] += 1; examples.append((d["content_id"], "dipstick blood %s vs urine RBC %s/HPF" % (v["U_BLD"]["qual_value"], v["U_RBC"]["value_num"])))
    if "U_LEU" in v and "U_WBC" in v:
        n["le_vs_wbc"] += 1
        if (v["U_LEU"]["qual_value"] == "Negative") != (num("U_WBC") <= 5): c["le_vs_wbc"] += 1; examples.append((d["content_id"], "leukocyte esterase %s vs urine WBC %s/HPF" % (v["U_LEU"]["qual_value"], v["U_WBC"]["value_num"])))
    if "CREA" in v and "EGFR" in v:
        n["egfr_vs_crea"] += 1
        cr = num("CREA") / (88.4 if si else 1); e = v["EGFR"]
        egfr = 90.0 if e["comparator"] == ">" else float(e["value_num"])
        if (cr > 1.3 and egfr >= 90) or (cr < 0.9 and egfr < 60): c["egfr_vs_crea"] += 1; examples.append((d["content_id"], "creatinine %.2f mg/dL vs eGFR %s%s" % (cr, e["comparator"] or "", e["value_num"])))
print({k: f"{c[k]}/{n[k]}" for k in n})
for e in examples: print(*e)
