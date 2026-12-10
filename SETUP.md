# Loki / Sacred Timeline GitHub Profile Generator

This repository builds self-contained, animated SVGs with outline-rendered typography (using `fonttools`) for your GitHub profile `README.md`, styled around Loki, the God of Stories, and the TVA Sacred Timeline.

## Quick Start

1. **Customize your details** in `tools/build_assets.py` and `README.md`:
   - Replace `YOUR NAME` and `YOUR_USERNAME` with your name and GitHub handle.
   - Update your role, organization, experience, education, and project cards (`PROJECT ONE`, `PROJECT TWO`, `PROJECT THREE`).
2. **Generate the SVGs locally** (or push to GitHub to let `.github/workflows/build-svgs.yml` download the fonts and build them automatically):
   ```bash
   pip install fonttools
   mkdir -p tools/fonts
   curl -sL "https://raw.githubusercontent.com/google/fonts/main/ofl/bebasneue/BebasNeue-Regular.ttf" -o tools/fonts/BebasNeue-Regular.ttf
   curl -sL "https://raw.githubusercontent.com/google/fonts/main/ofl/courierprime/CourierPrime-Regular.ttf" -o tools/fonts/CourierPrime-Regular.ttf
   curl -sL "https://raw.githubusercontent.com/google/fonts/main/ofl/courierprime/CourierPrime-Bold.ttf" -o tools/fonts/CourierPrime-Bold.ttf
   curl -sL "https://raw.githubusercontent.com/google/fonts/main/ofl/cormorantgaramond/CormorantGaramond-Italic%5Bwght%5D.ttf" -o "tools/fonts/CormorantGaramond-Italic[wght].ttf"
   FONT_DIR=./tools/fonts python3 tools/build_assets.py
   ```
