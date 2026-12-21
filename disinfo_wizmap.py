"""Export the fixed baseline coordinates to a local WizMap visualization."""
import argparse
import base64
import re
import csv
import hashlib
import html
import json
import math
from importlib.metadata import version
from pathlib import Path
from urllib.parse import urljoin
from wizmap_years import add_year_slices, enable_year_slider


def load_points(path):
    """Keep source fields intact; summarize only the encoded claim/title text."""
    with Path(path).open(encoding='utf-8-sig', newline='') as stream:
        reader = csv.DictReader(stream)
        required = {'case_id', 'X', 'Y', 'Title', 'Disinformation', 'Links'}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError(f'Missing columns: {sorted(required - set(reader.fieldnames or []))}')
        rows = list(reader)
    xs, ys, contents, omitted = [], [], [], []
    for row in rows:
        if not row['X'] and not row['Y']:
            omitted.append(row['case_id'])
            continue
        x, y = float(row['X']), float(row['Y'])
        if not (math.isfinite(x) and math.isfinite(y)):
            raise ValueError(f'Nonfinite coordinates for case {row["case_id"]}')
        content = dict(row)
        content['text'] = (row['Title'].strip() + '\n' + row['Disinformation'].strip()).strip()
        content['Source URL'] = urljoin('https://euvsdisinfo.eu/', row['Links'])
        xs.append(x)
        ys.append(y)
        contents.append(json.dumps(content, ensure_ascii=False))
    if len(xs) < 5:
        raise ValueError('At least five projected cases are required.')
    return xs, ys, contents, omitted



def format_tooltip_titles(viewer):
    """Adapt the pinned WizMap bundle without changing searchable case text."""
    pattern = r"(<script defer src='data:text/javascript;base64,)([^']+)('></script>)"
    match = re.search(pattern, viewer)
    if match is None:
        raise ValueError('WizMap bundled script was not found')
    script = base64.b64decode(match[2]).decode('utf-8')
    old = 'k=w[Y];let H=null,q=""'
    new = 'k=(()=>{const esc=v=>String(v??"").replaceAll("&","&amp;").replaceAll("<","&lt;").replaceAll(">","&gt;");return w.Title?"<strong style=\\"display:block;margin-bottom:6px\\">"+esc(w.Title)+"</strong>"+esc(w.Disinformation??w[Y]):esc(w[Y])})();let H=null,q=""'
    if script.count(old) != 1:
        raise ValueError('Unexpected WizMap tooltip code; check pinned version')
    script = script.replace(old, new, 1)
    encoded = base64.b64encode(script.encode('utf-8')).decode('ascii')
    return viewer[:match.start(2)] + encoded + viewer[match.end(2):]


def export(source, out, grid_size=200, *, dataset_name='EUvsDisinfo documented cases',
           notice_dir=None, allow_missing_dates=False, multilingual=False):
    import wizmap
    from wizmap.wizmap import _make_html
    xs, ys, contents, omitted = load_points(source)
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    config = {'textKey': 'text', 'groupLabels': None, 'imageKey': None,
              'imageURLPrefix': None, 'largeImageKey': None,
              'largeImageURLPrefix': None, 'linkFieldKeys': ['Source URL']}
    grid = wizmap.generate_grid_dict(
        xs, ys, contents, embedding_name=f'disinfo-embedding | {dataset_name}',
        grid_size=grid_size, max_sample=len(xs), random_seed=42,
        json_point_content_config=config, stop_words=None if multilingual else "english")
    years, temporal = add_year_slices(grid, xs, ys, contents, allow_missing_dates=allow_missing_dates)
    data = wizmap.generate_data_list(xs, ys, contents, times=years)
    wizmap.save_json_files(data, grid, output_dir=str(out))
    # Pinned WizMap 0.1.7 bundles its browser app through this notebook helper.
    viewer = format_tooltip_titles(html.unescape(_make_html('./data.ndjson', './grid.json')))
    viewer = enable_year_slider(viewer)
    # Blob workers need absolute fetch URLs; resolve before WizMap receives them.
    resolver = "<script>document.addEventListener('wizmapData', function(e) { e.dataURL = new URL(e.dataURL, document.baseURI).href; e.gridURL = new URL(e.gridURL, document.baseURI).href; }, true);</script>"
    viewer = viewer.replace('<head>', '<head>' + resolver, 1)
    (out / 'viewer.html').write_text(viewer, encoding='utf-8')
    (out / 'index.html').write_text('''<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>disinfo-embedding — WizMap</title>
<style>body{margin:0;font:14px system-ui;color:#172c3c;background:#f6f8fa;height:100vh;display:flex;flex-direction:column}header{padding:10px 18px;border-bottom:1px solid #ccd5de}h1{font-size:18px;margin:0 0 4px}p{margin:3px 0}iframe{flex:1;width:100%;border:0;min-height:0}a{color:#165b9b}</style>
<header><h1>disinfo-embedding · EUvsDisinfo documented cases</h1>
<p>Year contours show within-year normalized case density using a common bandwidth and scale. The background, keyword labels and search cover all years. Labels are not validated narratives; UMAP can distort density. Counts reflect documented cases, not reach or prevalence.</p>
<p><a href="terrain3d.html">Open the 3D density landscape</a> · <a href="export.json">Method and provenance</a> · <a href="https://github.com/poloclub/wizmap">WizMap</a></p>
<p>Data: <a href="https://doi.org/10.17632/yhdtkszvgp.3">Barbaro &amp; Skumanich (2023), EUvsDisinfo dataset v3</a> · <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a> · <a href="NOTICE.txt">Attribution and changes</a> · <a href="WIZMAP-LICENSE.txt">WizMap MIT license</a></p></header>
<iframe src="viewer.html" title="Interactive WizMap embedding visualization"></iframe></html>''', encoding='utf-8')
    if dataset_name != 'EUvsDisinfo documented cases':
        page = (out / 'index.html').read_text()
        page = page.replace('EUvsDisinfo documented cases', html.escape(dataset_name))
        page = re.sub(r'<p>Data:.*?</p>', '<p>Data: <a href="https://github.com/kalkbrennerei/MisinfoTeleGraph">MisinfoTeleGraph annotation subset</a> · <a href="NOTICE.txt">Scope, attribution and changes</a> · <a href="WIZMAP-LICENSE.txt">WizMap license</a></p>', page)
        page = page.replace('</header>', '<p>Annotation subset only; no Telegram graph. Undated claims appear in the all-years map only. Source links point to the dataset file.</p></header>')
        (out / 'index.html').write_text(page)
    terrain_viewer = Path(__file__).parent / 'assets' / 'terrain3d.html'
    (out / 'terrain3d.html').write_text(terrain_viewer.read_text(encoding='utf-8'), encoding='utf-8')
    metadata = {'dataset_name': dataset_name, 'source': str(source), 'source_sha256': hashlib.sha256(Path(source).read_bytes()).hexdigest(),
                'points': len(xs), 'omitted_without_coordinates': omitted, 'wizmap_version': version('wizmap'),
                'coordinates': 'Unchanged baseline X/Y; no embedding or projection refit',
                'summary_fields': ['Title', 'Disinformation'], 'keyword_stop_words': None if multilingual else 'english', 'original_fields': 'Preserved in each JSON point',
                'temporal': temporal,
                'labels': 'Automated unigram TF-IDF summaries of spatial tiles; not validated narratives',
                'contours': {'measure': 'Normalized Gaussian KDE in projected coordinates',
                             'grid_size': grid_size, 'sample_size': len(xs), 'random_seed': 42,
                             'bandwidth': len(xs) ** (-1 / 6),
                             'limitations': 'UMAP distorts density. Annual comparisons use common grid/bandwidth/thresholds; projection sensitivity remains unvalidated.'}}
    (out / 'export.json').write_text(json.dumps(metadata, indent=2), encoding='utf-8')
    for name in ('NOTICE.txt', 'WIZMAP-LICENSE.txt'):
        (out / name).write_bytes(((Path(notice_dir) if notice_dir else Path(__file__).parent / 'assets' / 'wizmap') / name).read_bytes())
    print(f'Exported {len(xs)} cases to {out}. Serve this directory with python -m http.server --bind 127.0.0.1 8000.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('csv', type=Path)
    parser.add_argument('--out', type=Path, default=Path('outputs/wizmap'))
    parser.add_argument('--grid-size', type=int, default=200)
    parser.add_argument('--dataset-name', default='EUvsDisinfo documented cases')
    parser.add_argument('--notice-dir', type=Path)
    parser.add_argument('--allow-missing-dates', action='store_true')
    parser.add_argument('--multilingual', action='store_true')
    args = parser.parse_args()
    if args.grid_size < 2:
        parser.error('--grid-size must be at least 2')
    export(args.csv, args.out, args.grid_size, dataset_name=args.dataset_name, notice_dir=args.notice_dir, allow_missing_dates=args.allow_missing_dates, multilingual=args.multilingual)
