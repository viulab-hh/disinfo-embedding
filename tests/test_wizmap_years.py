import json
import numpy as np
import pytest
from sklearn.neighbors import KernelDensity
from wizmap_years import add_year_slices


def test_year_counts_shared_bandwidth_and_empty_year():
    xs, ys = [0., 1., 2., 3., 4.], [1., 2., 1., 2., 1.]
    dates = ['01.01.2015', '31.12.2015', '01.01.2017', '31.12.2017', '01.06.2017']
    contents = [json.dumps({'Date': date, 'case_id': i}) for i, date in enumerate(dates)]
    grid = {'grid': [[0]*3 for _ in range(3)], 'xRange': [0, 4], 'yRange': [0, 4]}
    years, metadata = add_year_slices(grid, xs, ys, contents)
    assert years == ['2015', '2015', '2017', '2017', '2017']
    assert grid['timeCounter'] == {'2015': 2, '2016': 0, '2017': 3}
    assert np.count_nonzero(grid['timeGrids']['2016']) == 0
    gx, gy = np.meshgrid([0, 2, 4], [0, 2, 4])
    kde = KernelDensity(bandwidth=5**(-1/6)).fit(np.column_stack((xs[:2], ys[:2])))
    expected = np.exp(kde.score_samples(np.column_stack((gx.ravel(), gy.ravel())))).reshape(3, 3)
    assert np.allclose(grid['timeGrids']['2015'], expected, atol=1e-6)
    assert metadata['bandwidth'] == 5**(-1/6)
    assert grid['timeDensityMax'] == max(np.max(v) for v in grid['timeGrids'].values())
    contents[0] = json.dumps({'case_id': 0, 'Date': '31.02.2015'})
    with pytest.raises(ValueError, match='Invalid Date'):
        add_year_slices(grid, xs, ys, contents)
