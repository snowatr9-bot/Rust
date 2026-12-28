# Evaluation on four user-labelled images
Far too few for any accuracy, rate or confidence statement. Images are not shipped; labels.csv holds their SHA-256.
Truth (from the owner): floor_with_cup original; floor_cup_removed AI-edited; girl_waterfall AI-edited; hiker_forest AI-generated.
"Flagged" counts as a positive. Inconclusive, insufficient and "AI declared, type undetermined" are not positives and never clear an image.
No threshold was changed. The declaration rule was changed after seeing these images, so they are no longer independent test data.

| Category (positives) | Before (rc6): TP / FP / FN | After (rc7): TP / FP / FN |
|---|---|---|
| AI-generated (hiker) | 1 / 2 (both edited photos) / 0 | 1 / 0 / 0 |
| AI-edited (cup removed, girl) | 0 / 0 / 2 | 0 / 0 / 2 (both report AI declared, type undetermined) |
| Forgery or manipulation, non-AI | no positive samples | no positive samples |
| Original camera photo (1) | flagged for forgery (splicing) and editing (noise, pixel statistics): false positives | unchanged |

RAIW alone, AI-generated: flagged the hiker only (1 TP, 0 FP, 0 FN). It is not an edit detector.
Splicing, noise-residual and pixel-statistics flags appear on the original as well, so they did not separate these classes.
Observation, not used as a rule: both edited files contain a C2PA `inputTo` ingredient link and the generated one does not.

## RC9: ordinary edits derived from the one original (development only, not independent)
brightness, resize, crop, re-save (truth: edited) and one cloned patch (truth: manipulated). Results: results_rc9_derived.json.
Forgery: cloned patch flagged (copy_move), and all four harmless edits also flagged (splicing). Editing: all five flagged, but the
untouched original is flagged too, so this is no evidence of editing detection. Only copy_move separated the cloned patch.
Still missing: photos from other devices and independent AI images.
