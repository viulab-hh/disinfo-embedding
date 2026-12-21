"""EUvsDisinfo semantic map. Input: original CSV (Barbaro & Skumanich 2023).
Install: pip install pandas numpy sentence-transformers umap-learn matplotlib joblib
Run: python respirAR_embeddings.py path/to/euvsdisinfo_all_texts_rename.csv
"""
import argparse
import hashlib
import json
from pathlib import Path
from importlib.metadata import version
import numpy as np
import pandas as pd

MODEL = 'BAAI/bge-base-en-v1.5'

def read_input(path):
    df = pd.read_csv(path, encoding='utf-8-sig', sep=None, engine='python', dtype=str, keep_default_na=False)
    df.columns = df.columns.str.strip()
    lookup = {str(c).casefold(): c for c in df.columns}
    for key in ('title', 'disinformation'):
        if key not in lookup:
            raise ValueError(f'Missing column {key}; found {list(df.columns)}')
    title = df[lookup['title']].fillna('').astype(str).str.strip()
    summary = df[lookup['disinformation']].fillna('').astype(str).str.strip()
    texts = (title + '\n' + summary).str.strip()
    return df, texts

def run(path, out, model_name=MODEL, batch_size=32, *, dataset_name='EUvsDisinfo',
        source_doi='10.17632/yhdtkszvgp.3 (verify input version)', output_name='euvsdisinfo_xy.csv', model_revision=None):
    from sentence_transformers import SentenceTransformer
    from umap import UMAP
    from sklearn.manifold import trustworthiness
    import matplotlib.pyplot as plt
    import joblib
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    df, texts = read_input(path)
    valid = texts.ne('').to_numpy()
    if valid.sum() < 5:
        raise ValueError('At least five nonempty cases required.')
    if any(c in df.columns for c in ('case_id', 'X', 'Y', 'embedding_truncated')):
        raise ValueError('Input already contains generated columns.')
    df.insert(0, 'case_id', np.arange(1, len(df)+1))
    model = SentenceTransformer(model_name, revision=model_revision)
    items = texts[valid].tolist()
    # Record inputs exceeding the model context window. No silent omissions.
    lengths = [len(model.tokenizer(t, truncation=False, verbose=False)['input_ids']) for t in items]
    truncated = np.asarray(lengths) > model.max_seq_length
    E = model.encode(items, batch_size=batch_size, normalize_embeddings=True,
                     convert_to_numpy=True, show_progress_bar=True)
    if not np.isfinite(E).all():
        raise ValueError('Nonfinite embeddings.')
    reducer = UMAP(n_components=2, n_neighbors=min(30, len(E)-1),
                   min_dist=0.1, metric='cosine', random_state=42, n_jobs=1,
                   init='random' if len(E) < 10 else 'spectral')
    xy = reducer.fit_transform(E)
    if not np.isfinite(xy).all():
        raise ValueError('Nonfinite coordinates.')
    df['X'] = np.nan
    df['Y'] = np.nan
    df.loc[valid, ['X','Y']] = xy
    df['embedding_truncated'] = pd.Series(pd.NA, index=df.index, dtype='boolean')
    df.loc[valid, 'embedding_truncated'] = truncated
    df.to_csv(out/output_name, index=False, encoding='utf-8-sig')
    np.savez_compressed(out/'embeddings.npz', case_id=df.loc[valid,'case_id'].to_numpy(), embeddings=E)
    joblib.dump(reducer, out/'umap.joblib')
    rng = np.random.default_rng(42)
    s = rng.choice(len(E), min(2000,len(E)), replace=False)
    k = min(15, (len(s)-1)//2)
    config = {'source': str(path), 'source_sha256': hashlib.sha256(Path(path).read_bytes()).hexdigest(),
              'source_doi': source_doi, 'dataset_name': dataset_name, 'model': model_name,
              'model_revision': model_revision or getattr(model[0].auto_model.config, '_commit_hash', None),
              'embedding_dimensions': int(E.shape[1]), 'max_sequence_length': model.max_seq_length,
              'input_fields': ['Title','Disinformation'], 'cases': len(df), 'embedded_cases': int(valid.sum()),
              'truncated_cases': int(truncated.sum()), 'umap': {'n_neighbors': min(30,len(E)-1),
              'min_dist': 0.1, 'metric': 'cosine', 'random_state': 42},
              'trustworthiness_sample': float(trustworthiness(E[s], xy[s], n_neighbors=k, metric='cosine')),
              'trustworthiness_sample_size': len(s), 'trustworthiness_k': k,
              'packages': {p: version(p) for p in ['pandas','numpy','sentence-transformers','umap-learn','scikit-learn','torch']}}
    (out/'method.json').write_text(json.dumps(config, indent=2), encoding='utf-8')
    fig, ax = plt.subplots(figsize=(9,8))
    ax.scatter(xy[:,0],xy[:,1],s=4,alpha=.28,linewidths=0)
    ax.set(title=f'{dataset_name} | semantic map', xlabel='UMAP X', ylabel='UMAP Y', aspect='equal')
    fig.tight_layout()
    fig.savefig(out/'semantic_map.png',dpi=200)
    plt.close(fig)
    print(json.dumps(config, indent=2))
    return df

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('csv', type=Path)
    parser.add_argument('--out', default='respirAR_output')
    parser.add_argument('--model', default=MODEL)
    parser.add_argument('--batch-size', type=int, default=32)
    args = parser.parse_args()
    run(args.csv, args.out, args.model, args.batch_size)
