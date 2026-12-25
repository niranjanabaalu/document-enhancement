# PROJECT_TECHNICAL_WALKTHROUGH.md

**Project:** Binarization and Enhancement of Degraded Historical / Handwritten Documents
**Project root:** `D:\Niranj\Document_Enhancement`
**Purpose of this document:** a beginner-friendly, code-accurate walkthrough prepared for an
MCA project review / viva.

> **Scope note (read this first).**
> This document was written after reading the actual source files listed in §1. Every file name,
> function name and line number below comes from those files. Anything I could not confirm from the
> code is explicitly marked **"not verified"**. Where a feature does **not** exist, it is stated as
> missing (see §1.6 and §3.4). **No source file was modified, renamed or deleted** — the only file
> created is this document.
>
> Note on repositories: the coding project lives in `D:\Niranj\Document_Enhancement`.
> The folder `D:\Niranj\Group_Project\Document_Enhancement` contains only a `requirements.txt`
> (a `pip freeze` listing) and a `venv\`; it has **no** `app.py`, `pages\` or `utils\`.
> All code references below are relative to `D:\Niranj\Document_Enhancement`.

---

## 1. Project Architecture and Folder Structure

### 1.1 What the project does (in one paragraph)

It is a **Streamlit** web app that takes a scanned/photographed historical document through a
**linear image-processing pipeline**:

```
Upload → Enhance → Denoise → Binarize → Clean → Evaluate → Export
```

At every stage the user picks a classical (non-deep-learning) algorithm from a drop-down, tunes its
parameters with sliders, sees a **Before / After** comparison, and stores the result so that the next
stage picks it up automatically. If a ground-truth binary mask is supplied, the app also computes
objective quality metrics (PSNR, F-measure, pseudo-F-measure, DRD) and lets the user download the
result, the metrics and a log of every processing step.

### 1.2 The main entry point

**`app.py`** is the single entry point (`streamlit run app.py`). It is deliberately "thin"
([app.py:5-7](file:///D:/Niranj/Document_Enhancement/app.py#L5-L7)). It only:

1. sets the page configuration,
2. initialises the session state,
3. injects the stylesheet,
4. builds the navigation menu with `st.navigation`,
5. draws the sidebar,
6. runs the selected page.

All image processing lives in the `utils/` package; all screens live in `pages/`.

### 1.3 Folder-by-folder purpose

| Folder / file                                                | Type of code                      | Purpose                                                                                                                                                    |
| ------------------------------------------------------------ | --------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `app.py`                                                     | Entry point / UI bootstrap        | Page config, CSS injection, `st.navigation`, `navigation.run()`.                                                                                           |
| `ui_components.py`                                           | UI helper module                  | Shared presentation widgets: branded header, progress stepper, missing-image guard, Before/After viewer, sidebar, Apply/Reset/Next buttons, `pick_source`. |
| `pages/`                                                     | UI pages (one file per screen)    | The ten screens of the app. Each page = one pipeline stage or a utility screen.                                                                            |
| `utils/`                                                     | Image-processing layer            | Pure NumPy-in → NumPy-out functions, no Streamlit.                                                                                                         |
| `.streamlit/config.toml`                                     | Configuration                     | Theme colours + server settings.                                                                                                                           |
| `assets/style.css`                                           | Styling                           | The "Dusty Pink + Gray" stylesheet.                                                                                                                        |
| `tests/`                                                     | Test suite                        | pytest tests for every `utils` module + a headless UI smoke test.                                                                                          |
| `modules/`                                                   | **Legacy** package (not wired in) | An earlier "Phase"-based implementation. See §1.6.                                                                                                         |
| `requirements.txt`                                           | Dependency pins                   | Declared direct dependencies.                                                                                                                              |
| `pytest.ini`                                                 | Test config                       | `testpaths = tests`.                                                                                                                                       |
| `README.md`                                                  | Docs                              | Setup/run/test instructions.                                                                                                                               |
| `PROJECT_EXPLANATION.md`, `PROJECT_TECHNICAL_WALKTHROUGH.md` | Docs                              | Explanation documents (this one).                                                                                                                          |
| `venv/`                                                      | Environment                       | The Python virtual environment.                                                                                                                            |

### 1.4 Which file contains which _kind_ of logic

| Concern                                      | Where it actually lives                                                                                                                                                                                                          |
| -------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Streamlit UI / navigation**                | `app.py`, `ui_components.py`, all of `pages/*.py`                                                                                                                                                                                |
| **Image upload**                             | `pages/02_upload.py` (widget) + `utils/image_utils.py::decode_image`                                                                                                                                                             |
| **Image pre-processing / utility functions** | `utils/image_utils.py` (`resize_keep_aspect`, `normalize_intensity`, `to_gray`, `convert_to_display`, `image_info`, `ensure_uint8`, `encode_png`, `decode_image`)                                                                |
| **Session-state management (utility)**       | `utils/state.py`                                                                                                                                                                                                                 |
| **Enhancement algorithms**                   | `utils/enhancement.py`                                                                                                                                                                                                           |
| **Noise-removal algorithms**                 | `utils/denoising.py`                                                                                                                                                                                                             |
| **Binarization algorithms**                  | `utils/binarization.py`                                                                                                                                                                                                          |
| **Morphological algorithms**                 | `utils/morphology.py`                                                                                                                                                                                                            |
| **Evaluation logic (metrics)**               | `utils/metrics.py` + UI in `pages/08_evaluation.py`                                                                                                                                                                              |
| **Image comparison & visualisation**         | `ui_components.py::before_after`, `pages/07_pipeline.py` comparison grid, `pages/02_upload.py` two-column preview                                                                                                                |
| **Image downloading / export**               | `pages/09_export.py` + `utils/image_utils.py::encode_png`                                                                                                                                                                        |
| **Dataset handling**                         | **NOT IMPLEMENTED — missing.** There is no dataset folder, no dataset loader, and no bundled sample images. The app works on **user uploads only**; the test suite uses synthetic NumPy arrays generated in `tests/conftest.py`. |

### 1.5 How the files are connected (dependency diagram)

Arrows mean "imports / calls".

```
                              +--------------------------+
                              |         app.py           |
                              |  st.set_page_config()    |
                              |  state.init_state()      |
                              |  ui.inject_css()         |
                              |  st.navigation(_PAGES)   |
                              |  ui.sidebar()            |
                              |  navigation.run()        |
                              +------------+-------------+
                                           |
                +--------------------------+--------------------------+
                |                                                     |
                v                                                     v
     +---------------------+                              +----------------------+
     |  ui_components.py   |                              |      pages/*.py      |
     |  (presentation)     |                              |  (one screen each)   |
     +----------+----------+                              +----------+-----------+
                | imports                                            | imports
                v                                                    v
     +---------------------+                              +----------------------+
     |  utils/state.py     |<----------- read/write ------ |   utils/* (algorithms)|
     |  (session keys)     |                              |  NumPy in -> NumPy out|
     +---------------------+                              +----------+-----------+
                                                                     |
        +----------------+----------------+---------------+---------+----------+
        |                |                |               |                    |
        v                v                v               v                    v
 image_utils.py   enhancement.py   denoising.py   binarization.py   morphology.py   metrics.py
        \                \               |              /                  /
         \                \              |             /                  /
          +---------------+------ use: OpenCV (cv2) / NumPy / scikit-image -----+

Legend:  utils/ NEVER imports streamlit.   pages/ NEVER does pixel math.
         ui_components.py imports streamlit + utils.image_utils + utils.state.
```

Call graph for the _processing_ modules (who calls whom):

```
pages/03_enhancement.py  ──> utils.enhancement.ENHANCEMENT_METHODS[method](src, **params)
pages/04_noise.py        ──> utils.denoising.DENOISING_METHODS[method](src, **params)
pages/05_binarization.py ──> utils.binarization.BINARIZATION_METHODS[method](src, **params)
pages/06_morphology.py   ──> utils.morphology.MORPHOLOGY_METHODS[method](src, **params)
                         └─> utils.morphology.clean_binary(...)          (for "Speck removal")
pages/07_pipeline.py     ──> utils.enhancement / denoising / binarization / morphology
                         └─> st.cache_data wrappers: cached_enhance / cached_denoise / cached_binarize
pages/08_evaluation.py   ──> utils.metrics.evaluate_all(pred, gt)
pages/09_export.py       ──> utils.image_utils.encode_png(img)
pages/02_upload.py       ──> utils.image_utils.decode_image / resize_keep_aspect /
                             normalize_intensity / to_gray / image_info / convert_to_display

utils.enhancement  ──> utils.image_utils (ensure_uint8)
utils.denoising    ──> utils.image_utils (ensure_uint8)
utils.binarization ──> utils.image_utils (to_gray)
utils.morphology   ──> utils.image_utils (ensure_uint8, to_gray)
utils.metrics      ──> utils.image_utils (to_gray) + skimage.morphology.skeletonize
```

### 1.6 The `modules/` package — legacy, not used by the running app

`app.py` does **not** import `modules`. The `modules/` package is an earlier implementation that is
still on disk:

| File                        | State                                                                                                                                                                                                                                                             |
| --------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `modules/__init__.py`       | Package marker only.                                                                                                                                                                                                                                              |
| `modules/preprocessing.py`  | **Working but unused.** `run_page()` does upload + resize + normalise + grayscale (a duplicate of `pages/02_upload.py`).                                                                                                                                          |
| `modules/enhancement.py`    | **Working but unused.** `run_page()` + private helpers `_histogram_equalization`, `_clahe`, `_gamma_correction`, `_adjust_brightness_contrast`. It imports `matplotlib.pyplot` at [line 153](file:///D:/Niranj/Document_Enhancement/modules/enhancement.py#L153). |
| `modules/noise_removal.py`  | Placeholder (`run_page()` only shows an "info" box).                                                                                                                                                                                                              |
| `modules/binarization.py`   | Placeholder.                                                                                                                                                                                                                                                      |
| `modules/postprocessing.py` | Placeholder.                                                                                                                                                                                                                                                      |
| `modules/evaluation.py`     | Placeholder.                                                                                                                                                                                                                                                      |

**Viva tip:** describe `modules/` as "the earlier phase-based version, superseded by `utils/` +
`pages/`; it is retained but not reachable from the navigation menu."

---

## 2. Complete Application Workflow

This is the actual sequence your app follows.

### 2.1 Startup

1. You run `.\venv\Scripts\python.exe -m streamlit run app.py`.
2. Streamlit's server executes `app.py` top-to-bottom.
3. `st.set_page_config(...)` — [app.py:15-20](file:///D:/Niranj/Document_Enhancement/app.py#L15-L20) — sets the browser tab title, icon, wide layout and expanded sidebar.
4. `state.init_state()` — [app.py:23](file:///D:/Niranj/Document_Enhancement/app.py#L23) — creates every session-state key with its default value.
5. `ui.inject_css()` — [app.py:24](file:///D:/Niranj/Document_Enhancement/app.py#L24) — reads `assets/style.css` and injects it once.
6. `_PAGES` (a dict of four sections) is built with `st.Page(...)` — [app.py:26-45](file:///D:/Niranj/Document_Enhancement/app.py#L26-L45).
7. `navigation = st.navigation(_PAGES)` — [app.py:47](file:///D:/Niranj/Document_Enhancement/app.py#L47) — registers the page URLs.
8. `ui.sidebar()` — [app.py:50](file:///D:/Niranj/Document_Enhancement/app.py#L50) — paints the sidebar.
9. `navigation.run()` — [app.py:52](file:///D:/Niranj/Document_Enhancement/app.py#L52) — runs the selected page script (default: Dashboard).

### 2.2 Step-by-step user workflow

**Step 1 — Upload** (`pages/02_upload.py`)

- A `st.file_uploader` accepts `jpg, jpeg, png, bmp, tif, tiff`.
- If nothing is uploaded **and** no image exists yet → a friendly info message and `st.stop()` (L17-19).
- When a **new** file appears, the page: resets all downstream results, decodes the bytes with
  `image_utils.decode_image`, stores the array as `state.ORIGINAL`, saves the name/size, and logs the
  step to `state.HISTORY` (L21-39).
- Optional expanders: **Resize** (`resize_keep_aspect`) and **Intensity normalisation**
  (`normalize_intensity`).
- **Grayscale conversion** checkbox (checked by default) produces `state.GRAY` via `to_gray` (L79-84).
- Two-column preview + an image-information table.

**Step 2 — Enhance** (`pages/03_enhancement.py`) — _optional but recommended_

- Source = `pick_source(state.GRAY, state.ORIGINAL)`, i.e. grayscale if present else the original.
- Drop-down with 4 methods; sliders appear depending on the method
  (CLAHE → clip limit + tile grid; Gamma → gamma; Brightness/Contrast → brightness + contrast).
- Runs inside `st.spinner("Enhancing…")`; shows Before/After; **Apply** stores `state.ENHANCED`.

**Step 3 — Denoise** (`pages/04_noise.py`) — _optional_

- Source = `pick_source(state.ENHANCED, state.GRAY, state.ORIGINAL)`.
- 4 filters (Gaussian, Median, Bilateral, Non-Local Means) → **Apply** stores `state.DENOISED`.

**Step 4 — Binarize** (`pages/05_binarization.py`) — _the core step_

- Source = `pick_source(state.DENOISED, state.ENHANCED, state.GRAY, state.ORIGINAL)`.
- 6 methods (Otsu, Global Threshold, Adaptive Mean, Adaptive Gaussian, Sauvola, Niblack) → **Apply**
  stores `state.BINARY` (strictly `0/255`, ink = 0).

**Step 5 — Clean** (`pages/06_morphology.py`) — _optional_

- Source = `pick_source(state.BINARY, state.DENOISED, state.ENHANCED, state.GRAY, state.ORIGINAL)`.
- 7 morphology operations + a synthetic **"Speck removal"** option that calls `clean_binary` →
  **Apply** stores `state.CLEANED`.

**Step 6 — Evaluate** (`pages/08_evaluation.py`) — _optional, needs ground truth_

- Pick the prediction (Cleaned → Binary → Denoised → Enhanced → Original).
- Upload a ground-truth mask (its own uploader + its own dedup id `_gt_id`).
- `metrics.evaluate_all(prediction, gt)` → four metric tiles + two tables → stored in `state.METRICS`.

**Step 7 — Export** (`pages/09_export.py`) — _optional_

- Choose which result to export; preview + size/channel metrics.
- Three downloads: **PNG** (`encode_png`), **metrics CSV**, **processing-log CSV**
  (built from `state.HISTORY`).

**Alternative "one-click" route** (`pages/07_pipeline.py`)

- Configure Enhancement + Denoise + Binarize in a 3-column panel, press **Run full pipeline**.
- All four results (Enhanced, Denoised, Binary, Cleaned) are computed with cached wrappers and stored
  in one go; the page then shows a pipeline strip and a **3-column comparison of all 6 binarization
  methods**.

### 2.3 Mandatory vs optional stages

| Stage                | Mandatory?                           | Why                                                                                                             |
| -------------------- | ------------------------------------ | --------------------------------------------------------------------------------------------------------------- |
| Upload               | **Mandatory**                        | Nothing can run without `state.ORIGINAL`; every processing page calls `ui.require_image()` and stops otherwise. |
| Grayscale conversion | Optional (default ON)                | Binarization falls back to `ORIGINAL` if `GRAY` is `None`.                                                      |
| Enhance              | Optional                             | `pick_source` falls back to `GRAY`/`ORIGINAL`.                                                                  |
| Denoise              | Optional                             | `pick_source` falls back to `ENHANCED`/`GRAY`/`ORIGINAL`.                                                       |
| Binarize             | **Mandatory to get a binary result** | It is the step that produces `state.BINARY`; the cleaned/exported "binary" outputs depend on it.                |
| Clean (morphology)   | Optional                             | Evaluation/export fall back to `BINARY` if `CLEANED` is missing.                                                |
| Evaluate             | Optional                             | Needs a user-uploaded ground truth; without it the page shows a warning and stops.                              |
| Export               | Optional                             | Works on whatever is available.                                                                                 |

---

## 3. File-wise Code Explanation

### 3.1 Master mapping table

| Component                              | Actual File Name                              | Important Functions                                                                                                                                          | Purpose                                                       |
| -------------------------------------- | --------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------- |
| Entry point / page config / navigation | `app.py`                                      | `st.set_page_config`, `state.init_state`, `ui.inject_css`, `st.navigation`, `ui.sidebar`, `navigation.run`                                                   | Bootstraps the app and registers the 10 pages in 4 sections.  |
| Shared UI helpers                      | `ui_components.py`                            | `inject_css`, `brand_header`, `stepper`, `_completion_flags`, `require_image`, `method_info`, `before_after`, `sidebar`, `pick_source`, `processing_buttons` | Reusable widgets so pages stay short.                         |
| Session-state keys                     | `utils/state.py`                              | `init_state`, `reset_all`, `get`, `set_value`, `has_image`, `add_history`, `clear_history`, `_fresh_default`                                                 | Single source of truth for all session keys.                  |
| Image helpers                          | `utils/image_utils.py`                        | `convert_to_display`, `resize_keep_aspect`, `normalize_intensity`, `image_info`, `decode_image`, `encode_png`, `to_gray`, `ensure_uint8`                     | Decode/encode, colour conversion, resizing, normalisation.    |
| Enhancement algorithms                 | `utils/enhancement.py`                        | `histogram_equalization`, `clahe`, `gamma_correction`, `adjust_brightness_contrast`, `_as_bgr_or_gray`                                                       | Contrast / brightness improvement.                            |
| Denoising algorithms                   | `utils/denoising.py`                          | `gaussian_blur`, `median_blur`, `bilateral_filter`, `non_local_means`, `_odd`                                                                                | Noise suppression.                                            |
| Binarization algorithms                | `utils/binarization.py`                       | `global_threshold`, `otsu`, `adaptive_mean`, `adaptive_gaussian`, `sauvola`, `niblack`, `_local_mean_std`, `_clamp_block`, `_binarize_with_threshold`        | Ink/background separation.                                    |
| Morphology algorithms                  | `utils/morphology.py`                         | `erode`, `dilate`, `opening`, `closing`, `gradient`, `top_hat`, `black_hat`, `remove_small_components`, `clean_binary`, `_kernel`, `_as_binary`              | Binary clean-up.                                              |
| Evaluation metrics                     | `utils/metrics.py`                            | `mse`, `psnr`, `confusion_counts`, `precision`, `recall`, `f_measure`, `pseudo_f_measure`, `drd`, `_drd_weight_matrix`, `_nubn`, `evaluate_all`              | Objective quality numbers.                                    |
| Dashboard screen                       | `pages/01_dashboard.py`                       | (module-level Streamlit calls)                                                                                                                               | Project overview + quick links + methods table + limitations. |
| Upload screen                          | `pages/02_upload.py`                          | (module-level Streamlit calls)                                                                                                                               | File upload, resize, normalise, grayscale.                    |
| Enhancement screen                     | `pages/03_enhancement.py`                     | module-level + `ui.processing_buttons`                                                                                                                       | Enhance UI.                                                   |
| Noise screen                           | `pages/04_noise.py`                           | module-level + `ui.processing_buttons`                                                                                                                       | Denoise UI.                                                   |
| Binarization screen                    | `pages/05_binarization.py`                    | module-level + `ui.processing_buttons`                                                                                                                       | Binarize UI.                                                  |
| Morphology screen                      | `pages/06_morphology.py`                      | module-level + `ui.processing_buttons`                                                                                                                       | Clean-up UI.                                                  |
| Pipeline screen                        | `pages/07_pipeline.py`                        | `cached_enhance`, `cached_denoise`, `cached_binarize` (+ module-level UI)                                                                                    | One-click run + method comparison.                            |
| Evaluation screen                      | `pages/08_evaluation.py`                      | module-level; calls `metrics.evaluate_all`                                                                                                                   | Ground-truth upload + metric display.                         |
| Export screen                          | `pages/09_export.py`                          | module-level; calls `image_utils.encode_png`                                                                                                                 | PNG / CSV downloads.                                          |
| About screen                           | `pages/10_about.py`                           | module-level                                                                                                                                                 | Methods, metrics, limitations, architecture.                  |
| Theme                                  | `.streamlit/config.toml` + `assets/style.css` | CSS custom properties + rules                                                                                                                                | "Dusty Pink + Gray" look.                                     |
| Tests                                  | `tests/*.py`                                  | see §3.4                                                                                                                                                     | Verification.                                                 |

### 3.2 Exact file + function for each algorithm/feature you must mention

| Feature                          | File                                          | Function (line)                                                                                                                                                                                     | How it is called                                                                                                                                                                   |
| -------------------------------- | --------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Streamlit UI & navigation        | `app.py`                                      | `st.navigation`, `navigation.run` ([L47,L52](file:///D:/Niranj/Document_Enhancement/app.py#L47-L52))                                                                                                | Run by Streamlit's server.                                                                                                                                                         |
| Image upload                     | `pages/02_upload.py` + `utils/image_utils.py` | `st.file_uploader` (L12) + `decode_image` ([L125](file:///D:/Niranj/Document_Enhancement/utils/image_utils.py#L125))                                                                                | `image_utils.decode_image(uploaded.getvalue())` — [02_upload.py:30](file:///D:/Niranj/Document_Enhancement/pages/02_upload.py#L30)                                                 |
| Image preprocessing              | `pages/02_upload.py` + `utils/image_utils.py` | `resize_keep_aspect` (L38), `normalize_intensity` (L68), `to_gray` (L148)                                                                                                                           | Called directly in the upload page (L60, L70, L81).                                                                                                                                |
| Histogram Equalization           | `utils/enhancement.py`                        | `histogram_equalization` ([L27](file:///D:/Niranj/Document_Enhancement/utils/enhancement.py#L27))                                                                                                   | `ENHANCEMENT_METHODS[method](source, **params)` — [03_enhancement.py:42](file:///D:/Niranj/Document_Enhancement/pages/03_enhancement.py#L42)                                       |
| CLAHE                            | `utils/enhancement.py`                        | `clahe` ([L41](file:///D:/Niranj/Document_Enhancement/utils/enhancement.py#L41))                                                                                                                    | Same dispatch mechanism.                                                                                                                                                           |
| Gamma Correction                 | `utils/enhancement.py`                        | `gamma_correction` ([L66](file:///D:/Niranj/Document_Enhancement/utils/enhancement.py#L66))                                                                                                         | Same.                                                                                                                                                                              |
| Gaussian Filtering               | `utils/denoising.py`                          | `gaussian_blur` ([L27](file:///D:/Niranj/Document_Enhancement/utils/denoising.py#L27))                                                                                                              | `DENOISING_METHODS[method](source, **params)` — [04_noise.py:44](file:///D:/Niranj/Document_Enhancement/pages/04_noise.py#L44)                                                     |
| Median Filtering                 | `utils/denoising.py`                          | `median_blur` ([L34](file:///D:/Niranj/Document_Enhancement/utils/denoising.py#L34))                                                                                                                | Same.                                                                                                                                                                              |
| Bilateral Filtering              | `utils/denoising.py`                          | `bilateral_filter` ([L41](file:///D:/Niranj/Document_Enhancement/utils/denoising.py#L41))                                                                                                           | Same.                                                                                                                                                                              |
| Global Thresholding              | `utils/binarization.py`                       | `global_threshold` ([L50](file:///D:/Niranj/Document_Enhancement/utils/binarization.py#L50))                                                                                                        | `BINARIZATION_METHODS[method](source, **params)` — [05_binarization.py:45](file:///D:/Niranj/Document_Enhancement/pages/05_binarization.py#L45)                                    |
| Otsu Thresholding                | `utils/binarization.py`                       | `otsu` ([L57](file:///D:/Niranj/Document_Enhancement/utils/binarization.py#L57))                                                                                                                    | Same.                                                                                                                                                                              |
| Adaptive Mean Thresholding       | `utils/binarization.py`                       | `adaptive_mean` ([L64](file:///D:/Niranj/Document_Enhancement/utils/binarization.py#L64))                                                                                                           | Same.                                                                                                                                                                              |
| Adaptive Gaussian Thresholding   | `utils/binarization.py`                       | `adaptive_gaussian` ([L73](file:///D:/Niranj/Document_Enhancement/utils/binarization.py#L73))                                                                                                       | Same.                                                                                                                                                                              |
| Sauvola Thresholding             | `utils/binarization.py`                       | `sauvola` ([L93](file:///D:/Niranj/Document_Enhancement/utils/binarization.py#L93))                                                                                                                 | Same.                                                                                                                                                                              |
| Niblack Thresholding             | `utils/binarization.py`                       | `niblack` ([L108](file:///D:/Niranj/Document_Enhancement/utils/binarization.py#L108))                                                                                                               | Same.                                                                                                                                                                              |
| Erosion                          | `utils/morphology.py`                         | `erode` ([L32](file:///D:/Niranj/Document_Enhancement/utils/morphology.py#L32))                                                                                                                     | `MORPHOLOGY_METHODS[method](source, **params)` — [06_morphology.py:53](file:///D:/Niranj/Document_Enhancement/pages/06_morphology.py#L53)                                          |
| Dilation                         | `utils/morphology.py`                         | `dilate` ([L37](file:///D:/Niranj/Document_Enhancement/utils/morphology.py#L37))                                                                                                                    | Same.                                                                                                                                                                              |
| Opening                          | `utils/morphology.py`                         | `opening` ([L42](file:///D:/Niranj/Document_Enhancement/utils/morphology.py#L42))                                                                                                                   | Same.                                                                                                                                                                              |
| Closing                          | `utils/morphology.py`                         | `closing` ([L47](file:///D:/Niranj/Document_Enhancement/utils/morphology.py#L47))                                                                                                                   | Same.                                                                                                                                                                              |
| Speck Removal                    | `utils/morphology.py`                         | `remove_small_components` ([L73](file:///D:/Niranj/Document_Enhancement/utils/morphology.py#L73)) wrapped by `clean_binary` ([L91](file:///D:/Niranj/Document_Enhancement/utils/morphology.py#L91)) | `morphology.clean_binary(source, min_size=…, fill_holes=…)` — [06_morphology.py:49-51](file:///D:/Niranj/Document_Enhancement/pages/06_morphology.py#L49-L51)                      |
| Precision                        | `utils/metrics.py`                            | `precision` ([L75](file:///D:/Niranj/Document_Enhancement/utils/metrics.py#L75))                                                                                                                    | Inside `evaluate_all`.                                                                                                                                                             |
| Recall                           | `utils/metrics.py`                            | `recall` ([L82](file:///D:/Niranj/Document_Enhancement/utils/metrics.py#L82))                                                                                                                       | Inside `evaluate_all`.                                                                                                                                                             |
| F-measure                        | `utils/metrics.py`                            | `f_measure` ([L89](file:///D:/Niranj/Document_Enhancement/utils/metrics.py#L89))                                                                                                                    | Inside `evaluate_all`.                                                                                                                                                             |
| PSNR                             | `utils/metrics.py`                            | `psnr` ([L55](file:///D:/Niranj/Document_Enhancement/utils/metrics.py#L55)) (uses `mse` L49)                                                                                                        | Inside `evaluate_all`.                                                                                                                                                             |
| Pseudo-F-measure                 | `utils/metrics.py`                            | `pseudo_f_measure` ([L101](file:///D:/Niranj/Document_Enhancement/utils/metrics.py#L101))                                                                                                           | Inside `evaluate_all`.                                                                                                                                                             |
| DRD                              | `utils/metrics.py`                            | `drd` ([L159](file:///D:/Niranj/Document_Enhancement/utils/metrics.py#L159)) + `_drd_weight_matrix` (L124) + `_nubn` (L146)                                                                         | Inside `evaluate_all`.                                                                                                                                                             |
| Image comparison & visualisation | `ui_components.py`                            | `before_after` ([L88](file:///D:/Niranj/Document_Enhancement/ui_components.py#L88))                                                                                                                 | Called by every processing page; the pipeline page adds its own comparison grid ([07_pipeline.py:138-143](file:///D:/Niranj/Document_Enhancement/pages/07_pipeline.py#L138-L143)). |
| Image downloading                | `pages/09_export.py` + `utils/image_utils.py` | `encode_png` ([L140](file:///D:/Niranj/Document_Enhancement/utils/image_utils.py#L140)) + `st.download_button`                                                                                      | [09_export.py:57-64](file:///D:/Niranj/Document_Enhancement/pages/09_export.py#L57-L64)                                                                                            |

### 3.3 Two example code snippets (real code)

**Dispatch pattern** — the UI selects a method by _name_ and calls it through a registry
([03_enhancement.py:26-42](file:///D:/Niranj/Document_Enhancement/pages/03_enhancement.py#L26-L42)):

```python
method = st.selectbox(
    "Enhancement method", list(enhancement.ENHANCEMENT_METHODS), key="enh_method"
)
...
result = enhancement.ENHANCEMENT_METHODS[method](source, **params)
```

**The registry itself** ([utils/enhancement.py:94-99](file:///D:/Niranj/Document_Enhancement/utils/enhancement.py#L94-L99)):

```python
ENHANCEMENT_METHODS = {
    "Histogram Equalization": histogram_equalization,
    "CLAHE": clahe,
    "Gamma Correction": gamma_correction,
    "Brightness / Contrast": adjust_brightness_contrast,
}
```

Every algorithm module ends with such a registry: `DENOISING_METHODS` (denoising.py:67),
`BINARIZATION_METHODS` (binarization.py:117), `MORPHOLOGY_METHODS` (morphology.py:107).
This is why you can add a new algorithm by writing one function and adding one dictionary entry.

### 3.4 What the tests verify (`tests/`)

| File                         | Verifies                                                                                                                                                                                                                                                                                                                                                                                             |
| ---------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `tests/conftest.py`          | Fixtures: `gray` (24×32 ramp), `color` (24×32×3), `tiny_gray` (3×4), `tiny_color`. All synthetic — no image files needed.                                                                                                                                                                                                                                                                            |
| `tests/test_app_smoke.py`    | Boots the real `app.py` with `AppTest`, then `switch_page()` to **each of the 10 pages** — once with an **empty** session (exercises the guards) and once with a **fully seeded** session (`_synthetic_seed()`). Asserts no uncaught exception. Pages must be loaded via `app.py` because `st.page_link`/`st.switch_page` need the registry created by `st.navigation`.                              |
| `tests/test_state.py`        | Runs a script with `AppTest.from_string` to test `init_state`, `set_value`/`get`, `has_image`, `add_history`, `reset_all`, `clear_history`.                                                                                                                                                                                                                                                          |
| `tests/test_image_utils.py`  | `convert_to_display` (grey/BGRA), `resize_keep_aspect`, `normalize_intensity` (flat input → zeros), `image_info`, `to_gray` (colour, 4-channel, copy semantics), `ensure_uint8` (clip −10→0, 300→255), `encode_png` (PNG magic bytes), `decode_image` round-trip + rejects garbage.                                                                                                                  |
| `tests/test_enhancement.py`  | For every registry entry: shape/dtype preserved on grey and colour; tiny images don't crash; `gamma=1` is identity; CLAHE rejects bad clip/tile; gamma rejects 0; histogram equalization spreads the ramp to 0..255.                                                                                                                                                                                 |
| `tests/test_denoising.py`    | Shape/dtype on grey and colour; tiny images; median removes salt-&-pepper; **even kernel is forced odd**; NLM rejects `h=0`.                                                                                                                                                                                                                                                                         |
| `tests/test_binarization.py` | Output is **strictly `{0,255}`**, 2-D, correct shape; works on colour; tiny images; global threshold separates 10 vs 250; Sauvola rejects `r=0`.                                                                                                                                                                                                                                                     |
| `tests/test_morphology.py`   | Classic ops: shape/dtype, colour→grey, tiny images; `remove_small_components` drops a single-pixel speck but keeps a 4×4 blob; `clean_binary` strictly binary; negative `min_size` rejected.                                                                                                                                                                                                         |
| `tests/test_metrics.py`      | MSE/PSNR (0 / ∞ / inverted→0 dB), F-measure 1 for identical and 0 for inverted, precision/recall, pseudo-F, DRD 0 for identical and >0 for inverted, **`test_drd_weight_matrix_matches_paper`** checks row 0 = `[0.0256, 0.0324, 0.0362, 0.0324, 0.0256]`, matrix sums to 1, centre is 0; shape-mismatch is resized (no crash); colour vs grey; `evaluate_all` keys; tiny images; bad beta rejected. |

Run them with:

```powershell
.\venv\Scripts\python.exe -m pytest -q
```

---

## 4. Digital Image Processing Algorithms

Notation: `I` = input, `m` = local mean, `s` = local std-dev, `R` = dynamic range of `s`
(128 for `uint8`), `k`, `C` = tuning constants, `T` = threshold.
**Project-wide convention: ink/foreground = 0, background = 255** (except inside
`morphology._as_binary`, which temporarily flips to ink = 255 for labelling).

### 4.1 Enhancement (`utils/enhancement.py`)

#### (a) Histogram Equalization — `histogram_equalization` (L27)

- **What/why:** The histogram of a faded scan is bunched into a narrow grey band. Spreading it over
  0–255 increases apparent contrast before binarization.
- **Internally:** `cv2.equalizeHist`. For colour input the operation is applied to the **Y channel of
  YCrCb** so colours don't shift (L36-38).
- **Formula:** `s_k = (L − 1) · Σ_{j=0..k} p_r(r_j)`, with `L = 256`.
- **Parameters:** none.
- **Produces:** same shape, `uint8` 0–255 (grey in → grey out; BGR in → BGR out).
- **Pros/cons & when:** fast and effective globally; amplifies noise and paper texture; a mild
  preamble only — prefer CLAHE for uneven lighting.

#### (b) CLAHE — `clahe(img, clip_limit=2.0, tile_grid_size=8)` (L41)

- **What/why:** Histogram equalization done **per tile**, with the histogram "clipped" so flat areas
  (paper) are not amplified. Standard first choice for historical scans.
- **Internally:** `cv2.createCLAHE(clipLimit=…, tileGridSize=(t,t))` then `.apply(...)`; on colour it
  operates on the Y channel (L61-63). Validates `clip_limit > 0` and `tile_grid_size ≥ 1`.
- **Parameters:** `clip_limit` ↑ → more contrast but more amplified noise; `tile_grid_size` ↑ → more
  local behaviour and more noise.
- **When:** **yes** for uneven illumination, usually followed by Denoise.

#### (c) Gamma Correction — `gamma_correction(img, gamma=1.0)` (L66)

- **Formula (as implemented):** `out = 255 · (in/255)^(1/γ)` — note the code uses
  `inv_gamma = 1/gamma` inside the lookup table (L74-77).
- **Internally:** a 256-entry lookup table + `cv2.LUT`. Validates `gamma > 0`.
- **Parameters:** `γ < 1` brightens (good for dim scans), `γ > 1` darkens.
- **When:** uniformly dark/faded pages.

#### (d) Brightness / Contrast — `adjust_brightness_contrast(img, brightness=0, contrast=1.0)` (L81)

- **Formula:** `out = contrast · in + brightness`.
- **Internally:** `cv2.convertScaleAbs(img, alpha=contrast, beta=brightness)`.
- **When:** quick global fix for washed-out or too-dark scans.

### 4.2 Noise removal (`utils/denoising.py`)

#### (a) Gaussian Blur — `gaussian_blur(ksize=5, sigma=0.0)` (L27)

- **Formula:** `G(x,y) = (1/(2πσ²)) · exp(−(x²+y²)/(2σ²))`.
- **Internally:** `cv2.GaussianBlur`; kernel forced odd by `_odd` (L17).
- **Effect:** smooths grain/Gaussian noise; softens edges.
- **When:** paper grain dominates and strokes are thick.

#### (b) Median Blur — `median_blur(ksize=3)` (L34)

- **Formula:** `out(x,y) = median{ I(x+i, y+j) }` over the k×k window.
- **Internally:** `cv2.medianBlur`.
- **Effect:** removes **salt-and-pepper** specks while **preserving edges** (better than Gaussian for
  text); large kernels can erase punctuation.
- **When:** speckled scans/scan noise — the go-to filter.

#### (c) Bilateral Filter — `bilateral_filter(d=9, sigma_color=75.0, sigma_space=75.0)` (L41)

- **Formula:** `w(i,j) = exp(−‖p_i−p_j‖²/(2σ_s²)) · exp(−|I_i−I_j|²/(2σ_c²))`.
- **Internally:** `cv2.bilateralFilter`.
- **Effect:** smooths flat regions but keeps ink edges sharp; slower than Gaussian/median.
- **When:** you must denoise **and** keep fine strokes readable.

#### (d) Non-Local Means — `non_local_means(h=10.0, search_window=21)` (L49)

- **Idea:** average similar _patches_ from across the image, not just neighbours.
  `NL[v](i) = Σ_j w(i,j)·v(j)` with `w(i,j) = exp(−‖v(N_i)−v(N_j)‖²/h²)/Z(i)`.
- **Internally:** `cv2.fastNlMeansDenoising` (grey) or `cv2.fastNlMeansDenoisingColored` (colour);
  `h > 0` validated; `search_window` forced odd.
- **Effect:** highest-quality denoising but the **slowest** of the four.
- **When:** quality matters more than speed.

### 4.3 Binarization (`utils/binarization.py`)

All six return a 2-D `uint8` image containing **only 0 and 255**. The shared helper
`_binarize_with_threshold` (L44) computes `np.where(gray > T, 255, 0)`.

#### (a) Global Threshold — `global_threshold(img, thresh=127)` (L50)

- **Internally:** `cv2.threshold(gray, thresh, 255, cv2.THRESH_BINARY)`.
- **Example:** with `thresh = 127`, pixel `100 → 0` (ink), pixel `200 → 255` (background).
- **Weakness:** one value for the whole page → fails under uneven lighting.

#### (b) Otsu — `otsu()` (L57)

- **Idea/formula:** pick `T` that maximises the **between-class variance**
  `σ²_b(T) = ω₀(T)·ω₁(T)·[μ₀(T) − μ₁(T)]²`.
- **Internally:** `cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY | cv2.THRESH_OTSU)` — OpenCV returns
  the computed `T`, which the code discards (`_, binary = ...`).
- **Pros/cons:** parameter-free and excellent when the histogram is bimodal, but still **global**.
- **When:** normal/clean scans; often beaten by Sauvola when lighting is uneven.

#### (c) Adaptive Mean — `adaptive_mean(img, block_size=31, c=10)` (L64)

- **Formula:** `T(x,y) = mean(block around (x,y)) − C`.
- **Internally:** `cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY, block, C)`;
  the block is forced odd and clamped to the image (`_clamp_block`, L33).
- **Example:** suppose a 31×31 block has mean 180 and `C = 10` → `T = 170`; pixels below 170 become ink.
- **When:** illumination gradients; fast.

#### (d) Adaptive Gaussian — `adaptive_gaussian(img, block_size=31, c=10)` (L73)

- Same as (c) but the local statistic is a **Gaussian-weighted** mean
  (`cv2.ADAPTIVE_THRESH_GAUSSIAN_C`) — slightly smoother/more robust to a single outlier pixel.
- **Global vs adaptive difference (key viva point):** a global method uses one `T` for the whole
  image; an adaptive method computes a **different `T` for every pixel** from its neighbourhood.
- **Otsu vs manual global (key viva point):** Otsu _computes_ the threshold automatically by
  optimising class separation; `global_threshold` uses a **fixed user value** (`thresh=127`) and is
  therefore fully dependent on that choice.

#### (e) Sauvola — `sauvola(img, window=25, k=0.2, r=128.0)` (L93)

- **Formula:** `T = m · (1 + k·(s/R − 1))`.
- **Internally:** local `m` and `s` computed with **box filters** in `_local_mean_std` (L82-90):
  `mean = boxFilter(I)`, `mean_sq = boxFilter(I²)`, `var = max(mean_sq − mean², 0)`, `s = √var`.
  Then `_binarize_with_threshold`. Raises `ValueError` if `r ≤ 0` (L100-101).
- **Example:** `m = 200`, `s = 10`, `R = 128`, `k = 0.2` →
  `T = 200·(1 + 0.2·(10/128 − 1)) = 200·(1 − 0.1844) ≈ 163.1`; pixels darker than ≈163 are ink.
- **When:** **first choice** for degraded/stained documents.
- **Sauvola vs Niblack (key viva point):** Niblack is `T = m + k·s`; in flat paper regions `s ≈ 0`
  so `T ≈ m` and noise flips to ink → heavy speckle. Sauvola's `(s/R − 1)` term is **negative** in
  flat regions, pushing `T` _below_ `m` and suppressing that speckle.

#### (f) Niblack — `niblack(img, window=25, k=-0.2)` (L108)

- **Formula:** `T = m + k·s` with `k` usually negative.
- **Internally:** the same `_local_mean_std` + `_binarize_with_threshold`.
- **When:** rarely alone; needs a strong cleaning stage afterwards.

### 4.4 Morphology (`utils/morphology.py`)

Kernel: `_kernel(ksize)` → `cv2.getStructuringElement(cv2.MORPH_RECT, (k,k))` — a **square**
(rectangle) structuring element (L25-29).

Let `A` = image, `B` = kernel.

- **Erosion** — `erode` (L32): `cv2.erode`. `(A ⊖ B)(x) = min over B` → **bright regions shrink**.
  _In this project (ink = 0, ink is dark) erosion makes the **ink thicker**._
- **Dilation** — `dilate` (L37): `cv2.dilate`. `(A ⊕ B)(x) = max over B` → **bright regions grow**,
  so the **ink gets thinner**.
- **Opening** — `opening` (L42): `A ∘ B = (A ⊖ B) ⊕ B` via `cv2.morphologyEx(..., MORPH_OPEN)`.
  Removes **small bright specks** (on the abstract bright foreground).
- **Closing** — `closing` (L47): `A • B = (A ⊕ B) ⊖ B` via `MORPH_CLOSE`. **Fills small holes**.
- **Morphological Gradient** — `gradient` (L52): `(A ⊕ B) − (A ⊖ B)` → outlines structures.
- **Top-Hat** — `top_hat` (L57, default ksize 9): `A − (A ∘ B)` → small **bright** features.
- **Black-Hat** — `black_hat` (L62, default ksize 9): `(A • B) − A` → small **dark** features.
- **Speck removal** — `remove_small_components(binary, min_size=20)` (L73): flips to "ink = 255"
  with `_as_binary` (L67), runs `cv2.connectedComponentsWithStats(forward, connectivity=8)`, keeps
  components whose `CC_STAT_AREA ≥ min_size`, then flips back to ink = 0. Raises if `min_size < 0`.
  **Example (from the test):** a single-pixel speck and a 4×4 blob with `min_size = 10` → the speck
  disappears, the blob survives.
- **Clean binary** — `clean_binary(binary, min_size=20, fill_holes=True, ksize=1)` (L91): optional
  opening (only if `ksize > 1`), optional closing to fill pinholes, then `remove_small_components`.

**Opening vs closing (key viva point):** opening = erode-then-dilate = "delete small objects";
closing = dilate-then-erode = "fill small holes". **Both keep the main shapes.**

**Erosion vs dilation (key viva point):** erosion shrinks bright areas; dilation grows them. Because
this project uses **ink = 0**, their visible effect on the _ink_ is inverted.

### 4.5 Metrics (`utils/metrics.py`) — summarised; full details in §8.5

- `mse` (L49), `psnr` (L55, `inf` when identical), `precision` (L75), `recall` (L82),
  `f_measure` (L89), `pseudo_f_measure` (L101), `drd` (L159), `evaluate_all` (L199).

---

## 5. Complete Technology Stack

### 5.1 Versions actually installed

The table below was produced by running `.\venv\Scripts\python.exe -m pip freeze` inside
`D:\Niranj\Document_Enhancement`. These match the pins in
[requirements.txt](file:///D:/Niranj/Document_Enhancement/requirements.txt).

### 5.2 Direct dependencies declared in `requirements.txt`

| Technology / Library                            | Actual Version                                  | Purpose in this project                                                                                                          | Where used                                                                                                 |
| ----------------------------------------------- | ----------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------- |
| **Python**                                      | 3.10 (compiled artefacts are `cpython-310.pyc`) | The programming language.                                                                                                        | Whole project.                                                                                             |
| **Streamlit**                                   | `1.49.1`                                        | Web UI framework: widgets, session state, multipage navigation, caching, downloads.                                              | `app.py`, `ui_components.py`, all `pages/*.py`                                                             |
| **OpenCV** (`opencv-python`, imported as `cv2`) | `5.0.0.93`                                      | All actual image operations (filtering, thresholding, morphology, encode/decode, connected components, box filter, resize).      | `utils/image_utils.py`, `enhancement.py`, `denoising.py`, `binarization.py`, `morphology.py`, `metrics.py` |
| **NumPy**                                       | `2.2.6`                                         | Array container for every image; vectorised maths (`np.where`, `np.clip`, `np.sqrt`, `np.mean`).                                 | All `utils/*` and `pages/07_pipeline.py`                                                                   |
| **pandas**                                      | `2.3.3`                                         | Builds the metric/processing-log tables shown with `st.dataframe` and exported as CSV.                                           | `pages/08_evaluation.py` (import at L4), `pages/09_export.py` (import at L6)                               |
| **scikit-image**                                | `0.25.2`                                        | Only used for `skimage.morphology.skeletonize` in the pseudo-F-measure.                                                          | `utils/metrics.py` (import inside `pseudo_f_measure`, L109)                                                |
| **SciPy**                                       | `1.15.3`                                        | **Declared but not imported anywhere in the project's own code** (verified by search). It is present only because it was pinned. | — (see §10 honest notes)                                                                                   |
| **Matplotlib**                                  | `3.10.9`                                        | **Only imported inside the legacy** `modules/enhancement.py` (L153) to draw histograms. Not used by the active app.              | `modules/enhancement.py`                                                                                   |
| **Pillow**                                      | `11.3.0`                                        | **Declared but not imported anywhere in the project's own code.**                                                                | — (see §10)                                                                                                |
| **pytest**                                      | `9.2.0`                                         | Runs the test suite.                                                                                                             | `tests/`                                                                                                   |

### 5.3 Transitive dependencies (installed automatically — **not** your direct dependencies)

These appear in `pip freeze` because other packages need them. You should **not** present them as
"libraries you used":

- **Streamlit's own stack:** `altair 5.5.0`, `blinker`, `cachetools`, `click`, `GitPython`, `pyarrow`,
  `pydeck`, `protobuf`, `tenacity`, `toml`, `tornado`, `watchdog`, `Jinja2`, `itsdangerous` (via
  Jinja2/Flask-style templating).
- **scikit-image's stack:** `imageio`, `tifffile`, `networkx`, `lazy-loader`, `packaging`.
- **pandas' stack:** `python-dateutil`, `pytz`, `tzdata`.
- **Matplotlib's stack:** `contourpy`, `cycler`, `fonttools`, `kiwisolver`, `pyparsing`.
- **General:** `certifi`, `charset-normalizer`, `idna`, `requests`, `urllib3`, `six`, `attrs`,
  `jsonschema`, `referencing`, `rpds-py`, `typing_extensions`, `colorama`, `iniconfig`, `pluggy`,
  `Pygments`, `tomli`, `exceptiongroup`.

### 5.4 Language vs framework vs library vs package (viva concept)

| Term                     | Meaning                                                                                                                                    | Example in **your** project                                                                                      |
| ------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------ | ---------------------------------------------------------------------------------------------------------------- |
| **Programming language** | The syntax/semantics you write.                                                                                                            | **Python** (you write `.py` files).                                                                              |
| **Framework**            | A library that _calls your code_ and dictates the structure ("inversion of control").                                                      | **Streamlit** — it owns the app loop; your `app.py` and page scripts are executed _by_ Streamlit on every rerun. |
| **Library**              | A collection of functions _you call_ when you need them.                                                                                   | **OpenCV**, **NumPy**, **pandas**, **scikit-image**.                                                             |
| **Package / module**     | A way of organising code for import. In Python a **module** is one `.py` file; a **package** is a folder of modules with an `__init__.py`. | `utils` is a **package**; `utils.metrics` is a **module**; `pip install` downloads **distribution packages**.    |

---

## 6. How Streamlit Works in This Project

### 6.1 What Streamlit is and why it is used

Streamlit is a **Python framework** that turns a plain Python script into an interactive web page.
Instead of writing HTML/CSS/JavaScript and a separate back-end API, you write Python: each `st.*`
call renders a widget or output. It is used here because:

- the whole "product" is an **image-processing experiment tool** — no complex front-end is needed;
- it gives a **file uploader, sliders, drop-downs, images, metrics, tables and download buttons** for
  free;
- the image algorithms are already in Python/OpenCV, so there is **no need for a JS/NumPy bridge**;
- **session state** makes the "linear pipeline" easy: each step stores its NumPy array and the next
  step reads it.

### 6.2 What `streamlit run app.py` does

1. Streamlit starts a **local web server** (default `http://localhost:8501`) plus a **browser
   session** connected over a WebSocket.
2. The server **executes `app.py` from top to bottom** to build the page.
3. Whenever the user interacts with a widget (presses a button, moves a slider, uploads a file),
   Streamlit **re-runs the whole script from the top** and sends the new page to the browser.
4. That is why the code must be **idempotent**: everything is recomputed on each rerun, and
   persistent values must live in `st.session_state`.

### 6.3 How the web interface is created

| What you write                                                                          | What the user sees                                             |
| --------------------------------------------------------------------------------------- | -------------------------------------------------------------- |
| `st.set_page_config(...)` (app.py:15)                                                   | Tab title/icon, wide layout, expanded sidebar                  |
| `st.navigation(_PAGES)` (app.py:47)                                                     | Sidebar menu grouped into "Start / Process / Analyze / Output" |
| `st.Page("pages/05_binarization.py", title="Binarization", icon=":material/contrast:")` | A clickable page entry with a Material icon                    |
| `navigation.run()` (app.py:52)                                                          | Executes the selected page script                              |
| `st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)` (ui_components.py:32)    | Injects your own CSS → the Dusty Pink theme                    |
| `st.columns(2)` / `st.container(border=True)`                                           | Two side-by-side bordered cards                                |
| `st.expander("Method & parameters")`                                                    | A collapsible panel                                            |
| `st.spinner("Enhancing…")`                                                              | A spinner while the algorithm runs                             |

### 6.4 How the widgets work (with your code)

```python
# pages/02_upload.py — file uploader
uploaded = st.file_uploader(
    "Upload an image (JPG, JPEG, PNG, BMP, TIFF)",
    type=["jpg", "jpeg", "png", "bmp", "tif", "tiff"],
)
```

```python
# pages/05_binarization.py — drop-down + sliders, parameters collected in a dict
method = st.selectbox("Binarization method", list(binarization.BINARIZATION_METHODS), key="bin_method")
params: dict = {}
if method == "Sauvola":
    params["window"] = st.slider("Window size (odd)", 3, 99, 25, 2, key="bin_sau_w")
    params["k"] = st.slider("k", 0.0, 1.0, 0.2, 0.01, key="bin_sau_k")
```

```python
# ui_components.py:155-163 — buttons that change state
if st.button("Apply", icon=":material/check_circle:", use_container_width=True, key=f"apply_{target_key}"):
    state.set_value(target_key, result)
    state.add_history(step_name, params)
    st.success(f"{step_name}: result stored.")
```

Each widget returns its current value and triggers a rerun on interaction. `key=...` gives the widget
a stable identity so Streamlit remembers it across reruns.

### 6.5 Session state — does this project use it? **Yes, heavily.**

`st.session_state` is a dictionary that survives reruns (per browser session). This project
centralises it in [utils/state.py](file:///D:/Niranj/Document_Enhancement/utils/state.py):

```python
ORIGINAL = "original";  GRAY = "gray";  ENHANCED = "enhanced";  DENOISED = "denoised"
BINARY = "binary";      CLEANED = "cleaned";  GROUND_TRUTH = "ground_truth";  HISTORY = "history"
SOURCE_NAME = "source_name";  SOURCE_SIZE = "source_size";  METRICS = "metrics";  EXPORTED = "exported"
```

```python
def init_state() -> None:
    for key in _DEFAULTS:
        if key not in st.session_state:
            st.session_state[key] = _fresh_default(key)
```

`_fresh_default` uses `copy.deepcopy` so mutable defaults (the `history` list) are never shared
between resets. Pages never hard-code the strings — they import the constants, which prevents the
classic "typo in a key name" bug.

Two extra, _non-canonical_ keys are used as cache guards by the pages: `_upload_id` / `_raw` in
`02_upload.py` and `_gt_id` in `08_evaluation.py`.

### 6.6 How images, tables, metrics and charts are shown

| Call                                           | Where                                                      | What it does                                                                                               |
| ---------------------------------------------- | ---------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------- |
| `st.image(np_array, use_container_width=True)` | `ui_components.before_after`, upload/export/pipeline pages | Displays a NumPy array. **The array must be RGB**, hence `image_utils.convert_to_display` (OpenCV is BGR). |
| `st.metric(label, value)`                      | `pages/08_evaluation.py:90-93`, `pages/09_export.py:39-41` | Big number tiles (PSNR, F-measure, pseudo-F, DRD; width/height/channels).                                  |
| `st.dataframe(df, hide_index=True)`            | `pages/08_evaluation.py`, `pages/09_export.py`             | Interactive tables built with **pandas**.                                                                  |
| `st.caption` / `st.markdown`                   | everywhere                                                 | Small captions and formatted text.                                                                         |
| `st.page_link(...)` / `st.switch_page(...)`    | dashboard, upload, evaluation, and `processing_buttons`    | Navigation between pages.                                                                                  |
| `st.pyplot` (matplotlib)                       | **only** in the legacy `modules/enhancement.py:161`        | Histogram figure — **not** used by the active app.                                                         |

> Note: the active app does **not** use `st.pyplot`, and there is **no** `st.line_chart` /
> `st.bar_chart` / Altair chart anywhere in the active `pages/` or `utils/`. Charts are limited to
> `st.metric` tiles and `st.dataframe` tables.

### 6.7 How the front-end talks to the Python image-processing functions

There is no separate API. The flow is:

```
user widget event
   → Streamlit re-runs the page script
   → page collects widget values into `params`
   → page calls utils.<module>.<function>(source_array, **params)
   → function returns a NumPy array
   → page stores it in st.session_state
   → page calls st.image(...) which serialises the array to the browser
```

Example ([03_enhancement.py:40-42](file:///D:/Niranj/Document_Enhancement/pages/03_enhancement.py#L40-L42)):

```python
with right:
    with st.spinner("Enhancing…"):
        result = enhancement.ENHANCEMENT_METHODS[method](source, **params)
    ui.before_after(source, result, "Before", f"After – {method}")
```

### 6.8 How downloads are generated

Bytes are produced in Python, then handed to `st.download_button`:

- **PNG** — `image_utils.encode_png` uses `cv2.imencode(".png", img)` and returns `buffer.tobytes()`.
- **CSV** — `pandas.DataFrame.to_csv(index=False).encode("utf-8")`.

```python
# pages/09_export.py:49-64
png_bytes = image_utils.encode_png(result)
...
st.download_button("Download PNG", data=png_bytes, file_name=..., mime="image/png", ...)
```

### 6.9 Caching

`pages/07_pipeline.py` caches the three expensive stages:

```python
@st.cache_data(show_spinner=False)
def cached_binarize(img: np.ndarray, method: str, params_items: tuple) -> np.ndarray:
    return binarization.BINARIZATION_METHODS[method](img, **dict(params_items))
```

`st.cache_data` hashes its arguments, so the parameters dict is passed as
`tuple(params.items())` (a hashable tuple) — see [07_pipeline.py:93-95](file:///D:/Niranj/Document_Enhancement/pages/07_pipeline.py#L93-L95).

### 6.10 Architecture diagram

```
        +--------+      click / slider / upload      +----------------------+
        |  USER  | --------------------------------> |  Browser (HTML/JS)   |
        +--------+ <-------------------------------- |  Streamlit frontend  |
                          updated page / images      +----------+-----------+
                                                                |  WebSocket
                                                                v
                                                    +------------------------+
                                                    |  Streamlit server      |
                                                    |  (reruns app.py + the  |
                                                    |   selected page script)|
                                                    +-----------+------------+
                                                                |
                                     +--------------------------+--------------------------+
                                     |                                                     |
                                     v                                                     v
                        +------------------------+                       +----------------------------+
                        | pages/*.py (UI logic)  |                       | utils/*.py (algorithms)    |
                        | widgets, session_state | ---- calls ---------> | NumPy in -> NumPy out      |
                        +-----------+------------+                       +-------------+--------------+
                                    |                                                    |
                                    |                                                    v
                                    |                                       +-----------------------+
                                    |                                       | OpenCV / NumPy /      |
                                    |                                       | scikit-image          |
                                    |                                       +-----------+-----------+
                                    |                                                   |
                                    v                                                   v
                        +------------------------+                     processed NumPy array
                        | st.image / st.metric / | <---------------------------+
                        | st.dataframe / download|
                        +------------------------+
```

---

## 7. Data Flow and Function Calling

### 7.1 Trace of one uploaded image

| #   | What happens                                                                           | Code                                                                                      | Variable / key                                            |
| --- | -------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------- | --------------------------------------------------------- |
| 1   | The uploader returns a Streamlit `UploadedFile` (has `.name`, `.size`, `.getvalue()`). | `pages/02_upload.py:12`                                                                   | `uploaded`                                                |
| 2   | A dedup id is built; if it changed, downstream results are cleared.                    | `02_upload.py:22-28`                                                                      | `upload_id`, `_upload_id`                                 |
| 3   | The bytes are decoded into a NumPy array by OpenCV.                                    | `image_utils.decode_image(uploaded.getvalue())` — `02_upload.py:30`, `image_utils.py:125` | `raw`                                                     |
| 4   | The **pristine** decode is cached so re-runs don't re-decode.                          | `02_upload.py:34`                                                                         | `st.session_state["_raw"]`                                |
| 5   | The working copy becomes the canonical "original".                                     | `02_upload.py:35`                                                                         | `state.ORIGINAL` (`"original"`)                           |
| 6   | Name/size are recorded and the step is logged.                                         | `02_upload.py:36-38`                                                                      | `state.SOURCE_NAME`, `state.SOURCE_SIZE`, `state.HISTORY` |
| 7   | Optional resize / normalisation modify the working array.                              | `02_upload.py:56-73`                                                                      | `working` → `state.ORIGINAL`                              |
| 8   | If the grayscale checkbox is on, a 2-D copy is stored.                                 | `image_utils.to_gray` — `02_upload.py:81-82`                                              | `state.GRAY` (`"gray"`)                                   |
| 9   | Enhancement page picks its input.                                                      | `ui.pick_source(state.GRAY, state.ORIGINAL)` — `03_enhancement.py:13`                     | `source`, `source_key`                                    |
| 10  | The chosen enhancement runs.                                                           | `enhancement.ENHANCEMENT_METHODS[method](source, **params)` — `03_enhancement.py:42`      | `result`                                                  |
| 11  | Apply stores the result + logs.                                                        | `ui.processing_buttons(...)` — `03_enhancement.py:46-52`                                  | `state.ENHANCED`                                          |
| 12  | Denoise picks `ENHANCED` first.                                                        | `04_noise.py:13`                                                                          | `state.DENOISED`                                          |
| 13  | Binarization picks `DENOISED` first.                                                   | `05_binarization.py:13`                                                                   | `state.BINARY`                                            |
| 14  | Morphology picks `BINARY` first.                                                       | `06_morphology.py:13`                                                                     | `state.CLEANED`                                           |
| 15  | Evaluation compares a prediction with the uploaded ground truth.                       | `metrics.evaluate_all(prediction, gt)` — `08_evaluation.py:80`                            | `state.METRICS`                                           |
| 16  | Export turns the chosen array into PNG bytes and the logs into CSV.                    | `encode_png` — `09_export.py:50`                                                          | `state.EXPORTED`                                          |

### 7.2 Which function receives the uploaded image?

`pages/02_upload.py` module-level code (no function — Streamlit pages are scripts) calls
`image_utils.decode_image(...)`. That is the only place raw bytes turn into an image inside the
**active** app.

### 7.3 Which variable stores the original image?

`state.ORIGINAL` → the session-state key `"original"` (constant defined at
[utils/state.py:30](file:///D:/Niranj/Document_Enhancement/utils/state.py#L30)).
The immaculate decode is also kept in `st.session_state["_raw"]`.

### 7.4 How image data moves between modules

Always as a **NumPy array**, never as a file path. `utils` functions take an array and return an
array (the project contract, stated in each module docstring, e.g.
[image_utils.py:14-16](file:///D:/Niranj/Document_Enhancement/utils/image_utils.py#L14-L16)).
Session state is the only "bus" between pages.

### 7.5 How the selected algorithm is determined

By **name**: `st.selectbox` returns a string that is a key in the module registry
(`ENHANCEMENT_METHODS`, `DENOISING_METHODS`, `BINARIZATION_METHODS`, `MORPHOLOGY_METHODS`), and the
page calls `REGISTRY[name](img, **params)`. In `pages/06_morphology.py` one extra synthetic name,
`"Speck removal"`, is appended to the registry keys and handled with an `if/else` branch
([06_morphology.py:27, 48-53](file:///D:/Niranj/Document_Enhancement/pages/06_morphology.py#L27)).

### 7.6 How the evaluation functions receive the images

```python
# pages/08_evaluation.py:26-29 and 80
prediction, pred_name = ui.pick_source(
    state.CLEANED, state.BINARY, state.DENOISED, state.ENHANCED, state.ORIGINAL
)
...
scores = metrics.evaluate_all(prediction, gt)
```

`prediction` is the chosen result array; `gt` is `state.GROUND_TRUTH`, decoded from the second
uploader with `image_utils.decode_image`. Inside `metrics`, shapes are reconciled by
`_match_shapes` (nearest resize of the ground truth) before any comparison.

### 7.7 How the final output reaches the UI

`result = state.get(chosen_key)` → `st.image(image_utils.convert_to_display(result))` for the preview
→ `st.download_button(data=image_utils.encode_png(result))` for the file. Because
`convert_to_display` repaints BGR→RGB, the colours the browser shows match OpenCV's internal order.

---

## 8. Viva Preparation (30 questions with answers)

### 8.1 Streamlit & technology stack (10)

**Q1. Why did you choose Streamlit instead of a Django/Flask + HTML front end?**
Because the project is an interactive image-processing tool. Streamlit gives file upload, sliders,
drop-downs, image display, metrics, tables and downloads with **no HTML/CSS/JS and no REST API** —
which removes an entire layer. Django would be better only if we needed multi-user accounts, a
database or a heavy URL-routed site.

**Q2. How does `streamlit run app.py` work?**
It starts a local server (default port 8501) and a WebSocket session; the server **executes
`app.py` top to bottom** to render the page, then re-executes the script on every user interaction.

**Q3. What is `st.session_state` and does your project use it?**
It is a per-session dictionary that survives reruns. **Yes** — it is the backbone of the pipeline;
all keys are centralised in `utils/state.py` (`original`, `gray`, `enhanced`, `denoised`, `binary`,
`cleaned`, `ground_truth`, `history`, `metrics`, `exported`).

**Q4. Why must the app be "idempotent"?**
Because Streamlit re-runs the whole script on every interaction. Anything that must persist has to be
in `st.session_state`; anything recomputed must give the same result for the same input.

**Q5. Why do you use `key=` on widgets?**
To give each widget a stable identity across reruns, so its state (e.g. a slider position) is
remembered and not confused with another widget.

**Q6. How does the multipage navigation work?**
`st.navigation(_PAGES)` where `_PAGES` is a dict of four lists of `st.Page(...)`. `navigation.run()`
executes the selected page. `st.page_link`/`st.switch_page` then work because this registry exists.

**Q7. Why do your tests load pages through `app.py` instead of importing them?**
Because `st.page_link`/`st.switch_page` need the page registry that `st.navigation` installs in
`app.py`. Loading a page file directly raises `KeyError: 'url_pathname'`. That's why
`tests/test_app_smoke.py` boots `app.py` and then calls `AppTest.switch_page(page)`.

**Q8. What does `@st.cache_data` do and where do you use it?**
It caches a function's return value keyed by its arguments. Used in `pages/07_pipeline.py` for
`cached_enhance`, `cached_denoise`, `cached_binarize`. Because dicts aren't hashable, params are
passed as `tuple(params.items())`.

**Q9. How do you download a result?**
`st.download_button` with bytes: PNG bytes from `cv2.imencode(".png", img).tobytes()`, CSV bytes from
`DataFrame.to_csv(index=False).encode("utf-8")`.

**Q10. Which libraries does your project actually use, and what for?**
Python 3.10 (language), **Streamlit 1.49.1** (UI framework), **OpenCV 5.0.0.93** (all image
operations), **NumPy 2.2.6** (arrays), **pandas 2.3.3** (tables/CSV), **scikit-image 0.25.2**
(`skeletonize` for the pseudo-F-measure), **pytest 9.2.0** (tests). SciPy and Pillow are declared in
`requirements.txt` but not imported by our code; Matplotlib is only used by the legacy `modules/`
package.

### 8.2 Digital Image Processing algorithms (10)

**Q11. Why does global thresholding fail on unevenly lit pages?**
It uses one cut-off for the whole image. In a dark corner ink may be as bright as paper in a bright
corner, so no single value separates them everywhere.

**Q12. How is Otsu different from a manual global threshold?**
A manual global threshold uses a **fixed** value you choose (default 127 in
`global_threshold`). Otsu **computes** the value by maximising between-class variance
`ω₀ω₁(μ₀−μ₁)²`.

**Q13. Explain Sauvola's formula and why it is suited to historical documents.**
`T = m·(1 + k·(s/R − 1))`. It adapts to the **local mean `m`** and **local standard deviation `s`**,
so it follows illumination gradients and handles low-contrast ink. That's why it's our recommended
method for stained/degraded pages.

**Q14. Sauvola vs Niblack?**
Niblack: `T = m + k·s`. In flat paper `s ≈ 0` so `T ≈ m`, and sensor noise flips pixels to ink →
heavy speckle. Sauvola adds `(s/R − 1)`, which is negative in flat regions, lowering `T` and
suppressing that speckle.

**Q15. Adaptive Mean vs Adaptive Gaussian thresholding?**
Both compute `T = local_mean − C` per pixel. Adaptive Mean uses a **plain average** over the block;
Adaptive Gaussian uses a **Gaussian-weighted** average, so a single extreme pixel in the block has
less influence (slightly smoother, more robust).

**Q16. Gaussian vs Median vs Bilateral filtering?**
Gaussian is a weighted average → smooths but blurs edges. Median takes the middle value → removes
salt-and-pepper while **preserving edges**. Bilateral weights neighbours by both distance **and**
intensity difference → smooths flat areas while **keeping ink edges sharp** (slower).

**Q17. What is Non-Local Means and its trade-off?**
It averages similar **patches** found anywhere in the image (`w ∝ exp(−‖patch diff‖²/h²)`). Highest
quality, but the slowest filter.

**Q18. Erosion vs Dilation?**
Erosion takes the local **minimum** → shrinks bright regions; dilation takes the local **maximum** →
grows bright regions. Because our convention is ink = 0, erosion makes the **ink thicker** and
dilation makes it **thinner**.

**Q19. Opening vs Closing?**
Opening = erosion then dilation → **removes small objects/specks**. Closing = dilation then erosion →
**fills small holes**. Both preserve the main shapes.

**Q20. What is "speck removal" in your project and how is it implemented?**
It is `remove_small_components`: label the ink with `cv2.connectedComponentsWithStats(..., connectivity=8)`
and delete components whose pixel area is below `min_size` (default 20). It's exposed in the UI as the
"Speck removal" option (via `clean_binary`).

### 8.3 Architecture & workflow (5)

**Q21. What is the entry point of your project and what does it do?**
`app.py` — it configures the page, initialises session state, injects CSS, registers the navigation
and runs the selected page. It contains no image processing.

**Q22. How is your project layered?**
Three layers: **UI** (`app.py`, `ui_components.py`, `pages/`), **algorithm layer**
(`utils/*`), and **state layer** (`utils/state.py`). `utils/` never imports Streamlit and `pages/`
never does pixel maths — so algorithms are unit-testable without a browser.

**Q23. How does each page find the previous step's output?**
`ui.pick_source(*keys)` returns the first **non-`None`** array among a prioritised key list. Example:
binarization uses `pick_source(DENOISED, ENHANCED, GRAY, ORIGINAL)`.

**Q24. How do you guard against a missing image?**
`ui.require_image(step)` checks `state.get(state.ORIGINAL) is None`; if so it shows a warning, a link
to the Upload page, and calls `st.stop()`. Every processing page calls it at the top.

**Q25. Why do you use `is None` instead of `if img:` for NumPy arrays?**
A NumPy array in a boolean context raises "the truth value of an array is ambiguous" (it can contain
many elements). So we always test `img is None`; the legacy code even carries that as a comment
(`modules/enhancement.py:88-89`).

### 8.4 Evaluation metrics (5)

**Q26. How is PSNR computed and what does a good value look like?**
`MSE = mean((a−b)²)`; `PSNR = 10·log10(255²/MSE)` dB. Identical images give `inf`. Higher is better;
≈30 dB is decent, ≈40 dB is very close. It's a **pixel** metric and doesn't measure legibility.

**Q27. Precision, Recall and F-measure — on what class?**
On the **ink (dark) pixels**. `Precision = TP/(TP+FP)`, `Recall = TP/(TP+FN)`,
`F = (1+β²)·P·R/(β²·P + R)` with β = 1 by default. Higher is better.

**Q28. What is the pseudo-F-measure?**
An F-measure whose recall is measured against the **skeleton** of the ground truth:
`pRecall = |Skeleton(GT) ∩ Pred| / |Skeleton(GT)|`, then `pFM = 2·pRecall·P/(pRecall + P)`. It is more
forgiving of stroke **thickness**, so it rewards structurally correct strokes rather than just thick
ink.

**Q29. What does DRD measure, and how is it computed in your code?**
Distance-Reciprocal Distortion (Lu, Kot & Shi, IEEE SPL 2004). For every pixel that differs from the
ground truth it adds a penalty from the normalised 5×5 reciprocal-distance weight matrix, then
divides by **NUBN** (number of non-uniform 8×8 blocks in the ground truth): `DRD = Σ DRD_k / NUBN`.
**Lower is better**; 0 means identical. It correlates better with human perception than PSNR because
isolated specks far from text cost little while errors inside strokes cost a lot.

**Q30. What ground truth does your app need?**
A **binary mask of the same document** (ideally the same size and alignment). `metrics._match_shapes`
will nearest-resize a differently sized mask, but resizing a mask can corrupt thin strokes — so supply
a same-size mask. Without a ground truth the Evaluation page stops with a warning.

---

## 9. Final Deliverables

The deliverable requested is this document:

- **File name:** `PROJECT_TECHNICAL_WALKTHROUGH.md`
- **Location:** project root — `D:\Niranj\Document_Enhancement\PROJECT_TECHNICAL_WALKTHROUGH.md`

It contains:

- Actual project architecture (§1.5 diagram) and folder/file mapping (§1.3, §3.1)
- The complete workflow from startup to download (§2)
- File-wise code explanation with exact file + function + line references (§3)
- Algorithm explanations with formulas, parameters and numeric examples (§4)
- Technology stack with **actual installed versions** from `pip freeze` (§5)
- A from-the-basics explanation of Streamlit in this project, with real snippets and an architecture
  diagram (§6)
- The data-flow trace of one image through the code (§7)
- 30 viva questions and answers (§8)
- Important code snippets throughout

---

## 10. Honest Notes, Missing Pieces and Suggested Improvements

These are observations made **while reading the code** — they are stated so you are not caught out in
the viva.

### 10.1 Missing / not implemented

1. **No dataset handling.** There is no dataset folder, loader, or bundled sample images. The app only
   processes user uploads; tests use synthetic arrays (`tests/conftest.py`).
2. **No deep-learning / AI component.** Everything is classical OpenCV/scikit-image — as the
   Dashboard itself states ("classical (non-deep-learning) image-processing pipeline").
3. **No SSIM** although the legacy `modules/evaluation.py` placeholder mentions it. Not implemented.
4. **No user accounts, database, or persistence.** Results live only in the browser session.
5. **No 2-D/rotation deskew or dewarping** for skewed scans — not implemented.

### 10.2 Code observations (honest issues)

1. **Unused declared dependencies.** `scipy` and `pillow` are pinned in `requirements.txt` but not
   imported by any project file (verified by searching the codebase). `matplotlib` is imported only
   at [modules/enhancement.py:153](file:///D:/Niranj/Document_Enhancement/modules/enhancement.py#L153),
   i.e. in the **legacy** package, not in the running app.
2. **Dead constant.** `PIPELINE_KEYS` is defined at
   [utils/state.py:63](file:///D:/Niranj/Document_Enhancement/utils/state.py#L63) but never
   referenced anywhere.
3. **Unused variable.** In [pages/08_evaluation.py:24](file:///D:/Niranj/Document_Enhancement/pages/08_evaluation.py#L24)
   `available` is computed but never used afterwards (it _is_ used in `pages/09_export.py`).
4. **`pages/10_about.py:31`** iterates `for name in enhancement.ENHANCEMENT_METHODS:` — iterating a
   dict yields its keys, which is what's intended here, but writing `ENHANCEMENT_METHODS.items()`
   would be clearer.
5. **Legacy `modules/` package** duplicates the pipeline (`preprocessing.py`, `enhancement.py`) and
   is a source of confusion, since it is not reachable from the navigation.
6. **Label nuance in `08_evaluation.py`** — the candidate `state.ORIGINAL` is labelled
   `"Original (grayscale)"`, but `ORIGINAL` can be a **colour** array if grayscale conversion was
   switched off. `metrics._to_binary` still converts it internally, so the numbers are fine; only the
   label can be misleading.
7. **Ground-truth resizing is lossy** — `_match_shapes` nearest-resizes a mismatched ground truth; no
   warning is shown to the user.
8. **DRD "good" thresholds** are not defined anywhere in the code; what counts as a good DRD depends on
   the corpus — **not verified** for your specific dataset.
9. **`utils/state.py` reset coverage** — `reset_all()` resets every `_DEFAULTS` key, but the page-level
   cache guards `_upload_id`, `_raw` (upload) and `_gt_id` (evaluation) are **not** in `_DEFAULTS`, so
   "Reset all" does not clear them. In practice the upload dedup id protects you, but it is worth
   knowing.

### 10.3 Five suggested improvements

1. **Clean up `requirements.txt`** — drop `scipy` and `pillow` if truly unused, or use them; and either
   delete the legacy `modules/` package or mark it clearly as deprecated.
2. **Warn on ground-truth shape mismatch** in `pages/08_evaluation.py` before nearest-resizing.
3. **Cache the whole pipeline comparison** in `pages/07_pipeline.py` (the 6-method comparison grid is
   recomputed every rerun) and add `st.cache_data` around `clean_binary`.
4. **Add an evaluation report export** — one PNG contact-sheet (original + each method's binary + the
   metrics table) so a reviewer can see everything at once.
5. **Add UI-guard tests** that assert the _warning_ appears when a processing page is opened with no
   image (today `test_app_smoke.py` only checks that no exception is raised).

---

_Prepared read-only. No source code, configuration or test file was modified; the only file created is
this `PROJECT_TECHNICAL_WALKTHROUGH.md`._
