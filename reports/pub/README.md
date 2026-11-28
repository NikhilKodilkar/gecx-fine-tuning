# GECX publication reports (`reports/pub/`)

**Ordering:** `GECX_NEXT_PHASE_MASTER_PLAN.md` supersedes `GECX_PUBLICATION_GAPS_PLAN.md` for phase order and what to run next.

## Ground rules

- **Frontier models = evaluation only.** Never use frontier outputs for training labels, data selection, few-shot pools, or prompt / hyperparameter tuning.
- **Paid personal API accounts** only (not Miratech or client projects). Record model IDs, versions, and run dates.
- **CallCenterEN is test-only** (CC BY-NC 4.0): never train on it; never commit its transcripts.

Every report in this folder should start with a **3-line summary**: what ran, the headline number, the main caveat.

**Phase 0:** DONE — see [`phase0_summary.md`](phase0_summary.md).
