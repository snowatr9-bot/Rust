# Licensing and privacy audit for 1.0.0 (not legal advice)
## CASIA and fusion
Source recorded in docs/REAL_DATA.md: images from the Kaggle mirror https://www.kaggle.com/datasets/sophatvathana/casia-dataset (masks: https://github.com/namtpham/casia1groundtruth). The project itself records "No authoritative licence text found: UNVERIFIED". A web search found CASIA described as published for
researchers to evaluate methods, and no grant to redistribute it or models trained on it. Permission is NOT confirmed.
Decision: the public build excludes fusion_full.joblib and fusion_content.joblib. The fusion tool reports "not included".
## Excluded from the public copy
The two model files; bench/results_real/*.jsonl and split.json (per-image CASIA-derived data); bench/user_eval (private samples and
their fingerprints); test_logs; git history. RAIW weights were never included.
## Included
Application code, web interface, desktop shell, tests, aggregate benchmark reports (numbers only), DejaVu fonts, RAIW code, notices.
## Privacy check
Searched the public copy for the private file names, the account name and build-machine paths: none found. It has no git history.
CI logs and release files in a NEW repository contain only synthetic test pictures.
## Limitations
No fusion score. Some screens and documents still describe fusion and its CASIA figures. 8 tests are skipped in this build.
Rust crate licences not audited. Practice-picture origin not independently verified. Results are leads, not proof.
## Proposed licence for the original code (NOT applied)
Apache-2.0: permissive, includes a patent grant, matches the RAIW code. MIT is the shorter alternative. Without a licence file,
others may view and download but have no permission to reuse.
