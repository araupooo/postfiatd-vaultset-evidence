# VaultSet evidence pack

This pack documents the VaultSet transaction rules at pinned upstream
commit `0085a1ff885d6a446369cf73a4430f75af22be55`: its format and
feature gates (including the field-conditional permissioned-domains
gate), flag mask, preflight checks, owner-only preclaim with its
private-vault domain conditions, and the apply-time update order for
vault data, assets maximum and the share-issuance domain, together
with every result code and the negative cases between them.

Evidence lives in `evidence/2026-12-26-vaultset/`: `REPORT.md` carries the cited rules,
`INDEX.md` maps each claim to its citation and harness case, and
`harness/model.py` is a synthetic branch model (it does not execute
postfiatd and observes no ledger) whose output is recorded in
`logs/harness.json` and `logs/harness.log`. `MANIFEST.sha256` covers
seven evidence files, and `clean-clone-transcript.txt` records a
genuine clean-clone rerun.

Continuous integration (`.github/workflows/ci.yml`) reruns the
harness and asserts its pass result, runs the upstream pin script,
verifies the manifest, checks that a one-byte tamper is detected,
and repeats the harness and manifest checks from a clean clone.
`.github/workflows/tamper-abort.yml` is a manual workflow that
tampers with a copy of the evidence and expects manifest
verification to fail.

`ci-evidence.md` summarises local verification and is completed with
hosted run details after the repository is pushed.
