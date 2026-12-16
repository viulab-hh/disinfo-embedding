# disinfo-embedding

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

The local export contains `data.ndjson`, `grid.json`, bundled `viewer.html`, an explanatory `index.html`, and `export.json` with parameters and input hash. WizMap 0.1.7 is pinned because its bundled notebook HTML helper is used to serve the browser app locally.

WizMap labels are automated unigram TF-IDF summaries of spatial tiles, not validated narratives. Contours use a normalized Gaussian KDE on the existing projected coordinates, a 200-by-200 grid, all projected cases, seed 42, and WizMap's bandwidth formula `n ** (-1/6)`. These exploratory contours are not the roadmap's controlled temporal density analysis: UMAP can distort density, and documented case density is not reach or societal prevalence.
