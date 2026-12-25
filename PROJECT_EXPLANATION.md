# PROJECT EXPLANATION — Binarization & Enhancement of Historical / Degraded Documents

> Read-only viva/teaching guide. Everything below is based on the real code in
> `D:\Niranj\Document_Enhancement`. File names and line numbers are quoted.
> Anything I could not confirm from the code is marked **"not verified"**.

---

## 1. Project overview

### 1.1 Problem statement

Historical manuscripts, old newspapers, scanned books and photographed pages are
**degraded**: uneven lighting, ink bleed-through, foxing (brown stains), yellowed
paper, scanner noise, low contrast, and a dark/light gradient across the page.
A human reads them easily, but an OCR engine or a segmentation algorithm cannot,
because the foreground (ink) and background (paper) are not cleanly separated.

### 1.2 Why degraded documents need special handling

A plain global threshold (one cut-off value for the whole page) fails when the
background brightness changes from left to right. A pixel that is "ink" in a dark
corner may be exactly the same grey value as "paper" in a bright corner. So we
need methods that **adapt locally**, and we need a **cleaning stage** to remove
speckles left over from binarization.

### 1.3 Objective

Build an interactive Streamlit application that takes a document scan through a
**linear, guided pipeline** and lets the user compare the classic document-image
algorithms at every step, quantitatively and visually.

### 1.4 Final output

- A cleaned **binary image** (ink = black = `0`, background = white = `255`).
- Objective quality numbers: **PSNR, F-measure, pseudo-F-measure, DRD**
  (when a ground-truth mask is supplied).
- Exportable artefacts: the result as **PNG**, a **metrics CSV**, and a
  **processing-log CSV** of every step the user performed.

---

## 2. Folder and file map

### 2.1 Every file and its one-line purpose

| File                                                                                                                                                                                     | Purpose (one line)                                                                                                                                                                                                                                                                              |
| ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `app.py`                                                                                                                                                                                 | Thin entry point: page config, CSS injection, `st.navigation`, `navigation.run()`.                                                                                                                                                                                                              |
| `ui_components.py`                                                                                                                                                                       | Presentation-only helpers: CSS injection, brand header, progress stepper, image guard, before/after, sidebar, processing buttons.                                                                                                                                                               |
| `.streamlit/config.toml`                                                                                                                                                                 | Streamlit theme (Dusty Pink + Gray) and server settings.                                                                                                                                                                                                                                        |
| `assets/style.css`                                                                                                                                                                       | The visual theme stylesheet (370 lines).                                                                                                                                                                                                                                                        |
| `pytest.ini`                                                                                                                                                                             | Tells pytest that tests live in `tests/`.                                                                                                                                                                                                                                                       |
| `requirements.txt`                                                                                                                                                                       | Pinned dependencies.                                                                                                                                                                                                                                                                            |
| `README.md`                                                                                                                                                                              | Setup, run, test instructions and short method/metric tables.                                                                                                                                                                                                                                   |
| `utils/__init__.py`                                                                                                                                                                      | Marks `utils` as a package (docstring only).                                                                                                                                                                                                                                                    |
| `utils/state.py`                                                                                                                                                                         | **Single source of truth** for all `st.session_state` keys + defaults + reset.                                                                                                                                                                                                                  |
| `utils/image_utils.py`                                                                                                                                                                   | Decode/encode, colour/grayscale conversion, resize, normalise, info.                                                                                                                                                                                                                            |
| `utils/enhancement.py`                                                                                                                                                                   | Histogram equalization, CLAHE, gamma, brightness/contrast.                                                                                                                                                                                                                                      |
| `utils/denoising.py`                                                                                                                                                                     | Gaussian, median, bilateral, non-local-means noise removal.                                                                                                                                                                                                                                     |
| `utils/binarization.py`                                                                                                                                                                  | Global, Otsu, adaptive mean/gaussian, Sauvola, Niblack.                                                                                                                                                                                                                                         |
| `utils/morphology.py`                                                                                                                                                                    | Erode/dilate/open/close/gradient/top-hat/black-hat, speck removal, clean.                                                                                                                                                                                                                       |
| `utils/metrics.py`                                                                                                                                                                       | PSNR, precision/recall/F-measure, pseudo-F-measure, DRD, `evaluate_all`.                                                                                                                                                                                                                        |
| `pages/01_dashboard.py`                                                                                                                                                                  | Home page: cards, method tables, limitations.                                                                                                                                                                                                                                                   |
| `pages/02_upload.py`                                                                                                                                                                     | Upload + resize + normalise + grayscale → `state.ORIGINAL`/`GRAY`.                                                                                                                                                                                                                              |
| `pages/03_enhancement.py`                                                                                                                                                                | Enhancement UI → `state.ENHANCED`.                                                                                                                                                                                                                                                              |
| `pages/04_noise.py`                                                                                                                                                                      | Denoising UI → `state.DENOISED`.                                                                                                                                                                                                                                                                |
| `pages/05_binarization.py`                                                                                                                                                               | Binarization UI → `state.BINARY`.                                                                                                                                                                                                                                                               |
| `pages/06_morphology.py`                                                                                                                                                                 | Morphological cleaning → `state.CLEANED`.                                                                                                                                                                                                                                                       |
| `pages/07_pipeline.py`                                                                                                                                                                   | One-shot run of the whole chain (cached) + side-by-side method comparison.                                                                                                                                                                                                                      |
| `pages/08_evaluation.py`                                                                                                                                                                 | Ground-truth upload + metric tiles + breakdown table → `state.METRICS`.                                                                                                                                                                                                                         |
| `pages/09_export.py`                                                                                                                                                                     | Result PNG, metrics CSV, processing-log CSV → sets `state.EXPORTED`.                                                                                                                                                                                                                            |
| `pages/10_about.py`                                                                                                                                                                      | About page: methods, metrics, limitations, architecture.                                                                                                                                                                                                                                        |
| `tests/conftest.py`                                                                                                                                                                      | Pytest fixtures: `gray`, `color`, `tiny_gray`, `tiny_color`.                                                                                                                                                                                                                                    |
| `tests/test_app_smoke.py`                                                                                                                                                                | Headless `AppTest` smoke test that loads every page with/without an image.                                                                                                                                                                                                                      |
| `tests/test_state.py`                                                                                                                                                                    | Tests `utils/state.py` via `AppTest.from_string`.                                                                                                                                                                                                                                               |
| `tests/test_image_utils.py`                                                                                                                                                              | Tests decode/encode/convert/resize/normalise/info.                                                                                                                                                                                                                                              |
| `tests/test_enhancement.py`                                                                                                                                                              | Tests the 4 enhancement functions.                                                                                                                                                                                                                                                              |
| `tests/test_denoising.py`                                                                                                                                                                | Tests the 4 denoising functions.                                                                                                                                                                                                                                                                |
| `tests/test_binarization.py`                                                                                                                                                             | Tests the 6 binarization functions (strict `0/255`).                                                                                                                                                                                                                                            |
| `tests/test_morphology.py`                                                                                                                                                               | Tests the morphology functions + speck removal.                                                                                                                                                                                                                                                 |
| `tests/test_metrics.py`                                                                                                                                                                  | Tests metrics incl. the DRD weight-matrix check against the paper.                                                                                                                                                                                                                              |
| `modules/__init__.py`, `modules/preprocessing.py`, `modules/enhancement.py`, `modules/noise_removal.py`, `modules/binarization.py`, `modules/postprocessing.py`, `modules/evaluation.py` | **Legacy** earlier-phase package. Still present (additive-only rule) but no longer part of the navigation. `noise_removal`, `binarization`, `postprocessing`, `evaluation` are placeholders; `preprocessing` and `enhancement` contain working code that was superseded by `utils/` + `pages/`. |

### 2.2 Module dependency diagram

Direction of the arrows = "depends on / imports".

```
                         +----------------------+
                         |       app.py         |
                         | set_page_config      |
                         | init_state()         |
                         | inject_css()         |
                         | st.navigation(...)   |
                         | navigation.run()     |
                         +----------+-----------+
                                    |
            +-----------------------+-----------------------+
            |                                               |
            v                                               v
   +------------------+                           +--------------------+
   | ui_components.py |                           |       pages/*      |
   | (presentation)   |                           | (UI per step)      |
   +--------+---------+                           +---------+----------+
            |                                               |
            | read/write                                    | import
            v                                               v
   +------------------+                           +--------------------+
   |   utils/state.py | <-------- used by ------- |       utils/*      |
   | (session keys)   |                           | (NumPy in→out)     |
   +------------------+                           +---------+----------+
                                                              |
                          +-----------------------------------+----------------+
                          |            |            |             |            |
                          v            v            v             v            v
                   image_utils  enhancement  denoising  binarization  morphology  metrics
                          \            \            /           /
                           \            \          /           /
                            +-------- all use OpenCV / NumPy / scikit-image
```

Key rule enforced everywhere: **`utils/` never imports Streamlit; `pages/`
never does pixel math.** Every `utils` processing function is
**NumPy array in → NumPy array out**.

---

## 3. App startup flow

What happens when you run `.\venv\Scripts\python.exe -m streamlit run app.py`:

1. **Exercise the script** — Streamlit executes `app.py` top-to-bottom
   ([app.py](file:///d:/Niranj/Document_Enhancement/app.py)).
2. **Page config** — `st.set_page_config(...)` (L15–20) sets the tab title
   `"Document Enhancement"`, the material icon `:material/auto_stories:`,
   `layout="wide"`, and `initial_sidebar_state="expanded"`. This must be the
   first Streamlit call.
3. **State initialisation** — `state.init_state()` (L23) copies defaults into
   `st.session_state` for every known key (see §7.4).
4. **CSS injection** — `ui.inject_css()` (L24) reads `assets/style.css`
   ([L20](file:///d:/Niranj/Document_Enhancement/ui_components.py#L20)) and
   injects it once; a `_css_loaded` flag guarantees it is applied only once
   per session ([L23–33](file:///d:/Niranj/Document_Enhancement/ui_components.py#L23-L33)).
5. **Page registry** — `_PAGES` (L26–45) is a dict of four sections:
   - **Start** → `01_dashboard`, `02_upload`
   - **Process** → `03_enhancement`, `04_noise`, `05_binarization`, `06_morphology`
   - **Analyze** → `07_pipeline`, `08_evaluation`
   - **Output** → `09_export`, `10_about`

   Each value is a `st.Page("pages/NN_xxx.py", title="...", icon=":material/...:")`.

6. **Navigation object** — `navigation = st.navigation(_PAGES)` (L47). This
   registers the page URLs (this is what makes `st.page_link` /
   `st.switch_page` work — see §10).
7. **Sidebar** — `ui.sidebar()` (L50) draws the thumbnail, image info and the
   "Reset all" button.
8. **Run the selected page** — `navigation.run()` (L52) executes the chosen
   page script. Default page is the first `Start` entry (`01_dashboard`).

ASCII view:

```
streamlit run app.py
        |
        v
  set_page_config  -->  init_state()  -->  inject_css()
        |                                        |
        v                                        v
   _PAGES (4 sections of st.Page)         assets/style.css
        |
        v
  st.navigation(_PAGES) --> ui.sidebar() --> navigation.run()
        |
        v
  the selected pages/NN_*.py script runs
```

---

## 4. Data flow — one image through the pipeline

The app follows a **linear** pipeline. Each step reads the previous step's
output from `st.session_state` and writes its own result. The canonical keys
are defined in [utils/state.py](file:///d:/Niranj/Document_Enhancement/utils/state.py):

| Session key    | Constant             | Meaning                                |
| -------------- | -------------------- | -------------------------------------- |
| `original`     | `state.ORIGINAL`     | Image as uploaded (colour or grey).    |
| `gray`         | `state.GRAY`         | Grayscale version used by later steps. |
| `enhanced`     | `state.ENHANCED`     | After enhancement.                     |
| `denoised`     | `state.DENOISED`     | After noise removal.                   |
| `binary`       | `state.BINARY`       | After binarization.                    |
| `cleaned`      | `state.CLEANED`      | After morphology / speck removal.      |
| `ground_truth` | `state.GROUND_TRUTH` | User-supplied binary mask.             |
| `history`      | `state.HISTORY`      | List of `{step, params}` dicts.        |

### 4.1 Step-by-step trace

| #   | Step         | Page file                                                                                   | utils function (file + line)                                                                                                                                                                                   | Input (shape / dtype / range)                            | Output (shape / dtype / range)                               | session_state read                                | session_state written   |
| --- | ------------ | ------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------- | ------------------------------------------------------------ | ------------------------------------------------- | ----------------------- |
| 1   | **Upload**   | [pages/02_upload.py](file:///d:/Niranj/Document_Enhancement/pages/02_upload.py)             | `image_utils.decode_image(data)` ([image_utils.py L125](file:///d:/Niranj/Document_Enhancement/utils/image_utils.py#L125)); optional `resize_keep_aspect` (L38), `normalize_intensity` (L68), `to_gray` (L148) | uploaded bytes → ndarray `H×W×3` (or `×4`) `uint8` 0–255 | ndarray, same dtype/range; resized; grey `H×W` `uint8` 0–255 | `_upload_id`, `_raw` (dedup cache keys)           | `original` (and `gray`) |
| 2   | **Enhance**  | [pages/03_enhancement.py](file:///d:/Niranj/Document_Enhancement/pages/03_enhancement.py)   | `enhancement.histogram_equalization` (L27) / `clahe` (L41) / `gamma_correction` (L66) / `adjust_brightness_contrast` (L81)                                                                                     | grey or colour `uint8` 0–255                             | same shape, `uint8` 0–255                                    | `pick_source(state.GRAY, state.ORIGINAL)`         | `enhanced`              |
| 3   | **Denoise**  | [pages/04_noise.py](file:///d:/Niranj/Document_Enhancement/pages/04_noise.py)               | `denoising.gaussian_blur` (L27) / `median_blur` (L34) / `bilateral_filter` (L41) / `non_local_means` (L49)                                                                                                     | grey or colour `uint8` 0–255                             | same shape, `uint8` 0–255                                    | `pick_source(ENHANCED, GRAY, ORIGINAL)`           | `denoised`              |
| 4   | **Binarize** | [pages/05_binarization.py](file:///d:/Niranj/Document_Enhancement/pages/05_binarization.py) | `binarization.global_threshold` (L50) / `otsu` (L57) / `adaptive_mean` (L64) / `adaptive_gaussian` (L73) / `sauvola` (L93) / `niblack` (L108)                                                                  | grey (auto-converted) `uint8` 0–255                      | binary `H×W` `uint8`, **only {0, 255}**, ink = 0             | `pick_source(DENOISED, ENHANCED, GRAY, ORIGINAL)` | `binary`                |
| 5   | **Clean**    | [pages/06_morphology.py](file:///d:/Niranj/Document_Enhancement/pages/06_morphology.py)     | `morphology.opening/closing/...` (L42–62) or `remove_small_components` (L73) / `clean_binary` (L91)                                                                                                            | binary or grey `uint8`                                   | binary `H×W` `uint8` {0,255}, ink = 0                        | `pick_source(BINARY, DENOISED, ...)`              | `cleaned`               |
| 6   | **Evaluate** | [pages/08_evaluation.py](file:///d:/Niranj/Document_Enhancement/pages/08_evaluation.py)     | `metrics.evaluate_all(pred, gt)` ([metrics.py L199](file:///d:/Niranj/Document_Enhancement/utils/metrics.py#L199))                                                                                             | binary pred `H×W`, gt `H×W` (auto-resized) `uint8`       | dict of metrics (floats + ints)                              | `CLEANED`/`BINARY`, `GROUND_TRUTH`                | `metrics`               |
| 7   | **Export**   | [pages/09_export.py](file:///d:/Niranj/Document_Enhancement/pages/09_export.py)             | `image_utils.encode_png` ([image_utils.py L140](file:///d:/Niranj/Document_Enhancement/utils/image_utils.py#L140))                                                                                             | chosen array `uint8`                                     | PNG bytes                                                    | `CLEANED`/`BINARY`/`DENOISED`, `HISTORY`          | `exported` (flag)       |

**Note on step 1's internal keys:** `pages/02_upload.py` uses `_upload_id` and
`_raw` (L23 / L34) as _dedup cache keys_ so the same upload is not decoded
twice — they are **not** pipeline keys.

### 4.2 `pick_source` — how "the previous step's output" is found

[ui_components.py L130](file:///d:/Niranj/Document_Enhancement/ui_components.py#L130)
implements `pick_source(*keys)` which returns the **first non-`None`** value and
its key name; otherwise `(None, None)`. This is how each page automatically
picks up whatever the user produced upstream — e.g. the binarization page
prefers `denoised`, falls back to `enhanced`, `gray`, `original`.

---

## 5. Algorithm reference

Notation used below: `I` = input image, `m` = local mean, `s` = local standard
deviation, `R` = dynamic range of standard deviation (usually 128 for `uint8`),
`k` = a tuning constant, `T` = the computed threshold.

### 5.1 Enhancement ([utils/enhancement.py](file:///d:/Niranj/Document_Enhancement/utils/enhancement.py))

#### a) Histogram Equalization — `histogram_equalization` (L27)

- **Idea:** Spread a bunched-up histogram across the full 0–255 range so dark ink
  and light paper separate more.
- **Formula:** `s = T(r) = (L−1) · CDF(r)`, with `L = 256`.
- **Call used:** `cv2.equalizeHist` on the **Y channel of YCrCb** when the input
  is colour (keeps hues sane); direct on grey.
- **Parameters:** none.
- **Strengths:** instantly boosts overall contrast; fast.
- **Weaknesses:** global; amplifies noise and background paper texture; can
  over-brighten already-dark scans/over-saturate noisy scans.
- **When for historical docs:** only as a _mild_ preamble; prefer CLAHE.

#### b) CLAHE — `clahe(clip_limit=2.0, tile_grid_size=8)` (L41)

- **Idea:** Do equalization **per tile** and clip the histogram so flat areas
  (paper) don't get amplified — the _Contrast-Limited_ part.
- **Formula:** per-tile histogram equalization with a clip limit; tiles are
  bilinearly interpolated to avoid block seams.
- **Call used:** `cv2.createCLAHE(clipLimit=clip_limit, tileGridSize=(t,t))`
  then `.apply(...)`. Validates `clip_limit > 0` and `tile_grid_size ≥ 1`.
- **Parameters:** `clip_limit` ↑ → stronger contrast but more noise blown up;
  `tile_grid_size` ↑ → more local, more noise.
- **Strengths:** handles uneven illumination; keeps paper from over-brightening.
- **Weaknesses:** can still amplify strong speckle noise; needs tuning.
- **When for historical docs:** **yes** — the standard first choice for uneven
  illumination; usually followed by Denoise.

#### c) Gamma Correction — `gamma_correction(img, gamma=1.0)` (L66)

- **Idea:** Non-linear brightness adjustment.
- **Formula:** `out = 255 · (in/255)^(1/gamma)`.
- **Call used:** lookup table via `cv2.LUT` with `inv_gamma = 1/gamma` then
  `np.clip(...)` — this is the standard `gamma<1 → brighten`, `gamma>1 → darken`
  mapping. Validates `gamma > 0`.
- **Parameters:** `gamma < 1` brightens (useful for dark/dim scans); `gamma > 1`
  darkens.
- **Strengths:** preserves monotonic mapping; cheap.
- **Weaknesses:** global; no spatial adaptivity.
- **When for historical docs:** good for uniformly dim scans; combine with CLAHE.

#### d) Brightness / Contrast — `adjust_brightness_contrast(brightness=0, contrast=1.0)` (L81)

- **Idea:** Linear point transform.
- **Formula:** `out = contrast · in + brightness`.
- **Call used:** `cv2.convertScaleAbs(img, alpha=contrast, beta=brightness)`.
- **Parameters:** `alpha` scales contrast about 0; `beta` adds an offset.
- **Strengths:** trivially predictable; fast.
- **Weaknesses:** a single global setting; no clipping prevention control.
- **When for historical docs:** quick fix for washed-out or too-dark scans.

Registry: `ENHANCEMENT_METHODS` (L94) — used by `pages/10_about.py`.

### 5.2 Noise removal ([utils/denoising.py](file:///d:/Niranj/Document_Enhancement/utils/denoising.py))

Tiny helper `_odd(k)` (L17) forces odd kernel sizes.

#### a) Gaussian Blur — `gaussian_blur(ksize=5, sigma=0.0)` (L27)

- **Idea:** Weighted average where the weight decays as a Gaussian with radius.
- **Formula:** `G(x,y) = (1/2πσ²) · exp(−(x²+y²)/2σ²)`.
- **Call used:** `cv2.GaussianBlur(img, (k,k), sigma)`.
- **Parameters:** `ksize` (odd) and `sigma`; larger → smoother.
- **Strengths:** removes Gaussian noise; smooths paper grain.
- **Weaknesses:** blurs thin strokes/penmanship; edges softened.
- **When for historical docs:** when paper grain dominates and strokes are thick.

#### b) Median Blur — `median_blur(ksize=3)` (L34)

- **Idea:** Replace each pixel with the median of its `ksize×ksize` neighbourhood.
- **Call used:** `cv2.medianBlur(img, k)`.
- **Parameters:** odd `k`; larger → stronger.
- **Strengths:** removes salt-&-pepper speckle; **preserves edges** (better than
  Gaussian for text).
- **Weaknesses:** slow for large `k`; removes genuine fine dots (punctuation!).
- **When for historical docs:** the go-to for speckled scans/scan noise.

#### c) Bilateral Filter — `bilateral_filter(d=9, sigma_color=75.0, sigma_space=75.0)` (L41)

- **Idea:** Like Gaussian, but the weight also decays with **intensity
  difference**, so edges are protected.
- **Formula:** `w = exp(−d²/2σ_s²) · exp(−ΔI²/2σ_c²)`.
- **Call used:** `cv2.bilateralFilter(img, d, sigma_color, sigma_space)`.
- **Parameters:** `sigma_color` ↑ → more mixing across intensity; `sigma_space`
  ↑ → larger spatial reach; `d` = neighbourhood diameter.
- **Strengths:** smooths noise **while keeping ink edges sharp**.
- **Weaknesses:** slower; can introduce a "cartoon"/blobby look if over-tuned.
- **When for historical docs:** ideal when you must keep fine strokes readable.

#### d) Non-Local Means — `non_local_means(h=10.0, search_window=21)` (L49)

- **Idea:** Denoise each patch by averaging _similar patches across the whole
  image_, not just local neighbours.
- **Call used:** `cv2.fastNlMeansDenoisingColored` for colour, else
  `cv2.fastNlMeansDenoising`. Validates `h > 0`.
- **Parameters:** `h` = filter strength; `search_window` = template search
  radius.
- **Strengths:** best-quality denoising; preserves texture.
- **Weaknesses:** **slow** (heavy CPU); over-smooths at high `h`.
- **When for historical docs:** when quality matters more than speed.

Registry: `DENOISING_METHODS` (L67).

### 5.3 Binarization ([utils/binarization.py](file:///d:/Niranj/Document_Enhancement/utils/binarization.py))

Common helper `_binarize_with_threshold(gray, threshold)` (L44) returns
`np.where(gray > T, 255, 0)` — **ink = 0**. Also `_gray`, `_force_odd`,
`_clamp_block`.

#### a) Global Threshold — `global_threshold(thresh=127)` (L50)

- **Idea:** One fixed cut-off for the whole image.
- **Formula:** `out = 255 if I > thresh else 0`.
- **Call used:** `cv2.threshold(..., cv2.THRESH_BINARY)` (with the fixed value).
- **Strengths:** fastest; flawless on clean, well-lit scans.
- **Weaknesses:** fails on uneven light / shadows.
- **When for historical docs:** only for clean scans or as a fallback baseline.

#### b) Otsu — `otsu()` (L57)

- **Idea:** Automatically pick the threshold that maximises between-class
  variance of the histogram.
- **Formula:** choose `T` maximising `σ_b²(T) = ω₀(T)·ω₁(T)·[μ₀(T)−μ₁(T)]²`.
- **Call used:** `cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)`.
- **Strengths:** parameter-free; excellent when the histogram is bimodal.
- **Weaknesses:** still a **global** threshold; fails under uneven illumination
  (even more so after blurring, which flattens the histogram).
- **When for historical docs:** good first try on normal scans; usually beaten
  by Sauvola when lighting is uneven.

#### c) Adaptive Mean — `adaptive_mean(block_size=31, c=10)` (L64)

- **Idea:** Each pixel is compared to the **mean** of its local block, minus a
  constant `C`.
- **Formula:** `T(x,y) = mean_{block}(x,y) − C`.
- **Call used:** `cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_MEAN_C,
cv2.THRESH_BINARY, block, C)`. `block` forced odd and clamped via `_clamp_block`.
- **Parameters:** `block_size` ↑ → smoother/more global; `C` ↑ → more background
  kept (fewer ink pixels).
- **Strengths:** handles uneven lighting; very fast.
- **Weaknesses:** sensitive to `C`; noisy in flat regions.
- **When for historical docs:** good, but Sauvola is usually better on
  stained/vellum pages.

#### d) Adaptive Gaussian — `adaptive_gaussian(block_size=31, c=10)` (L73)

- Same as (c) but the local statistic is a **Gaussian-weighted mean**
  (`cv2.ADAPTIVE_THRESH_GAUSSIAN_C`); smoother, slightly more robust to a
  single hot/cold pixel in the block.

#### e) Sauvola — `sauvola(window=25, k=0.2, r=128.0)` (L93)

- **Idea:** Local threshold that adapts to both the local mean **and** the local
  variability (contrast).
- **Formula:** `T = m · (1 + k·(s/R − 1))`.
- **Call used:** local mean `m` and local std `s` computed with a **box filter**
  (`cv2.boxFilter`) in `_local_mean_std` (L82), then the formula, then
  `np.where(gray > T, 255, 0)`. Raises if `R ≤ 0`.
- **Parameters:** larger `window` → more global; `k` ≈ 0.2 standard;
  `R` = expected dynamic range (128 for `uint8`).
- **Strengths:** the **industry standard for document binarization**; handles
  stains, bleeds, gradients.
- **Weaknesses:** `O(N)` box filter is fine but need tuning of `k`; can produce
  "ghost" noise in perfectly white areas.
- **When for historical docs:** **first choice** when lighting/texture varies.

#### f) Niblack — `niblack(window=25, k=-0.2)` (L108)

- **Idea:** `T = m + k·s`, a simpler local-variance method.
- **Call used:** same box-filter mean/std, formula, then threshold.
- **Parameters:** `k` typically negative (−0.2).
- **Strengths:** simple; adapts locally.
- **Weaknesses:** produces **heavy speckle noise in flat/blank regions** (where
  `s ≈ 0`, `T ≈ m` → noise becomes ink).
- **When for historical docs:** rarely alone; usually a stepping stone to
  Sauvola or requires a strong cleaning stage.

Registry: `BINARIZATION_METHODS` (L117). Every function returns strictly
`{0, 255}` with **ink = 0**.

### 5.4 Morphology ([utils/morphology.py](file:///d:/Niranj/Document_Enhancement/utils/morphology.py))

Helpers: `_gray_or_uint8`, `_kernel(ksize)` (structuring element via
`cv2.getStructuringElement`, likely a rectangle — **"not verified"** which shape
exactly), `_as_binary` (L67) which flips to **ink = 255** internally then back.

| Method        | Line          | Idea                                                    | Call used                               | Typical use                                                                                    |
| ------------- | ------------- | ------------------------------------------------------- | --------------------------------------- | ---------------------------------------------------------------------------------------------- |
| Erosion       | L32           | Shrink white/background — objects get thinner.          | `cv2.erode`                             | Break thin bridges; remove tiny specks.                                                        |
| Dilation      | L37           | Grow white/background — objects get fatter.             | `cv2.dilate`                            | Re-join broken strokes.                                                                        |
| Opening       | L42           | Erode-then-dilate (remove small objects, restore size). | `cv2.morphologyEx(..., MORPH_OPEN)`     | **Remove speckles / salt noise** on paper.                                                     |
| Closing       | L47           | Dilate-then-erode (fill small holes).                   | `cv2.morphologyEx(..., MORPH_CLOSE)`    | Fill pinholes/lighter ink gaps.                                                                |
| Gradient      | L52           | Dilation − erosion = edges.                             | `cv2.morphologyEx(..., MORPH_GRADIENT)` | Stroke-edge visualisation.                                                                     |
| Top-hat       | L57 (ksize 9) | Image − opening = bright small features.                | `cv2.morphologyEx(..., MORPH_TOPHAT)`   | Extract faint bright detail/background variation.                                              |
| Black-hat     | L62 (ksize 9) | Closing − image = dark small features.                  | `cv2.morphologyEx(..., MORPH_BLACKHAT)` | Highlight dark specks/bleed-through.                                                           |
| Speck removal | L73           | Drop connected components whose area < `min_size`.      | `cv2.connectedComponentsWithStats`      | **Remove leftover speckle after binarization.** Raises if `min_size < 0`. Returns **ink = 0**. |
| Clean binary  | L91           | Remove speckles + optionally fill holes.                | `remove_small_components` + morphology  | One-shot correction step on the binary mask.                                                   |

Registry: `MORPHOLOGY_METHODS` (L107). Convention: binary outputs are
**ink = 0**, matching the binarization layer.

---

## 6. Evaluation ([utils/metrics.py](file:///d:/Niranj/Document_Enhancement/utils/metrics.py))

Helpers: `_to_binary(img)` (L33) thresholds at 128; `_match_shapes(a, b)` (L39)
resizes the second array with `cv2.resize` (**nearest**) so shapes match.

### 6.1 PSNR / MSE

- `mse(pred, gt)` (L49): mean squared error over pixels.
- `psnr(pred, gt)` (L55): `10 · log10(255² / MSE)`; returns `inf` if MSE = 0
  (identical images).
- **Good score:** PSNR ≥ ~30 dB is decent; ≥ 40 dB is very close. **Higher is
  better.** PSNR is a _pixel_ metric and does not measure text legibility.

### 6.2 Precision / Recall / F-measure

- `confusion_counts` (L63): `tp`, `fp`, `fn`, `tn` counting **ink as the positive
  class** (ink = 0 in our arrays, but the metric treats it as the object of
  interest).
- `precision` (L75) = `tp / (tp + fp)` — of the pixels we called ink, how many
  really are?
- `recall` (L82) = `tp / (tp + fn)` — of the real ink pixels, how many did we
  catch?
- `f_measure(beta=1.0)` (L89) = `(1+β²)·P·R / (β²·P + R)` — harmonic mean;
  `β` weights recall vs precision.
- **Good score:** F ≥ 0.9 is strong; F = 1.0 is perfect. **Higher is better.**

### 6.3 Pseudo-F-measure

- `pseudo_f_measure` (L101) — imports `skimage.morphology.skeletonize`. Recall is
  computed **on the skeleton** (one-pixel-wide centreline) of the ground truth,
  so it measures whether the ink is _structurally correct_ rather than
  merely _thick enough_. Helps avoid rewarding a method that just dilates ink.
- **Good score:** same 0–1 scale as F-measure; **higher is better**.

### 6.4 DRD — Distance-Reciprocal Distortion

- `_drd_weight_matrix(m=5)` (L124) builds the normalised 5×5
  distance-reciprocal weight matrix from Lu, Kot & Shi (IEEE SPL, 2004).
  Row 0 = `[0.0256, 0.0324, 0.0362, 0.0324, 0.0256]`.
- `_nubn(f, block=8)` (L146): number of **non-uniform 8×8 blocks** in the ground
  truth (the normalisation denominator).
- `drd(pred, gt)` (L159): `DRD = Σ DRD_k / NUBN`.
- **Meaning:** DRD penalises every foreground/background flip by an amount
  inversely proportional to its distance from the nearest _correct_ pixel — small
  isolated specks far from text cost little, but errors inside strokes cost a lot.
- **Good score:** DRD ≈ 0 is perfect; lower is better. A DRD under ~5 is
  typically considered good for historical documents (**"typical thresholds not
  verified"** — depends on the corpus).

### 6.5 `evaluate_all(pred, gt)` (L199)

Returns `{mse, psnr, precision, recall, f_measure, pseudo_f_measure, drd, tp, fp,
fn, tn}`. The UI ([pages/08_evaluation.py](file:///d:/Niranj/Document_Enhancement/pages/08_evaluation.py))
uploads the ground truth (`_gt_id` guard), calls `evaluate_all`, shows four
metric tiles + a breakdown table, and stores the result in `state.METRICS`.

### 6.6 What ground truth must be

**A binary mask of the _same document_** — same content, and (in practice) the
same size; `_match_shapes` will nearest-resize it to the prediction's shape if
they differ, but resizing a mask can corrupt thin strokes, so **supply a
same-size mask**. Convention: ink = 0, background = 255 (or at minimum,
consistently binary).

---

## 7. UI and workflow

### 7.1 Navigation

Four sections, defined in `_PAGES` in [app.py L26–45](file:///d:/Niranj/Document_Enhancement/app.py#L26-L45):

```
Start     → Dashboard, Upload
Process   → Enhancement, Noise, Binarization, Morphology
Analyze   → Full Pipeline, Evaluation
Output    → Export, About
```

The sidebar lists them; `navigation.run()` renders the selected page.

### 7.2 Progress stepper

`stepper(current)` in [ui_components.py L58](file:///d:/Niranj/Document_Enhancement/ui_components.py#L58)
draws the 7 pipeline steps (`PIPELINE_STEPS` L18). Completion flags come from
`_completion_flags()` (L45), which reads which session keys are `not None`:
`ORIGINAL`, `ENHANCED`, `DENOISED`, `BINARY`, `CLEANED`, plus `METRICS` and
`EXPORTED`.

### 7.3 Guards for missing images

`require_image(step)` in [L73](file:///d:/Niranj/Document_Enhancement/ui_components.py#L73)
checks `state.has_image()`; if nothing is loaded it shows a warning, offers a
`st.page_link("pages/02_upload.py", …)`, and calls `st.stop()` so the rest of
the page does not run. Every processing page calls this at the top. This is the
Python-level equivalent of the template guard `if st.session_state[key] is
None: warn; stop`.

### 7.4 Session-state initialisation

`state.init_state()` ([utils/state.py L71](file:///d:/Niranj/Document_Enhancement/utils/state.py#L71))
loops over `_DEFAULTS` and copies each default into `st.session_state` **only if
the key is absent**. `_fresh_default(key)` (L66) uses `copy.deepcopy` so mutable
defaults (the `history` list) are never shared between reruns.

`reset_all()` (L78) restores fresh defaults for every key. `has_image()` (L94)
uses `is not None` (**never** `if img:` / `or` on arrays — the classic NumPy
truth-value bug).

### 7.5 Sidebar

`sidebar()` in [ui_components.py L106](file:///d:/Niranj/Document_Enhancement/ui_components.py#L106)
shows a thumbnail + `image_utils.image_info()` of the current image, and a
**"Reset all"** button wired to `state.reset_all()`.

### 7.6 Before/After and processing buttons

- `before_after(before, after, …)` (L88) shows two columns with captions.
- `processing_buttons(step_name, target_key, result, params, next_page)` (L139)
  renders:
  - **Apply** → `state.set_value(target_key, result)` + `state.add_history(step_name, params)`
  - **Reset** → clears that key
  - **"Use for next step"** → `st.switch_page(next_page)`

### 7.7 Caching

`pages/07_pipeline.py` wraps the three heavy stages with `@st.cache_data`:
`cached_enhance`, `cached_denoise`, `cached_binarize(img, method, params_items)`.
Params are passed as a **hashable tuple** (`tuple(params.items())`) because
`st.cache_data` requires hashable arguments. 07_pipeline can run the whole chain
in one click and also show a 3-column comparison of all binarization methods.

### 7.8 Export and CSV logging

[pages/09_export.py](file:///d:/Niranj/Document_Enhancement/pages/09_export.py):

- a selectbox to choose which result to export (`cleaned`/`binary`/`denoised`),
- **PNG** via `image_utils.encode_png` + a `st.download_button`,
- a **metrics CSV** (from `state.METRICS`) via `pandas`,
- a **processing-log CSV** built from `state.HISTORY`, and
- sets `state.EXPORTED = True` so the stepper shows completion.

---

## 8. Theme — "Dusty Pink + Gray"

### 8.1 `.streamlit/config.toml`

```toml
[theme]
base = "light"
primaryColor            = "#D7B1B7"   # dusty pink
backgroundColor         = "#FAF7F8"   # page background
secondaryBackgroundColor = "#EAC5CC"  # blush (sidebar / cards)
textColor               = "#3F3F44"
font                    = "sans serif"

[server]
headless = true

[browser]
gatherUsageStats = false
```

This sets Streamlit's own widget colours (sliders, buttons, focus rings).

### 8.2 `assets/style.css` (370 lines)

Injected by `ui.inject_css()`. It defines CSS custom properties in `:root`
(pink `#D7B1B7`, blush `#EAC5CC`, gray `#D8D8DB`, charcoal `#6F6F6F`,
background `#FAF7F8`, ink `#3F3F44`, hover accent `#B9808B`, card radius 14px,
soft shadow) and imports the **Playfair Display** (headings) and **DM Sans**
(body) webfonts. It styles:

- `.de-header` (brand banner with serif title),
- `.de-stepper` / `.de-step` (the progress bar, active/done states),
- the sidebar, pill buttons, `st.page_link`s,
- `st.container(border=True)` cards, expanders, tabs,
- metrics, sliders, file uploader, dataframes,
- plus a responsive media query for narrow screens.

Because `primary`/`background` come from `config.toml` **and** the CSS overrides
widget chrome, the app looks consistent even for widgets that `config.toml`
cannot reach. (For the hover state, the CSS uses dark text `#201F24` over
`#B9808B` to keep WCAG-AA contrast.)

---

## 9. Tests (`tests/`)

| File                                                                                            | What it verifies                                                                                                                                                                                                                                      |
| ----------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [tests/conftest.py](file:///d:/Niranj/Document_Enhancement/tests/conftest.py)                   | Fixtures: `gray` (24×32 ramp), `color`, `tiny_gray` (3×4), `tiny_color`.                                                                                                                                                                              |
| [tests/test_app_smoke.py](file:///d:/Niranj/Document_Enhancement/tests/test_app_smoke.py)       | Headless smoke test. `_load(page, seed)` = `AppTest.from_file(app.py)` → seed `session_state` → `.run()` → `.switch_page(page)` → `.run()`. Loads every page (`PAGES` = pages/01–10) **with and without** an image; asserts no uncaught `.exception`. |
| [tests/test_state.py](file:///d:/Niranj/Document_Enhancement/tests/test_state.py)               | `init_state`, defaults, `reset_all`, `has_image` (`is not None` semantics). Uses `AppTest.from_string` because `st.session_state` needs a Streamlit script context.                                                                                   |
| [tests/test_image_utils.py](file:///d:/Niranj/Document_Enhancement/tests/test_image_utils.py)   | decode/encode round-trip, `convert_to_display` (2-D/3-ch/4-ch), `resize_keep_aspect`, `normalize_intensity`, `image_info`, `to_gray`, `ensure_uint8`.                                                                                                 |
| [tests/test_enhancement.py](file:///d:/Niranj/Document_Enhancement/tests/test_enhancement.py)   | The 4 enhancement functions: shape/dtype preserved, output in 0–255, works on grey and colour, no crash on tiny images.                                                                                                                               |
| [tests/test_denoising.py](file:///d:/Niranj/Document_Enhancement/tests/test_denoising.py)       | The 4 denoising functions, same invariants.                                                                                                                                                                                                           |
| [tests/test_binarization.py](file:///d:/Niranj/Document_Enhancement/tests/test_binarization.py) | The 6 binarization functions; **strictly `0/255`** output; works on grey and colour; tiny images.                                                                                                                                                     |
| [tests/test_morphology.py](file:///d:/Niranj/Document_Enhancement/tests/test_morphology.py)     | The morphology operations + `remove_small_components` / `clean_binary`; binary invariant preserved.                                                                                                                                                   |
| [tests/test_metrics.py](file:///d:/Niranj/Document_Enhancement/tests/test_metrics.py)           | `mse`, `psnr` (incl. `inf`), precision/recall/F-measure, pseudo-F-measure, DRD; and `test_drd_weight_matrix_matches_paper` checks the 5×5 matrix against Lu/Kot/Shi (row 0 = `0.0256, 0.0324, 0.0362, 0.0324, 0.0256`).                               |

Run them with:

```powershell
.\venv\Scripts\python.exe -m pytest -q
```

---

## 10. Limitations and honest issues

These are things I noticed while reading the code, stated plainly.

1. **Unused dependencies.** `scipy` and `pillow` are declared in
   `requirements.txt` but **not imported anywhere in the project code** (a grep
   found hits only inside the venv). `matplotlib` is imported only at
   [modules/enhancement.py L153](file:///d:/Niranj/Document_Enhancement/modules/enhancement.py#L153)
   — i.e. in the **legacy** module, not in the active `pages/` + `utils/`.
   Fix: remove them from `requirements.txt` (or justify them).
2. **Dead constant.** `PIPELINE_KEYS` at
   [utils/state.py L63](file:///d:/Niranj/Document_Enhancement/utils/state.py#L63)
   is defined but never referenced. Fix: either use it in `reset_all()` or
   delete it.
3. **Legacy `modules/` package still present.** `modules/preprocessing.py` and
   `modules/enhancement.py` contain a second, parallel implementation
   (`run_page()`) that duplicates `utils/` + `pages/`. It is not reachable from
   the navigation, so it is dead weight that can confuse a reader (and it is the
   only place with a bare `import matplotlib.pyplot as plt`, which some
   headless Streamlit environments historically tripped over).
   **Fix:** document it as deprecated or remove it.
4. **Ground-truth shape resizing is lossy.** `metrics._match_shapes` (L39)
   nearest-resizes the ground truth to the prediction's shape. If the user
   provides a differently-sized mask, thin strokes can be corrupted, silently
   lowering the metrics. **Fix:** warn when shapes differ.
5. **No hard validation on kerel/param ranges at the UI level for some
   widgets.** `utils` functions validate the dangerous ones
   (`clahe` clip/grid, `sauvola` R, `non_local_means` h, `remove_small_components`
   min_size) — good — but e.g. extreme `block_size` on adaptive binarization is
   only clamped by `_clamp_block`; the clamping rule is worth documenting.
6. **Performance.** `non_local_means` and `07_pipeline` running _all_
   binarization methods on a large scan can be slow; only
   `cached_enhance/denoise/binarize` are cached, not the full comparison loop.
7. **`config.toml` cannot theme everything.** Some widget internals need the CSS
   (which is why `assets/style.css` is 370 lines); this is a maintenance
   burden.
8. **Binary convention must be respected by users of `utils`.** Ink = 0,
   background = 255. `morphology._as_binary` internally flips to ink = 255 and
   back. Any new function must follow the same convention or metrics will be
   wrong. (This is a real footgun for a viva demo.)
9. **`st.page_link` / `st.switch_page` silently break in isolation** —
   they rely on the page registry installed by `st.navigation` in `app.py`.
   Loading a page file directly raises `KeyError: 'url_pathname'`. This is why
   the smoke test always boots through `app.py`.
10. **Not verified:** exact structuring-element shape in `morphology._kernel`
    (I did not print the source of that helper's `getStructuringElement` shape),
    and whether `remove_small_components`'s `min_size=20` default is optimal for
    every DPI. Treat both as "tune per corpus".

### 10.1 Five suggested improvements

1. **Remove dead code & unused deps** (`modules/` legacy package, `scipy`,
   `pillow`, `PIPELINE_KEYS`) so the project reads cleanly.
2. **Add a shape-mismatch warning** in `pages/08_evaluation.py` when the
   ground truth differs in size from the prediction.
3. **Cache the whole 07_pipeline comparison** with `st.cache_data` and a
   progress bar, so running all 6 binarization methods on a big scan is cheap.
4. **Add a "compare against a reference" report** — export a single PNG sheet
   with the original, each method's binary, and the metrics table.
5. **Unit-test the UI guards** (e.g. assert that calling a processing page
   without an image produces a `st.warning` and stops) — currently only
   `test_app_smoke.py` checks "no exception", not "the right warning appears".

---

## 11. Viva prep — 20 likely questions with short model answers

1. **Why does a global threshold (Otsu) fail on unevenly-lit historical
   pages?** Because it picks one cut-off for the whole page; a pixel in a dark
   corner can be darker than paper in a bright corner, so no single cut-off
   separates ink from paper everywhere.
2. **Why does Sauvola beat Otsu on uneven lighting?** Sauvola computes a
   threshold _per local window_ from the local mean `m` and local standard
   deviation `s`: `T = m·(1 + k·(s/R − 1))`. It adapts to local contrast, so it
   tracks the lighting gradient.
3. **Why apply CLAHE before binarization?** CLAHE boosts local contrast and
   normalises illumination differences, which makes the ink/paper separation
   more reliable — but it can amplify noise, so we usually denoise after.
4. **CLHE limiting — what does `clip_limit` do?** It caps how much any histogram
   bin can be amplified, which prevents flat regions (paper) from being blown up
   into noise. Higher = more contrast but more noise.
5. **Opening vs closing — what's the difference?** Opening = erode then dilate;
   it **removes small objects/specks** and keeps the rest. Closing = dilate then
   erode; it **fills small holes** and keeps the rest.
6. **Why use opening for speck removal rather than median blur?** Opening
   removes small connected components based on shape/size and preserves
   text-scale structures better than a blur, which smooths everything.
7. **What does DRD measure?** Distance-Reciprocal Distortion — it penalises each
   wrongly classified pixel in proportion to `1/distance` to the nearest correct
   pixel, normalised by the number of 8×8 non-uniform blocks (NUBN). Small
   isolated specks far from text cost little; errors inside strokes cost a lot.
8. **Why is DRD better than pixel accuracy for documents?** Because pixel
   accuracy is dominated by background; DRD weights errors by their impact on
   legibility/geometry near actual strokes.
9. **What is a pseudo-F-measure and why use it?** It is an F-measure whose
   recall is computed on the **skeleton** of the ground truth, so it rewards
   structurally correct strokes rather than merely thick ink (which would inflate
   a normal F-measure).
10. **Why must the ground truth be a binary mask of the same document?** Metrics
    compare prediction vs the mask pixel-by-pixel; if the content or size
    differs, the comparison is meaningless (and `_match_shapes` nearest-resizing
    a mismatched mask corrupts thin strokes).
11. **What is the ink/background convention here and why does it matter?**
    Ink = 0, background = 255 everywhere (binarization, morphology, metrics).
    If one function flipped it, precision/recall would invert and results would
    silently be wrong.
12. **Why use `is None` and never `or` on arrays?** NumPy arrays raise
    "truth value of an array is ambiguous" when used in a boolean context, so
    `img or default` crashes. We check `img is None`.
13. **Why is `st.cache_data` used with `tuple(params.items())`?** Because
    `st.cache_data` hashes its arguments and dictionaries are not hashable; the
    tuple-of-items form is a hashable equivalent.
14. **Why does the app load pages through `app.py` in tests?** Because
    `st.navigation` in `app.py` installs the page registry that
    `st.page_link`/`st.switch_page` need; loading a page file directly raises
    `KeyError: 'url_pathname'`.
15. **Why do processing pages call `require_image` first?** To guard against a
    missing image: show a warning, offer a link to the upload page, and
    `st.stop()` so nothing downstream crashes.
16. **How does each page find its input?** `pick_source(*keys)` returns the
    first non-`None` value among a prioritised key list (e.g. binarization
    prefers `denoised`, then `enhanced`, `gray`, `original`).
17. **Is PSNR a good metric for binarized documents?** Only as a rough pixel
    error signal; it does not measure text legibility. F-measure, pseudo-F and
    DRD are more meaningful.
18. **Why does Niblack produce speckle on blank areas?** When the local
    standard deviation `s ≈ 0` (flat paper), `T = m + k·s ≈ m`, so tiny noise
    flips pixels to ink. Sauvola's `(s/R − 1)` term suppresses this.
19. **Why is the sidebar "Reset all" useful?** It restores fresh defaults for
    all pipeline keys (`state.reset_all()`), letting the demo restart cleanly
    without restarting the server.
20. **What's the difference between the "Process" pages and "Full Pipeline"?**
    The Process pages run one stage at a time (teaching/debugging), while
    `07_pipeline.py` runs the whole chain in one click (cached) and compares
    all binarization methods side by side (evaluation/demo).

---

## 12. Two-minute spoken demo script (page by page)

> "Hi, this is our project, **Binarization and Enhancement of Historical and
> Degraded Documents**. The problem is that old scans have uneven lighting,
> stains and noise, so a simple threshold cannot separate ink from paper.
>
> Let's start on the **Dashboard** — it summarises the problem, the seven-step
> pipeline, and which algorithms we support.
>
> On the **Upload** page I load a page image. We can optionally resize it, stretch
> its intensity range, and convert it to grayscale. The grayscale version is what
> the rest of the pipeline works on.
>
> On the **Enhancement** page I compare methods: histogram equalization boosts
> global contrast, but for historical pages **CLAHE** is better because it works
> tile-by-tile and won't blow up flat paper. Gamma helps if the scan is
> uniformly dim.
>
> On the **Noise** page I choose a filter. Median removes speckle and preserves
> edges; **Bilateral** and **Non-Local Means** smooth noise while keeping ink
> strokes sharp. I apply the one that looks best.
>
> On the **Binarization** page we see why method choice matters. Watch what
> happens when I pick **Otsu** — the shadowed region turns into a black blob.
> Now I switch to **Sauvola**. It computes a local threshold from the local mean
> and standard deviation, `T = m·(1 + k·(s/R − 1))`, and the shadow disappears,
> giving clean ink.
>
> On the **Morphology** page I clean the result: **opening** removes leftover
> speckles, and I can also drop components smaller than a threshold. That's our
> final binary page.
>
> On the **Evaluation** page I upload the ground-truth mask and get **PSNR,
> F-measure, pseudo-F-measure and DRD**. F-measure tells me how well I caught
> the ink; **DRD** tells me how badly errors are placed — lower is better.
>
> Finally, on the **Export** page I download the cleaned image as PNG, a metrics
> CSV, and a processing-log CSV of every step I performed.
>
> There is also a **Full Pipeline** page that runs the whole chain in one click
> and compares all six binarization methods side by side. That's the project."

---

_End of document. Prepared read-only; no project file was modified except the
creation of this `PROJECT_EXPLANATION.md`._
