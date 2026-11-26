# labsynth versions

| Version | Status | Where |
|---|---|---|
| v0.2 | current; used by EXP-001 | `datasets/labsynth/v0.2/` |
| v0.1 | internal engineering pilot (values not clinically coherent); removed from the main branch on 2026-11-26 | git tag `labsynth-v0.1` (generator code and generated files) |

v0.1 is referenced only by the first feasibility smoke (`experiments/EXP-001/runs/feasibility/20261125T01*`)
and by the coherence audit in `docs/evidence/2026-11-25-synthetic-generator-evaluation/`. To inspect or
re-score them, check out the tag in a separate worktree:

```
git worktree add ../omai-labsynth-v0.1 labsynth-v0.1
```
