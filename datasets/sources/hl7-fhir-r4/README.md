# HL7 FHIR R4 example reports used as reference-interval sources

License: CC0 1.0 (HL7 FHIR specification, https://hl7.org/fhir/R4/license.html). FHIR is a
registered trademark of HL7. Copies kept here so that the provenance of every labsynth reference
interval is verifiable offline; `tests/test_synth.py::test_catalog_intervals_match_vendored_fhir_sources`
checks the catalogue against these files.

| File | sha256 | Used for |
|---|---|---|
| `diagnosticreport-example-ghp.json` | `6c7b7d2e16b14a280b978b71610f0f006aa37378870dbc868c4a38cf4a8f4901` | CBC, absolute differential, chemistry, liver |
| `diagnosticreport-example-lipids.json` | `978961180aa062ff68339ce186b04b91b9ffc0a61145a57e00cf0daa74fadf9f` | lipids |
| `diagnosticreport-examples-general.json` | `9050833463e060428a81fc5d99b37dcb68ad943f530bd99125a120a17c95a45e` | iron |

Acquisition (2026-11-25): extracted from `https://hl7.org/fhir/R4/examples-json.zip`
(sha256 of the zip as downloaded: `5b3da7fe910fcd20470d63365317bde3b230118844b8adf77e629fc55ebe2f28`).

Note: the individual pages `https://hl7.org/fhir/R4/<name>.json` currently serve a different
serialisation (different sha256: ghp `7f2f55dc...`, lipids `042176c9...`, general `f0bfc2a4...`). Their
content differs only in `meta` elements (test tags, `lastUpdated`); all Observation values and
reference ranges are identical (checked 2026-11-25). An independent reviewer reported the hash
mismatch: the hashes above refer to the zip members, which is now stated explicitly.
