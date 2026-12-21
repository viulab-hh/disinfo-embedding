import csv
import json
import pytest
from disinfo_wizmap import export, load_points


def test_fixed_coordinates_and_claim_only_summary(tmp_path):
    path = tmp_path / 'synthetic.csv'
    fields = ['case_id', 'X', 'Y', 'Title', 'Disinformation', 'Links', 'Information']
    rows = [dict(zip(fields, [str(i), str(i / 10), str(-i), 'Synthetic title', 'Synthetic claim', '/report/example', 'Rebuttal excluded from summary'])) for i in range(1, 6)]
    rows.append(dict(zip(fields, ['6', '', '', '', '', '/report/empty', ''])))
    with path.open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    xs, ys, contents, omitted = load_points(path)
    assert xs == [i / 10 for i in range(1, 6)]
    assert ys == [-i for i in range(1, 6)]
    assert omitted == ['6']
    point = json.loads(contents[0])
    assert point['text'] == 'Synthetic title\nSynthetic claim'
    assert all(point[key] == value for key, value in rows[0].items())
    assert point['Source URL'] == 'https://euvsdisinfo.eu/report/example'
    rows[0]['X'] = 'nan'
    with path.open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    with pytest.raises(ValueError, match='Nonfinite'):
        load_points(path)


def test_export_generates_linked_three_dimensional_terrain(tmp_path):
    source = tmp_path / 'synthetic.csv'
    fields = ['case_id', 'X', 'Y', 'Title', 'Disinformation', 'Links', 'Date']
    rows = [
        [str(i), str(i % 3), str(i // 3), f'Synthetic title {i}', f'Synthetic claim {i}',
         f'/report/{i}', f'0{i + 1}.01.2015']
        for i in range(5)
    ]
    with source.open('w', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(fields)
        writer.writerows(rows)

    output = tmp_path / 'wizmap'
    export(source, output, grid_size=4, dataset_name='Synthetic cases')

    page = (output / 'index.html').read_text(encoding='utf-8')
    terrain = (output / 'terrain3d.html').read_text(encoding='utf-8')
    assert 'href="terrain3d.html"' in page
    assert 'three@0.180.0' in terrain
    assert 'grid.timeGrids' in terrain
    assert 'export.json' in terrain
