"""Synthetic offline checks for the imported reference-layout adapter."""
import importlib.util
import math
from pathlib import Path
import pytest
spec=importlib.util.spec_from_file_location('manipulation_landscape',Path(__file__).resolve().parents[1]/'manipulation_landscape.py')
# Also allow checking the staged implementation before copying into the project.
if not Path(spec.origin).exists(): spec=importlib.util.spec_from_file_location('manipulation_landscape','/private/tmp/build_manipulation.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
def test_fixed_coordinates_and_utc_iso_week():
    row={'umap_2d':[2.25,-3.5],'date':1735689600000,'text':'Synthetic example <script>', 'source':'synthetic','id':'1234567890123456789','min_cluster_size_400':-1,'contains_narrative':True}
    points,counts=m.prepare([row,row.copy()])
    assert (points[0]['x'],points[0]['y'])==(2.25,-3.5)
    assert points[0]['week']=='2025-W01'
    assert points[0]['id']==row['id']
    assert points[0]['text']==row['text']
    assert points[0]['cluster']==-1
    assert counts=={'2025-W01':2} # Duplicate observations are explicitly retained.
    row['date']=None
    assert m.prepare([row])[0][0]['week']=='Undated'
def test_invalid_coordinates_rejected():
    with pytest.raises(ValueError,match='coordinate'):
        m.prepare([{'umap_2d':[math.nan,0]}])
