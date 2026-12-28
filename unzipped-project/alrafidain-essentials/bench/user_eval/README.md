# Collecting a larger labelled set
labels.csv: id, sha256, ground_truth (original | ai_generated | ai_edited | manipulated), label_source, device (camera model),
tool (editor or AI tool), group (same value for a source photo and everything made from it), split (dev | test).
* Send original files, not screenshots or messaging-app copies.
* Include several camera models, several AI tools, and ordinary (non-AI) edits, which are currently missing.
* Keep a group entirely in one split. Never tune on `test`.
* The four images already seen shaped a rule, so they stay in `dev`.
