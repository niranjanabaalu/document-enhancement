# Team Split — Document Enhancement Project (3 Members)

> Binarization & Enhancement of Historical / Degraded Documents — a Streamlit
> app that runs a document scan through the linear pipeline
> **Upload → Enhance → Denoise → Binarize → Clean → Evaluate → Export**.

This document divides the whole project into **three equal, self-contained
parts** so that each team member can explain their slice to an external
reviewer without depending on the others.

---

## 1. Split principle

The project is split by **responsibility layer**, not alphabetically:

| Member | Role (one-line)                                          | Layer                            |
| ------ | -------------------------------------------------------- | -------------------------------- |
| **M1** | App foundation, session state, image I/O & Upload        | Front-end / infrastructure shell |
| **M2** | The four image-processing algorithm modules              | Core image-processing engine     |
| **M3** | Full-pipeline orchestration, evaluation metrics & export | Analysis, scoring & output       |

Every member owns **source files + the matching unit tests**, plus each can
explain the _shared contracts_ (Section 4) that glue the layers together.

---

## 2. Balance check (lines of code)

Measured with `Get-Content | Measure-Object -Line` on the actual files.

| Member                              | Source LOC | Test LOC | Total LOC |  Share |
| ----------------------------------- | ---------: | -------: | --------: | -----: |
| **M1** — Foundation & Upload        |        576 |      143 |   **719** | 34.5 % |
| **M2** — Processing algorithms      |        576 |      135 |   **711** | 34.1 % |
| **M3** — Pipeline, Metrics & Export |        518 |      139 |   **657** | 31.5 % |
| **Total**                           |       1670 |      417 |  **2087** |  100 % |

Difference between the largest and smallest member is ~9 %, so the work is
divided evenly in both code volume and conceptual load.

---

## 3. Member-wise ownership

### Member 1 — App Foundation, State, Image I/O & Upload

**Owned source files**

| File                                                                            | LOC | Responsibility                                                                                                                                          |
| ------------------------------------------------------------------------------- | --: | ------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [app.py](file:///d:/Niranj/Document_Enhancement/app.py)                         |  43 | Entry point: `st.set_page_config`, CSS injection, `st.navigation` page registry, shared sidebar.                                                        |
| [ui_components.py](file:///d:/Niranj/Document_Enhancement/ui_components.py)     | 153 | Shared UI helpers: brand header, progress **stepper**, image guard, Before/After view, Apply/Reset/Next button row, sidebar.                            |
| [state.py](file:///d:/Niranj/Document_Enhancement/utils/state.py)               |  84 | Single source of truth for all session-state keys (`ORIGINAL`, `GRAY`, `ENHANCED`, `DENOISED`, `BINARY`, `CLEANED`, `METRICS`, `HISTORY`, …).           |
| [image_utils.py](file:///d:/Niranj/Document_Enhancement/utils/image_utils.py)   | 141 | Image I/O and colour helpers: `decode_image`, `encode_png`, `to_gray`, `resize_keep_aspect`, `normalize_intensity`, `convert_to_display`, `image_info`. |
| [01_dashboard.py](file:///d:/Niranj/Document_Enhancement/pages/01_dashboard.py) |  58 | Landing page: workflow overview + quick links + methods table.                                                                                          |
| [02_upload.py](file:///d:/Niranj/Document_Enhancement/pages/02_upload.py)       |  97 | Upload page: file uploader, decode, optional resize / intensity normalisation, grayscale preview, image-info table.                                     |
| `assets/style.css`, `.streamlit/config.toml`                                    |   — | Theme ("Dusty Pink + Gray") and server settings.                                                                                                        |

**Owned tests**

| File                                                                                    | LOC |
| --------------------------------------------------------------------------------------- | --: |
| [conftest.py](file:///d:/Niranj/Document_Enhancement/tests/conftest.py)                 |  24 |
| [test_state.py](file:///d:/Niranj/Document_Enhancement/tests/test_state.py)             |  41 |
| [test_image_utils.py](file:///d:/Niranj/Document_Enhancement/tests/test_image_utils.py) |  78 |

**What to explain to an external reviewer**

- **Architecture story:** `app.py` is deliberately thin — it only registers
  pages and injects CSS; all logic lives in `utils/` and all screens in `pages/`.
- **Session state model:** `utils/state.py` defines every key once, so a single
  `reset_all()` clears the entire session. Explain the canonical keys and the
  `PIPELINE_KEYS` order (Original → Gray → Enhanced → Denoised → Binary → Cleaned).
- **Guards & stepper:** `require_image()` stops a page with a friendly message if
  nothing is uploaded; the `stepper()` shows which pipeline stages are done.
- **Image contract:** every helper is "NumPy array in → NumPy array out",
  colour-safe, and returns `uint8`. `convert_to_display()` exists because
  OpenCV is BGR while `st.image` expects RGB.
- **The reset-on-new-upload logic** in `02_upload.py`: a new file wipes every
  downstream result (`GRAY`, `ENHANCED`, …) so stale outputs never leak.

**Demo talking point:** upload an image → show the stepper "Upload ✓" turning
green → show the optional resize/normalise expanders → open the sidebar and
press **Reset all**.

---

### Member 2 — Image-Processing Algorithms

**Owned source files**

| File                                                                                  | LOC | Responsibility                                                                                         |
| ------------------------------------------------------------------------------------- | --: | ------------------------------------------------------------------------------------------------------ |
| [enhancement.py](file:///d:/Niranj/Document_Enhancement/utils/enhancement.py)         |  79 | Histogram Equalization, CLAHE, Gamma Correction, Brightness/Contrast + `ENHANCEMENT_METHODS` registry. |
| [denoising.py](file:///d:/Niranj/Document_Enhancement/utils/denoising.py)             |  55 | Gaussian Blur, Median, Bilateral, Non-Local Means + `DENOISING_METHODS` registry.                      |
| [binarization.py](file:///d:/Niranj/Document_Enhancement/utils/binarization.py)       |  95 | Otsu, Global, Adaptive Mean, Adaptive Gaussian, Sauvola, Niblack + `BINARIZATION_METHODS` registry.    |
| [morphology.py](file:///d:/Niranj/Document_Enhancement/utils/morphology.py)           |  84 | Erode/Dilate/Open/Close/Gradient/Top-Hat/Black-Hat, speck removal, `clean_binary` + registry.          |
| [03_enhancement.py](file:///d:/Niranj/Document_Enhancement/pages/03_enhancement.py)   |  44 | Enhancement screen (method picker + live Before/After).                                                |
| [04_noise.py](file:///d:/Niranj/Document_Enhancement/pages/04_noise.py)               |  46 | Denoising screen.                                                                                      |
| [05_binarization.py](file:///d:/Niranj/Document_Enhancement/pages/05_binarization.py) |  47 | Binarization screen.                                                                                   |
| [06_morphology.py](file:///d:/Niranj/Document_Enhancement/pages/06_morphology.py)     |  54 | Morphology / clean-up screen.                                                                          |
| [10_about.py](file:///d:/Niranj/Document_Enhancement/pages/10_about.py)               |  72 | About page: documents these algorithms, metrics and limitations.                                       |

**Owned tests**

| File                                                                                      | LOC |
| ----------------------------------------------------------------------------------------- | --: |
| [test_enhancement.py](file:///d:/Niranj/Document_Enhancement/tests/test_enhancement.py)   |  36 |
| [test_denoising.py](file:///d:/Niranj/Document_Enhancement/tests/test_denoising.py)       |  32 |
| [test_binarization.py](file:///d:/Niranj/Document_Enhancement/tests/test_binarization.py) |  32 |
| [test_morphology.py](file:///d:/Niranj/Document_Enhancement/tests/test_morphology.py)     |  35 |

**What to explain to an external reviewer**

- **One uniform contract:** every function takes a NumPy array and returns a
  `uint8` array. Binarization and morphology guarantees are stricter: binary
  output holds **only 0 (ink) and 255 (background)**.
- **Registry pattern:** each module exposes a `*_METHODS` dict mapping a
  display name → callable. The UI and the pipeline page iterate over these
  dicts, so adding a new method needs no UI change.
- **Why these algorithms:** histogram equalization / CLAHE / gamma fix faint,
  low-contrast scans; median & bilateral filters remove scanner noise while
  preserving strokes; Otsu vs. Sauvola vs. Niblack trade off global vs. local
  thresholding for uneven illumination; morphology removes specks and fills
  holes.
- **Colour safety:** luminance-based operations run on the Y channel of YCrCb
  so colour images don't shift hue.
- **Defensive parameter handling:** helper functions like `_odd()`,
  `_force_odd()` and `_clamp_block()` keep kernel/block sizes valid even for
  tiny images, so the UI never crashes.

**Demo talking point:** open Enhancement → switch methods and move a slider to
show the live Before/After change → go to Binarization → compare _Otsu_ (global)
vs _Sauvola_ (local) on a stained document → Morphology → run **Speck removal**.

---

### Member 3 — Pipeline Orchestration, Evaluation & Export

**Owned source files**

| File                                                                              | LOC | Responsibility                                                                                                                          |
| --------------------------------------------------------------------------------- | --: | --------------------------------------------------------------------------------------------------------------------------------------- |
| [metrics.py](file:///d:/Niranj/Document_Enhancement/utils/metrics.py)             | 168 | MSE, PSNR, Precision/Recall, F-measure, pseudo-F-measure (skeleton-based), DRD (Lu, Kot & Shi 2004), plus `evaluate_all()`.             |
| [07_pipeline.py](file:///d:/Niranj/Document_Enhancement/pages/07_pipeline.py)     | 120 | Runs the whole chain in one click with `st.cache_data`, shows all stages side by side and compares every binarization method in a grid. |
| [08_evaluation.py](file:///d:/Niranj/Document_Enhancement/pages/08_evaluation.py) | 123 | Ground-truth upload + metric dashboard + "how to read these metrics" explainer.                                                         |
| [09_export.py](file:///d:/Niranj/Document_Enhancement/pages/09_export.py)         | 107 | Download the result as PNG, the metrics as CSV and the processing log as CSV.                                                           |

**Owned tests**

| File                                                                                | LOC |
| ----------------------------------------------------------------------------------- | --: |
| [test_metrics.py](file:///d:/Niranj/Document_Enhancement/tests/test_metrics.py)     |  65 |
| [test_app_smoke.py](file:///d:/Niranj/Document_Enhancement/tests/test_app_smoke.py) |  74 |

**What to explain to an external reviewer**

- **Orchestration:** `07_pipeline.py` chains Enhance → Denoise → Binarize →
  Clean, writes each stage back into session state, records the parameters in
  the history log, and caches the heavy calls with `@st.cache_data`.
- **Metrics philosophy:** all metrics use the project convention
  **ink = 0, background = 255**. PSNR measures pixel error; Precision/Recall/
  F-measure work on ink pixels; **pseudo-F-measure** relaxes recall against the
  _skeleton_ of the ground truth; **DRD** weights flipped pixels by the
  reciprocal of their distance (closer to human perception, lower is better).
- **Evaluation flow:** the user uploads an optional ground-truth mask; without
  it, only ground-truth-free proxies apply. Explain the confusion counts
  (TP/FP/FN/TN) shown in the breakdown table.
- **Export:** three deliverables — cleaned image (PNG), metrics (CSV) and a
  reproducible processing log (CSV) built from `state.HISTORY`.
- **Integration test:** `test_app_smoke.py` drives the app headlessly with
  Streamlit's `AppTest`, loading every page with and without an image.

**Demo talking point:** open Pipeline → press **Run full pipeline** → show the
stage strip + the "compare all binarization methods" grid → upload a ground
truth on Evaluation → read PSNR / F-measure / pseudo-F-measure / DRD → download
the PNG, metrics CSV and log CSV on Export.

---

## 4. Shared contracts everyone must be able to explain

These cross-cut all three members — each should know them for external Q&A.

1. **The pipeline order (stepper):**
   `Upload → Enhance → Denoise → Binarize → Clean → Evaluate → Export`
   (defined in [ui_components.py](file:///d:/Niranj/Document_Enhancement/ui_components.py#L18)).
2. **Session-state as the data bus:** pages never pass data directly; each
   step reads the previous key and writes its own key via `utils/state.py`.
3. **Array-in / array-out contract:** all `utils/` functions are pure and
   testable; the UI layer only renders.
4. **Ink/background convention:** ink = 0 (dark), background = 255 (light) —
   used by binarization, morphology cleanup and every metric.
5. **The method-registry pattern:** `*_METHODS` dicts drive both the individual
   pages and the pipeline page.

---

## 5. Suggested external explanation flow (15–20 min)

| Order | Who    | What to show                                                                               |
| ----- | ------ | ------------------------------------------------------------------------------------------ |
| 1     | **M1** | The architecture: thin `app.py`, `pages/` vs `utils/`, session state, upload + guards.     |
| 2     | **M2** | Live Before/After on each processing page; compare algorithms and explain why each exists. |
| 3     | **M3** | One-click full pipeline, the metric dashboard and the downloadable outputs.                |
| 4     | All    | Shared contracts (Section 4) + limitations (from `10_about.py`).                           |

---

## 6. Ready-made Q&A (per member)

**M1**

- _Why keep `app.py` thin?_ — Separation of concerns; navigation stays declarative.
- _What happens on a new upload?_ — All downstream keys are reset so no stale result is reused.
- _How do you avoid BGR/RGB mix-ups?_ — `convert_to_display()` converts before `st.image`.

**M2**

- _Why both Otsu and Sauvola?_ — Otsu is a fast global threshold; Sauvola adapts to uneven illumination/stains.
- _How do you keep sharp edges while denoising?_ — Bilateral and Non-Local Means preserve strokes better than Gaussian/median.
- _What guarantees the binary output is clean?_ — The 0/255-only contract, enforced by tests.

**M3**

- _When is DRD useful?_ — When pixel-displaced errors should matter less than clustered ones; it correlates better with perception than PSNR.
- _What is pseudo-F-measure?_ — F-measure whose recall is measured against the skeleton of the ground truth, so thick/thin strokes are treated leniently.
- _What can you export?_ — Result PNG, metrics CSV and the processing log CSV.

---

## 7. Files not owned by a single member (shared)

- `requirements.txt` — pinned dependencies (setup).
- `pytest.ini` — test configuration.
- `README.md`, `PROJECT_EXPLANATION.md`, `PROJECT_TECHNICAL_WALKTHROUGH.md` — shared docs.

> Any member may present these, but **membership ownership stays as defined in
> Section 3** so each person has an equal, clearly bounded slice.
