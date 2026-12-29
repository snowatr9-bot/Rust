# Al-Rafidain Essentials 1.0.0
Offline image forensics for Windows and Linux. No Python or terminal needed. New desktop layout; Arabic and English.

The experimental fusion model is NOT included: permission to redistribute it is not confirmed.

## Install
* Windows: run the `.exe` installer. It is not code-signed, so SmartScreen may warn: More info > Run anyway.
* Linux (Debian/Ubuntu): `sudo apt install ./<file>.deb`, or open the file with the software installer.
* Open it, create the administrator account, add a picture.
* Optional AI detector: Model Center > Import weights file (`multi-provider-source-v12.npz`) > Enable. Weights are not included.
Check downloads against SHA256SUMS.txt.

## Known limitations (read before relying on a result)
* A flag is a lead, not proof. No flag does not mean a picture is genuine. There is no measured overall accuracy.
* splicing, noise_residual and pixel_statistics also flag ordinary, unedited scenes.
* AI-edited pictures are generally not identified. RAIW detects only AI generation, is experimental and often abstains.
* AI declarations inside files are not signature-checked and are easily removed.
* Large pictures need much memory: copy-move needs about 3 GB at 12 megapixels and may stop at 24.
* Arabic reports keep method and limitation text in English.
* Not for legal evidence without an expert.
The engines report version 2.2.0 inside results; 1.0.0 is the desktop application's version.
