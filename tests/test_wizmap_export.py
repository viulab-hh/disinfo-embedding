import csv
import json
import pytest
from disinfo_wizmap import load_points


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
