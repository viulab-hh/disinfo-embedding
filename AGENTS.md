# Codex project instructions

## Purpose
respirAR explores dynamic information landscapes as an epistemic and cartographic metaphor. This repository implements the first application: disinformation landscapes derived from EUvsDisinfo. Read README.md and docs/ROADMAP.md before major changes.

## Scientific invariants
- Cases, claims, narratives and meta-narratives are different entities. Do not label unvalidated text clusters as established narratives.
- Encode the documented claim/title, not the fact-check rebuttal. Always preserve links and provenance. Retain all original attributes.
- X/Y express projected semantic similarity, not geography, and are not globally metric. Establish a shared reference layout and hold coordinates fixed for temporal/source comparisons. New datasets or model versions need an explicit reference-layout strategy.
- Height should measure a clearly defined quantity: documented case density/count, normalized share, or distinct outlets. Do not equate it with reach, truth, influence, or actual societal prevalence. UMAP can distort density; compare projection options and report sensitivity.
- An outlet is a documented publisher, not necessarily a narrative originator. Discussed countries need not be target countries. Distinguish duplicate cases and multiple outlets.
- Distinguish observations from hypothetical data. Never invent empirical results or imply that a synthetic demo has been generated from EUvsDisinfo.

## Engineering conventions
- Python 3.11 preferred. Use the script as the current implementation; the Colab notebook is a preserved snapshot. Keep command-line runs reproducible and add explicit parameters/metadata when changing methodology.
- Keep raw data immutable, large data/models and generated outputs outside Git. Do not commit keys or credentials. Do not send corpus data to paid external APIs without explicit approval; the baseline encoder runs locally.
- Make small, testable changes. Add offline tests using clearly synthetic inputs; run `python -m pytest -q`. Report any tests not executed. Keep full model runs separate from offline unit tests.
- Use English identifiers and documentation; communicate with the researcher in German when appropriate. Keep technical decisions and limitations documented.

## Next task
Verify real CSV schema and language, install the environment, run baseline end to end, inspect row counts, missing values and truncation, and validate output files. Do not assume the previous full embedding run succeeded. Then implement density and temporal slices following the roadmap.
