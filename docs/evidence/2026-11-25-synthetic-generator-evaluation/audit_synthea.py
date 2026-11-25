"""Cross-analyte coherence audit of Synthea laboratory observations (CSV export).

Usage: python audit_synthea.py <synthea_out>/csv/observations.csv
Generated for this evaluation with: java -jar synthea-with-dependencies.jar
  -s 20261125 -cs 20261125 -p 40 --exporter.fhir.export=false --exporter.csv.export=true Massachusetts
(Synthea master-branch-latest, 2026-11-20; Temurin JRE 21.0.13.1). Same checks as audit_labsynth_v0.1.py.
"""
import collections
import csv
import sys

enc = collections.defaultdict(dict)
values = collections.defaultdict(collections.Counter)
for r in csv.DictReader(open(sys.argv[1], encoding="utf-8")):
    if r["CATEGORY"] == "laboratory":
        enc[r["ENCOUNTER"]][r["CODE"]] = r["VALUE"]
        values[r["CODE"]][r["VALUE"]] += 1


def f(d, k):
    return float(d[k]) if k in d else None


c, n = collections.Counter(), collections.Counter()
for d in enc.values():
    if all(k in d for k in ("789-8", "718-7", "4544-3", "787-2", "785-6")):
        n["rbc_indices"] += 1
        rbc, hgb, hct = f(d, "789-8"), f(d, "718-7"), f(d, "4544-3")
        if abs(hct / rbc * 10 - f(d, "787-2")) / f(d, "787-2") > .1 or abs(hgb / rbc * 10 - f(d, "785-6")) / f(d, "785-6") > .1:
            c["rbc_indices"] += 1
    if all(k in d for k in ("770-8", "736-9", "5905-5", "713-8", "706-2")):
        n["diff_sum"] += 1
        if not 97 <= sum(f(d, k) for k in ("770-8", "736-9", "5905-5", "713-8", "706-2")) <= 103:
            c["diff_sum"] += 1
    if all(k in d for k in ("6690-2", "770-8", "751-8")):
        n["anc"] += 1
        calc = f(d, "6690-2") * f(d, "770-8") / 100
        if abs(calc - f(d, "751-8")) / max(calc, .01) > .1:
            c["anc"] += 1
    if all(k in d for k in ("2093-3", "2085-9", "2571-8", "18262-6")):
        n["ldl_friedewald"] += 1
        if abs(f(d, "2093-3") - f(d, "2085-9") - f(d, "2571-8") / 5 - f(d, "18262-6")) > 10:
            c["ldl_friedewald"] += 1
    if all(k in d for k in ("2160-0", "33914-3")):
        n["egfr_vs_creatinine"] += 1
        cr, eg = f(d, "2160-0"), f(d, "33914-3")
        if (cr > 1.5 and eg >= 90) or (cr < 0.8 and eg < 60):
            c["egfr_vs_creatinine"] += 1
    if "5792-7" in d and ("2345-7" in d or "2339-0" in d):
        n["glycosuria_with_normal_serum_glucose"] += 1
        if f(d, "5792-7") > 0 and (f(d, "2345-7") or f(d, "2339-0")) < 180:
            c["glycosuria_with_normal_serum_glucose"] += 1
    if all(k in d for k in ("2885-2", "1751-7", "10834-0")):
        n["globulin"] += 1
        if abs(f(d, "2885-2") - f(d, "1751-7") - f(d, "10834-0")) > .3:
            c["globulin"] += 1
    if all(k in d for k in ("2502-3", "2498-4", "2500-7")):
        n["transferrin_saturation"] += 1
        if abs(f(d, "2498-4") / f(d, "2500-7") * 100 - f(d, "2502-3")) > 5:
            c["transferrin_saturation"] += 1
print({k: f"{c[k]}/{n[k]}" for k in n})
for code in ("5778-6", "32167-9", "25428-4", "5794-3"):
    print(code, values[code].most_common(3))
