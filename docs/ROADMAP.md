# Research roadmap

## M0 — Data and baseline validation (next)
- Verify exact dataset version, schema, language, date format, missing values, duplicated URLs and texts, outlet/country field semantics.
- Run baseline on a small real subset first, then all cases. Preserve original file hash and record environment/model revision.
- Check coordinate alignment, finite results, truncation, and neighbor preservation. Save actual run metadata; do not report expected row counts as observed counts.

## M1 — Narrative extraction
- Compare embeddings and projections (UMAP vs PCA/MDS or another scalable method); assess neighborhood fidelity and seed sensitivity.
- Cluster in the high-dimensional semantic space (e.g. HDBSCAN), not only the 2D map. Distinguish claims, recurring narratives, and narrative families.
- Use representative cases and optionally a language model to propose names; retain noise/unassigned cases and human review status. Keep case-to-narrative mapping separate. Validate labels against domain experts or an appropriate reference taxonomy.

## M2 — Breathing landscape
- Generate a fixed reference X/Y grid and explicit-bandwidth KDE per time window. Compare counts and normalized densities; use common grid, bandwidth, and vertical scale to support comparisons. UMAP density may not preserve high-dimensional density; report this limitation and evaluate alternatives.
- Export grid metadata, time slices and surfaces for QGIS/Unity/other visualization targets. X/Y are abstract units, not geographic CRS.
- Add source filters and distinct-outlet measures; parse multi-valued fields after checking their structure. Compare source-specific landscapes without moving the base coordinate system.

## M3 — Interactive exploration
- Begin with 2D semantic map plus time slider, source filters, evidence links and fact-check context.
- Add 2.5D terrain and animation with consistent reference layout; distinguish documented frequency from reach or credibility.
- Later evaluate AR/MR/VR in an immersive analytics setting. Compare 2D, desktop 3D and immersive views using task accuracy, spatial memory, temporal comprehension, and possible misleading interpretations.

No empirical narrative clusters, landscapes or user-study results are included in this initial repository.
