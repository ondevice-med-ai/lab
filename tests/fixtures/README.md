# Test fixtures

`runs/` holds two run directories used only as inputs to the report and provenance tests
(`tests/test_report.py`): a real pipeline-A development run on dev documents, scored with the current scorer,
and an earlier run whose scores predate score manifests (legacy path; it records pre-release versions). They are test data, not results:
EXP-001 results are published only from official runs under a freeze (see `experiments/EXP-001/PROTOCOL.md`).
