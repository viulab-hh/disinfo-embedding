# Dataset transition: EUvsDisinfo → MisinfoTeleGraph annotation subset

## Reactivated EUvsDisinfo view on 2026-12-21

The active `outputs/wizmap/` viewer has been switched back to the
`outputs/baseline/euvsdisinfo_xy.csv` fixed reference layout. The export
contains all 14,497 EUvsDisinfo cases and annual slices for 2015–2022.

The switch changes only the active viewer copy. The MisinfoTeleGraph baseline
and viewer remain under `outputs/misinfotelegraph/` as a separate layout and
must not be mixed with EUvsDisinfo coordinates.

## Completed on 2026-12-17

The active dataset is the 906-row `data/verdict_annotations.csv` from MisinfoTeleGraph, explicitly selected by the researcher. It is not the complete Telegram graph. The source Git tree has no graph release; the upstream Telegram archive is roughly 70.7 GB compressed and reconstructing the graph requires additional processing and APIs. That work was not performed.

Repository: https://github.com/kalkbrennerei/MisinfoTeleGraph
Pinned revision: `ff1cb9ff62b2cccd2f71e096f7c76bad035d4e82`
Raw CSV SHA256: `162dbb4a216fde7b049a395acdf2840fa2e58a510babd29f39022ffb49c177f5`
Local original: `data/raw/misinfotelegraph/verdict_annotations.csv`

The original fields `verdict`, `claim`, `date`, `source`, `reviewer`, `language`, `raw_verdict`, and `raw_verdict_en` are preserved as strings. Only claim text is embedded. The viewer title aliases claim; Disinformation is an empty compatibility field, not an assertion that every record is false. Links identify the source dataset file; the source does not contain individual review URLs. Reviewers are fact-check publishers, distinct from claim sources.

The local model is `sentence-transformers/paraphrase-multilingual-mpnet-base-v2` at revision `4328cf26390c98c5e3c738b4460a05b95f4911f5`. Its independent 906-case UMAP layout is fixed for all within-dataset filters and not aligned to the archived EUvsDisinfo layout. No translation or paid external text API was used.

Original-field preservation, finite/unit-normalized vectors, ID/coordinate alignment, saved UMAP alignment, PNG integrity, yearly counts, and viewer point alignment were validated. Three records are tokenizer-truncated. 135 undated records remain in the all-years map, excluded from annual slices. Empty intervening years are represented explicitly. The source date semantics and early dates require further domain review; they are not labelled Telegram timestamps.

## Archive and superseded request

`outputs/archives/euvsdisinfo-2026-12-17/` contains the verified 51-file, 251.3 MB snapshot of the original CSV, baseline, viewer, Pages bundle and tracked source. Per-file SHA256 hashes are in its manifest. Shared model weights are retained separately. The archive has not been overwritten.

MENFA was investigated but not downloaded: its Proton Drive link requires a password unavailable to the researcher. The researcher replaced that request with MisinfoTeleGraph and selected the included 906-claim subset. No MENFA import is pending.

## Outputs

- `outputs/misinfotelegraph/smoke/`: first 50 source records, separate smoke projection.
- `outputs/misinfotelegraph/baseline/`: full embeddings, projection, coordinate CSV and method/audit metadata.
- `outputs/misinfotelegraph/wizmap/`: dataset-specific export.
- `outputs/misinfotelegraph/validation.json`: checks and year counts.
- `outputs/wizmap/`: active viewer copy.
- `outputs/wizmap-pages.zip` and `.sha256`: updated local deployment bundle, not published.

Dataset attribution now identifies the MisinfoTeleGraph annotation subset; the EUvsDisinfo CC BY notice is not reused. The repository MIT notice is retained, with a note that no separate license for third-party claim texts is stated. Exploratory keyword labels are not narratives, and projected density is not reach, truth, influence or societal prevalence.
