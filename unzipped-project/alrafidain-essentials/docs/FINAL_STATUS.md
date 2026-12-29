# Release status: v9 release candidate 9, not declared complete

## Install and start
Windows: INSTALL.bat (needs internet, or a `wheels` folder that includes matplotlib), then START.bat; open http://127.0.0.1:8000.
Linux: bash install.sh then bash start.sh.

## Features present
Classical engines: copy-move, splicing, ELA, resampling, double JPEG, noise residual, pixel statistics, CFA, PRNU, metadata,
steganography, file structure, image comparison. Experimental fusion model (CASIA 1.0 only).
Evidence and cases, custody and audit chain, image history, camera and source, correlation view, Model Center, built-in guide,
settings, Simple and Advanced modes, Arabic and English, PDF and JSON reports, four-category results in web, PDF and JSON.

## Unavailable, and why
* AI-generated: optional RAIW adapter present; its detection ability has not been evaluated here.
* AI-edited detection: no detector.
* Accuracy figures for the four categories: no labelled datasets.
* TruFor, MVSS-Net, CAT-Net, PSCC-Net: not integrated (weights and licences; see AI_MODELS.md).
* Known limits: copy-move memory use at large sizes; high false-alarm rates for splicing and pixel statistics; fusion ignores images over 768 px.
* In Arabic reports, method descriptions, limitations, measurements and some interpretations remain in English.
* Partial: Dark Tech is a palette and component restyle, not a new layout. Arabic covers main observations, interpretations and statuses; method descriptions, limitations, measurements and parameters stay in English.
* Not done: manual testing of every control on every page.

## Validation
Linux only, with a temporary stand-in for pydantic. Windows validation of this build: not done.

* AI declarations in file metadata are reported but their signatures are not verified; screenshots remove them.
* On one real phone-style photo, splicing, noise residual and pixel statistics raised flags.
* AI-edited photos are not identified as edited unless the file itself declares a composite.
* splicing, noise_residual and pixel_statistics flag unedited scenes in a controlled test; treat their flags as weak.
