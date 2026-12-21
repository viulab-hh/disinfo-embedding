"""Build a separate landscape from MisinfoTeleGraph's verdict annotation subset."""
import argparse
from collections import Counter
from datetime import datetime
import hashlib
import json
from pathlib import Path
import pandas as pd

REVISION = 'ff1cb9ff62b2cccd2f71e096f7c76bad035d4e82'
SOURCE_URL = f'https://github.com/kalkbrennerei/MisinfoTeleGraph/blob/{REVISION}/data/verdict_annotations.csv'
MODEL = 'sentence-transformers/paraphrase-multilingual-mpnet-base-v2'
MODEL_REVISION = '4328cf26390c98c5e3c738b4460a05b95f4911f5'
NAME = 'MisinfoTeleGraph | annotated claims subset'


def prepare(source, limit=None):
    df = pd.read_csv(source, dtype=str, keep_default_na=False)
    required = {'claim', 'date', 'verdict', 'source', 'reviewer', 'language', 'raw_verdict', 'raw_verdict_en'}
    if not required.issubset(df.columns):
        raise ValueError(f'Missing columns: {sorted(required-set(df.columns))}')
    if any(c in df for c in ('Title', 'Disinformation', 'Date', 'Links')):
        raise ValueError('Input contains reserved viewer columns')
    if limit is not None:
        df = df.iloc[:limit].copy()
    if df['claim'].str.strip().eq('').any():
        raise ValueError('Missing claim text')
    # The source supplies no separate title or per-claim fact-check URL.
    df['Title'] = df['claim']
    df['Disinformation'] = ''
    df['Date'] = [datetime.fromisoformat(d.replace('Z', '+00:00')).strftime('%d.%m.%Y') if d else '' for d in df['date']]
    df['Links'] = SOURCE_URL
    df['provenance_note'] = 'Source URL points to the dataset file, not an individual fact-check. Title displays the original claim. reviewer identifies a fact-check publisher.'
    return df


def main():
    from respirAR_embeddings import run
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('csv', type=Path)
    parser.add_argument('--out', type=Path, default=Path('outputs/misinfotelegraph/baseline'))
    parser.add_argument('--limit', type=int)
    args = parser.parse_args()
    df = prepare(args.csv, args.limit)
    args.out.mkdir(parents=True, exist_ok=True)
    adapted = args.out / 'input.csv'
    df.to_csv(adapted, index=False)
    audit = {'dataset': NAME, 'source_url': SOURCE_URL, 'repository_revision': REVISION,
             'raw_sha256': hashlib.sha256(args.csv.read_bytes()).hexdigest(),
             'rows': len(df), 'language_counts': dict(Counter(df.language)),
             'verdict_counts': dict(Counter(df.verdict)), 'missing_dates': int(df.Date.eq('').sum()),
             'duplicate_claim_excess': len(df)-df.claim.nunique(),
             'scope': 'Annotation subset only; no Telegram messages, channels, edges or full graph',
             'date_meaning': 'Source annotation date field; not a verified Telegram posting date',
             'encoded_text': 'Original claim only (Title alias); no verdict/rebuttal or translation',
             'layout_strategy': 'New reference fitted to this subset with a multilingual model. Not coordinate-comparable with EUvsDisinfo. Fixed for within-dataset year comparisons.'}
    (args.out/'input_audit.json').write_text(json.dumps(audit, indent=2))
    run(adapted, args.out, MODEL, dataset_name=NAME, source_doi=None, output_name='claims_xy.csv', model_revision=MODEL_REVISION)
    path=args.out/'method.json';meta=json.loads(path.read_text());meta['dataset_provenance']=audit
    path.write_text(json.dumps(meta,indent=2))


if __name__ == '__main__':
    main()
