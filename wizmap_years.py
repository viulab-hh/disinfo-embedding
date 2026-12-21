"""Annual WizMap slices using the existing reference layout and shared KDE settings."""
import base64
from collections import Counter
from datetime import datetime
import json
import re


def add_year_slices(grid, xs, ys, contents, allow_missing_dates=False):
    import numpy as np
    from sklearn.neighbors import KernelDensity
    years = []
    for content in contents:
        row = json.loads(content)
        if allow_missing_dates and not row.get('Date', '').strip():
            years.append('')
            continue
        try:
            years.append(str(datetime.strptime(row['Date'], '%d.%m.%Y').year))
        except (KeyError, ValueError) as error:
            raise ValueError(f'Invalid Date for case {row.get("case_id")}') from error
    dated_years = [year for year in years if year]
    if not dated_years:
        raise ValueError('No valid dates for year slices')
    counts = Counter(dated_years)
    all_years = [str(y) for y in range(int(min(dated_years)), int(max(dated_years)) + 1)]
    size = len(grid['grid'])
    gx, gy = np.meshgrid(np.linspace(*grid['xRange'], size), np.linspace(*grid['yRange'], size))
    positions = np.column_stack((gx.ravel(), gy.ravel()))
    points = np.column_stack((xs, ys))
    bandwidth = len(xs) ** (-1 / 6)
    grid['timeGrids'] = {}
    grid['timeCounter'] = {year: counts[year] for year in all_years}
    grid['timeFormat'] = '%Y'
    for year in all_years:
        selected = np.array(years) == year
        if selected.any():
            kde = KernelDensity(kernel='gaussian', bandwidth=bandwidth).fit(points[selected])
            density = np.exp(kde.score_samples(positions)).reshape(size, size)
        else:
            density = np.zeros((size, size))
        grid['timeGrids'][year] = density.round(6).tolist()
    grid['timeDensityMax'] = max(float(np.max(values)) for values in grid['timeGrids'].values())
    return years, {'date_field': 'Date', 'date_format': '%d.%m.%Y', 'years': all_years,
                   'case_counts': grid['timeCounter'], 'undated_cases': years.count(''),
                   'undated_policy': 'Included in all-years map, excluded from annual slices', 'bandwidth': bandwidth,
                   'measure': 'Within-year normalized case density in fixed projected coordinates',
                   'comparison': 'Common grid, bandwidth and contour thresholds across all years',
                   'context': 'All-years contours, keyword labels and search remain corpus-wide'}


def enable_year_slider(viewer):
    """Adapt pinned WizMap 0.1.7 year parsing, discrete steps and contour scale."""
    match = re.search(r"<script defer src='data:text/javascript;base64,([^']+)'", viewer)
    if match is None:
        raise ValueError('WizMap script not found')
    script = base64.b64decode(match[1]).decode()
    patches = {
        '.embedding-svg .contour-group-time{transition:opacity, 300ms ease-in-out;opacity:0.5}': '.embedding-svg .contour-group-time{transition:opacity, 300ms ease-in-out;opacity:1}',
        'Z=new Date(h+"T00:00:00.000Z")': 'Z=new Date((h.length===4?h+"-01-01":h)+"T00:00:00.000Z")',
        'const u=this.timeScale.invert(t*ce.layout.timeSliderWidth);': 'const years=Object.keys(this.gridData.timeCounter).sort(),year=years[Math.round(t*(years.length-1))],u=new Date(year+"-01-01T00:00:00.000Z");',
        'for(const h of e)for(const Z of h)i.push(Z);const l=ce.layout.contourLevels,n=[],d=Math.min(...i),o=(Math.max(...i)-d)/l;': 'for(const h of e)for(const Z of h)i.push(Z);const l=ce.layout.contourLevels,n=[],d=0,o=this.gridData.timeDensityMax/l;',
        'this.timeInspectMode&&this.playPauseClickHandler(!0)': 'this.timeInspectMode&&this.moveTimeSliderThumb(0)',
    }
    for old, new in patches.items():
        if script.count(old) != 1:
            raise ValueError(f'Unexpected WizMap version: {old}')
        script = script.replace(old, new, 1)
    encoded = base64.b64encode(script.encode()).decode()
    return viewer[:match.start(1)] + encoded + viewer[match.end(1):]
