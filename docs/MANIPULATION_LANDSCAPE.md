# Exploratory manipulation landscape

This separate preview reuses the published `umap_2d` coordinates of 114,876 model-flagged social-media posts. It does not recompute embeddings or UMAP, and does not replace `outputs/wizmap/` or its Pages bundle. No publication was performed.

Source: https://huggingface.co/datasets/SinclairSchneider/tweets_about_german_politicians_jan_feb_2025_reddit_telegram_classified_embed_reduced_clustered
Revision: `26198ce30b1c580310b70d5091e83e8152fa477c`
Attribution: Sinclair Schneider, Florian Steuber and Gabi Dreo Rodosek (2026), *LLM-based Detection of Manipulative Political Narratives*, https://arxiv.org/abs/2605.14354 . The dataset card lists MIT.

## Reproduce

```bash
.venv/bin/python -m pip install -r requirements-manipulation.txt
.venv/bin/python scripts/download_manipulation.py
.venv/bin/python manipulation_landscape.py data/raw/manipulation --out outputs/manipulation
.venv/bin/python -m http.server 8001 --bind 127.0.0.1 --directory outputs/manipulation
```

Open http://127.0.0.1:8001 . Select an observed ISO week, platform, cluster or text query; click points for source text, links and the source model's annotation. Hover headings are bold. Missing titles use platform/politician/date metadata rather than invented narrative titles. The canvas supports zoom and pan. This is a separate lightweight canvas preview, not the WizMap release bundle.

The downloader uses HTTP byte ranges to extract all source columns except `embeddings`; the 4096-dimensional vectors are not required for this view and remain upstream. The original 2D and 5D coordinates, metadata, classifications and all cluster assignments are retained in Parquet; hashes and upstream shard identifiers are recorded. The card describes Qwen3-Embedding-8B with a manipulation-oriented instruction. The published layout is a distinct reference, unrelated to EUvsDisinfo coordinates. Raw extracts and generated outputs remain outside Git.

## Observed data checks

- Platforms: {"twitter": 88112, "reddit": 9624, "telegram": 17140}.
- All 114,876 rows have `contains_narrative=true`; this is an already filtered sample, with no negative comparison group.
- `min_cluster_size_400`: 41 clusters and 34,151 outlier rows (`-1`), all retained.
- UTC timestamp range: 2024-07-17T09:50:47+00:00 to 2025-06-07T15:46:32+00:00; 1,900 dated rows outside January–February 2025 and 119 undated rows. These are retained explicitly. The slider lists observed weeks, not a continuous sequence of equally spaced dates.
- 5,673 repeated platform/ID pairs and 9,839 repeated-text excess rows. Platform/ID repetition is not sufficient to establish duplication (IDs may be channel-local); all records are retained.
- Each 2D coordinate was checked for finite values and retained unchanged.

## Meaning of the landscape

Post counts binned on a fixed 128x128 reference grid and smoothed with a separable Gaussian sigma=2 cells, radius=6 cells, zero boundary padding. All views share the all-post maximum scale. All source rows retained; repeated platform/ID pairs are not necessarily duplicate messages because IDs may be channel-local. UMAP density is not semantic-space density, reach or prevalence.

Blue shows all-post context at reduced opacity; purple shows selected counts on the same scale. The surface has ten intensity bands. Filtering cannot change positions or rescale selected counts to their own maximum. Clusters and classifier annotations are source-model outputs, not established narratives or evidence of intent, coordination, foreign involvement or factual falsity. Politician metadata identifies a discussed person, not a responsible actor. No new corpus text was sent to a model API.

This first prototype has offline adapter and client-logic checks. Browser automation was unavailable, so rendered appearance has not been visually verified. Projection sensitivity, annotation validity and duplicate semantics remain open research checks.
