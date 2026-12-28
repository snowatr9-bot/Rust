# Decisions
* Keep full-image OpenCV SIFT. Tiling or downscaling can change keypoints; accuracy outranks memory. Cost: 12 MP needs about 2.9 GB; 24 MP about 5.6 GB (estimate).
* Isolate all heavy engines: a memory failure then yields a failed result, not a dead server. Output identical at 2 MP for all 12; cost about 1-2 s per engine, and engines run one at a time.
* Do not change detection thresholds without labelled data.
* Do not exclude near-uniform (only perfectly uniform) blocks from copy-move voting.
