# Binarization & Enhancement of Historical / Degraded Documents

A Streamlit application that guides a document scan through a linear cleaning
pipeline — **Upload → Enhance → Denoise → Binarize → Clean → Evaluate → Export** —
and lets you compare the classic binarization algorithms side by side.

Every processing step reads the previous step's output from session state, shows
a **Before / After** comparison, and stores its own result so the next step can
pick it up automatically.

## Project structure

```
Document_Enhancement/
├── app.py                  # entry point: page config, CSS, st.navigation
├── ui_components.py        # shared UI helpers (stepper, guards, buttons, sidebar)
├── .streamlit/
│   └── config.toml         # theme + server settings
├── assets/
│   └── style.css           # "Dusty Pink + Gray" stylesheet
├── pages/                  # one file per screen
│   ├── 01_dashboard.py     06_morphology.py
│   ├── 02_upload.py        07_pipeline.py
│   ├── 03_enhancement.py   08_evaluation.py
│   ├── 04_noise.py         09_export.py
│   └── 05_binarization.py  10_about.py
├── utils/                  # image-processing layer (NumPy in → NumPy out)
│   ├── state.py            # single source of truth for session-state keys
│   ├── image_utils.py      # decode/encode, colour conversion, resizing
│   ├── enhancement.py      histogram equalization, CLAHE, gamma, B/C
│   ├── denoising.py
│   ├── binarization.py
│   ├── morphology.py
│   └── metrics.py          # PSNR, F-measure, pseudo-F-measure, DRD
├── tests/                  # pytest suite (one file per utils module)
├── requirements.txt        # pinned dependencies
└── README.md
```

## Requirements

- **Windows + PowerShell**
- **Python 3.10**
- The dependencies pinned in `requirements.txt` (Streamlit 1.49.1, OpenCV,
  NumPy, pandas, scikit-image, pytest, …).

## Setup (PowerShell)

```powershell
# from the project folder (D:\Niranj\Document_Enhancement)
python -m venv venv
.\venv\Scripts\python.exe -m pip install --upgrade pip
.\venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Run the app

```powershell
.\venv\Scripts\python.exe -m streamlit run app.py
```

The browser opens at `http://localhost:8501`. Stop the server with `Ctrl+C`.

## Run the tests

```powershell
.\venv\Scripts\python.exe -m pytest -q
```

The suite covers every processing function (output shape and dtype, strictly
`0/255` binary output, grayscale **and** colour inputs, no crash on tiny images)
plus a headless `AppTest` smoke test that loads every page with and without an
image.

## Available methods

| Stage | Methods |
| --- | --- |
| Enhancement | Histogram Equalization, CLAHE, Gamma Correction, Brightness / Contrast |
| Noise removal | Gaussian Blur, Median Filter, Bilateral Filter, Non-Local Means |
| Binarization | Otsu, Global Threshold, Adaptive Mean, Adaptive Gaussian, Sauvola, Niblack |
| Morphology | Erosion, Dilation, Opening, Closing, Gradient, Top-Hat, Black-Hat, Speck removal |

## Evaluation metrics

| Metric | Meaning |
| --- | --- |
| MSE / PSNR | Pixel error and peak signal-to-noise ratio (dB, higher is better). |
| Precision / Recall / F-measure | Computed on the ink (dark) pixels. |
| pseudo-F-measure | F-measure whose recall uses the *skeleton* of the ground truth. |
| DRD | Distance-Reciprocal Distortion (Lu, Kot & Shi, *IEEE SPL*, 2004); lower is better. |

All metrics use the convention **ink = 0, background = 255**.

## Theme

"Dusty Pink + Gray": page background `#FAF7F8`, dusty pink `#D7B1B7`, blush
`#EAC5CC`, light-gray sidebar `#D8D8DB`, text `#3F3F44`, hover accent `#B9808B`.
Serif headings (Playfair Display / Georgia), sans-serif body (DM Sans).
Button and text colours are chosen to keep text contrast at WCAG AA.

## Limitations

- The metrics are **pixel-level** and assume the ground truth is aligned with the
  prediction; misaligned scans produce misleadingly low scores.
- Automatic thresholding (Otsu, Sauvola, Niblack, adaptive) works well on common
  scans but can fail on very low-contrast or heavily stained documents.
- Enhancement and denoising are not lossless — heavy denoising can erase thin
  strokes, so always inspect the Before / After view.
- DRD and pseudo-F-measure are only meaningful against a genuine ground-truth
  mask of the *same* document.
