# disinfo-embedding

## Active dataset: EUvsDisinfo

The active viewer uses the 14,497 documented EUvsDisinfo cases and the fixed baseline UMAP coordinates. Annual slices cover 2015–2022 from the CSV `Date` field (`DD.MM.YYYY`). Each case retains its baseline X/Y coordinate; no embedding or projection refit is performed.

Year contours use a common grid, bandwidth and contour scale. This is documented case density, not reach, truth, influence or societal prevalence. UMAP can distort density. The MisinfoTeleGraph subset remains in `outputs/misinfotelegraph/` as a separate independent layout.

```bash
.venv/bin/python disinfo_wizmap.py outputs/baseline/euvsdisinfo_xy.csv --out outputs/wizmap
.venv/bin/python -m http.server 8000 --bind 127.0.0.1 --directory outputs/wizmap
```

Open [the viewer](https://viulab-hh.github.io/disinfo-embedding/) and enable **Time** in the WizMap controls to inspect the yearly slices. EUvsDisinfo is preserved in `outputs/archives/euvsdisinfo-2026-12-17/` with a SHA256 manifest. See [dataset transition details](docs/DATASET_SWITCH.md).

## Archived EUvsDisinfo workflow and deployment reference

The following documents the original dataset and its pipeline. The active landscape above replaces it; existing commands below remain useful for reproducing the archive.

Research prototype within respirAR: semantic and temporally dynamic information landscapes based on documented disinformation cases. The first milestone converts EUvsDisinfo case texts into a fixed two-dimensional coordinate system. Later milestones add narrative extraction, source filters, density surfaces, and immersive visualization.

## Quick start (VS Code)

Open this repository folder in VS Code. Use Python 3.11 (recommended). Install the Python extension and, optionally, the official OpenAI Codex extension. Codex can read `AGENTS.md` for project-specific context.

Create a virtual environment in the repository root:

```bash
python -m venv .venv
```

Activate it (macOS/Linux: `source .venv/bin/activate`; Windows PowerShell: `.\.venv\Scripts\Activate.ps1`). Alternatively choose the `.venv` interpreter in VS Code and use a new terminal.

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pytest -q
```

Download the original CSV from [Mendeley Data, version 3](https://data.mendeley.com/datasets/yhdtkszvgp/3) and put it in `data/raw/`. The CSV and model weights are not bundled. Rename the file locally to `euvsdisinfo.csv` or adjust the command below.

```bash
python respirAR_embeddings.py data/raw/euvsdisinfo.csv --out outputs/baseline
```

The first run downloads model weights from Hugging Face; internet access and sufficient disk/RAM are required. No OpenAI API key is required. CPU works; a supported GPU can accelerate encoding. If input is multilingual, consider `--model sentence-transformers/paraphrase-multilingual-mpnet-base-v2` after checking the data language and model suitability. Do not mix embeddings from different models in a shared projection.

## Outputs

| File | Content |
|---|---|
| `euvsdisinfo_xy.csv` | All original columns plus `case_id`, `X`, `Y`, `embedding_truncated` |
| `embeddings.npz` | Normalized semantic vectors and matching case IDs |
| `umap.joblib` | Fitted projection; load only trusted local files |
| `method.json` | Input SHA256, parameters, package versions, sample trustworthiness |
| `semantic_map.png` | Scatterplot of the projected cases |

Coordinates are dimensionless, not geographic. Empty case texts retain their original rows but have no coordinates. Case IDs are row-based, stable only for an unchanged input ordering; use source links to design persistent IDs for future imports.

## Data and method

Dataset: Barbaro & Skumanich (2023), EUvsDisinfo, version 3, DOI [10.17632/yhdtkszvgp.3](https://doi.org/10.17632/yhdtkszvgp.3), CC BY 4.0 as reported by the data publisher. Original database: https://euvsdisinfo.eu/disinformation-cases/. Verify the license and terms for any additional data and original publications before redistributing them.

Input fields: `Title` and `Disinformation` only; rebuttals are deliberately excluded from semantic encoding. Default encoder: [BAAI/bge-base-en-v1.5](https://huggingface.co/BAAI/bge-base-en-v1.5), 768-dimensional vectors. UMAP: cosine metric, 30 neighbors (or fewer for small samples), min_dist 0.1, seed 42. The code flags truncation and reports projection diagnostics. Dependencies have compatibility bounds, not a fully validated lockfile; record the actual environment after the first successful real run.

A case is not a validated narrative. Counts reflect monitored/documented cases, not population-level prevalence, reach, credibility, or origin. UMAP distances especially between distant groups and local density can be distorted; validate alternative projections and density assumptions before interpretation.

## Project status

- Implemented: ingestion, semantic encoding, 2D UMAP, export, diagnostic scatterplot.
- Included: original standalone Google Colab notebook in `notebooks/` (historical snapshot, not automatically synchronized with script).
- Validated locally on 2026-12-16: all three offline tests, a 100-case smoke run, and the full 14,497-case CSV completed in a Python 3.11.4 virtual environment. All original field values and case/vector/coordinate alignment were verified; embeddings and coordinates are finite. One case exceeded the 512-token context limit. Sample trustworthiness was 0.8769 (2,000 cases, k=15, cosine metric); this does not validate narrative labels or density interpretation.
- Local results are in `outputs/baseline/`, including `validation.json`, `input_audit.json`, `runtime.json` (exact model revision), `environment.txt` (installed versions), and `run.log`. These generated files and the model cache are ignored by Git. The input used was `data/euvsdisinfo_all_texts_rename.csv`, SHA256 `31c55724efcd704493adccb60ab669c31908920920cbb4d45f0c74e211b83994`. Dataset version authentication, corpus-wide language verification, and projection sensitivity comparisons remain open.
- Planned: see `docs/ROADMAP.md`.

## Git

The supplied ZIP is a local Git repository with an initial commit and no configured remote. Open the extracted root directory. To publish, create an empty GitHub repository and run `git remote add origin <your-repository-url>` followed by `git push -u origin main`. Check `git status` before publishing. Input CSVs, outputs, and virtual environments are ignored by default.

## Local WizMap visualization

The optional [WizMap](https://github.com/poloclub/wizmap) viewer reuses the saved baseline X/Y coordinates. It does not recompute embeddings or fit another projection.

```bash
.venv/bin/python -m pip install -r requirements-wizmap.txt
.venv/bin/python disinfo_wizmap.py outputs/baseline/euvsdisinfo_xy.csv --out outputs/wizmap
.venv/bin/python -m http.server 8000 --bind 127.0.0.1 --directory outputs/wizmap
```

Open http://127.0.0.1:8000 while the server is running. Zoom, search, and select points to inspect cases and source links. Original fields, including fact-check context, remain in point details; only `Title` and `Disinformation` contribute to keyword summaries. Unprojected rows are omitted and listed in `export.json`.

The generated [3D density landscape](http://127.0.0.1:8000/terrain3d.html) renders the existing annual KDE grids with Three.js; its year slider uses the same fixed X/Y layout. Case documents appear as selectable points for the chosen year: hover for the title and click to inspect the claim, fact-check context and source link. Height and color encode within-year normalized documented-case density on one shared scale, not reach or prevalence. X/Y remain projected semantic coordinates, and UMAP can distort density. Three.js is loaded from a pinned jsDelivr CDN URL, so the 3D view requires network access to that CDN.

The local export contains `data.ndjson`, `grid.json`, bundled `viewer.html`, the Three.js `terrain3d.html`, an explanatory `index.html`, and `export.json` with parameters and input hash. WizMap 0.1.7 is pinned because its bundled notebook HTML helper is used to serve the browser app locally.

WizMap labels are automated unigram TF-IDF summaries of spatial tiles, not validated narratives. Contours use a normalized Gaussian KDE on the existing projected coordinates, a 200-by-200 grid, all projected cases, seed 42, and WizMap's bandwidth formula `n ** (-1/6)`. These exploratory contours are not the roadmap's controlled temporal density analysis: UMAP can distort density, and documented case density is not reach or societal prevalence.

## GitHub Pages deployment

The manual `.github/workflows/pages.yml` workflow deploys a reviewed release asset, not the repository root. Generated viewer data and model files remain outside Git. Only the seven allowlisted static files are included; the workflow checks the bundle SHA256 before extracting it. No embedding recomputation is needed in CI.

Prepare the bundle after exporting the viewer:

```bash
.venv/bin/python scripts/pages_bundle.py pack
```

This produces ignored `outputs/wizmap-pages.zip` and `outputs/wizmap-pages.sha256`. The bundle includes all public case texts and metadata in `data.ndjson`, together with the interactive viewer, methodology, dataset attribution, and WizMap license. Review `http://127.0.0.1:8000` before publishing.

To publish when ready:

1. Commit and push the exporter, scripts, tests, attribution assets, and workflow to `main`.
2. In repository **Settings → Pages → Build and deployment**, select **GitHub Actions**.
3. Create a GitHub release with a unique tag, such as `wizmap-2026-12-16`, and attach `outputs/wizmap-pages.zip`. Attach `outputs/wizmap-pages.sha256` too when available.
4. Publishing the release starts **Publish WizMap to GitHub Pages** automatically.
5. The deployment job reports the live URL: `https://viulab-hh.github.io/disinfo-embedding/`.

For an update, regenerate and review the viewer, package it, and publish a new reviewed release. Only release publication triggers deployment; pushes to `main` do not.

The dataset publisher lists CC BY 4.0 at <https://data.mendeley.com/datasets/yhdtkszvgp/3>. Visible attribution and `NOTICE.txt` identify the authors, source, license, and transformations; the bundled WizMap MIT notice is retained. The source schema/counts match the publisher's description, but the original CSV's byte identity with the published download has not been independently established.

### Year slider

The viewer now includes annual slices from the CSV `Date` field (`DD.MM.YYYY`). Enable **Time** in WizMap's controls, then drag the slider or press play. Disable Time to return to all cases. Years are discrete, and empty intervening years are represented with zero cases. Each case retains its baseline X/Y coordinates.

Year contours represent within-year normalized Gaussian KDE, with a common reference grid, bandwidth `N ** (-1/6)` derived from the total projected case count, and common contour thresholds across years. Compare spatial shares, not absolute volume; the case count displays the volume for the selected year. The all-years contours, keyword summaries, and search remain corpus-wide. These exploratory densities remain sensitive to UMAP distortion. Dates/counts describe the documented corpus, and the first/last years may be incomplete.

The 3D view turns those same annual KDE grids into a Three.js surface. Its vertical and color scales use the common maximum across all annual grids, keeping year-to-year heights comparable; contour lines are drawn at shared fractions of that maximum. The surface does not refit coordinates or KDE. Use the slider to compare years; the display also reports each year's documented case count. Density describes only the monitored corpus, and visual height must not be interpreted as societal prevalence, influence, or truth.

Regenerate with the existing export command, then run `scripts/pages_bundle.py pack` again. The new bundle and SHA256 replace the prior local bundle; deploy them as a new release to update GitHub Pages.

## Optional manipulation-landscape preview

A separate preview reuses the published coordinates of 114,876 model-flagged posts, with weekly, platform and cluster filters. The current WizMap viewer remains unchanged. See [method, observed data checks and commands](docs/MANIPULATION_LANDSCAPE.md).
