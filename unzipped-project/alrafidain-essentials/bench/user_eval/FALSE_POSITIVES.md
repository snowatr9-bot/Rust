# Why classical engines flagged the untouched floor photo (2576x1932)
Read from flagged locations and measurements on ONE photo. A likely explanation, not proven by controlled ablation.
| Engine | What it measured | What lies under the flags |
|---|---|---|
| splicing (chroma b) | 3 regions whose colour differs from the rest (up to 4.1 robust SD) | blue cup label, white tissue, white sock |
| noise_residual | 44 regions; median noise 0.49 grey levels; z up to about 34 | painted wall, textured floor; noise varies with texture after in-camera processing |
| pixel_stats (R-G, G-B correlation, GLCM) | 34 regions; z up to about 33 | patchy wall paint, label, floor chips |

Common cause: each assumes the rest of the image is statistically uniform and treats departures as suspicious. Real scenes are not
uniform, and a very small spread (denoised background) makes ordinary content look extreme. The same flags appear on the edited
and generated images, so they do not separate the classes. No threshold was changed: one photo cannot set one. Next step: many
untouched photos from several cameras, then measure flag rates per engine on a dev split and confirm on an untouched test split.

## RC9: controlled test (ablation.py, ablation_rc9.json; 10 unedited synthetic scenes per condition, one factor changed)
| Condition | splicing | noise_residual | pixel_stats |
|---|---|---|---|
| plain textured control | 0/10 | 10/10 | 0/10 |
| one differently coloured object | 10/10 | 10/10 | 10/10 |
| flat saturated paint patch | 10/10 | 10/10 | 10/10 |
| darker, noisier half | 10/10 | 8/10 | 10/10 |
So a splicing or pixel-statistics flag can come from ordinary scene content alone, and noise_residual flags even the block-textured
control: its flag carries very little weight. Synthetic scenes are not photographs; this shows a sufficient cause, not the rate
on real images. Action: flags are kept, thresholds unchanged, and the four-category table labels these three as weak evidence.
