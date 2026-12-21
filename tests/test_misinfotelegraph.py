import json
import pandas as pd
from misinfotelegraph import prepare, SOURCE_URL
from wizmap_years import add_year_slices


def test_original_attributes_claim_only_and_missing_date(tmp_path):
    p=tmp_path/'synthetic.csv'
    row={'claim':'Synthetic claim', 'date':'2020-03-01T00:00:00Z', 'verdict':'other', 'source':'001', 'reviewer':'example.org', 'language':'en', 'raw_verdict':'NA', 'raw_verdict_en':'Unverified'}
    second=dict(row,date='',claim='Another synthetic claim')
    pd.DataFrame([row,second]).to_csv(p,index=False)
    df=prepare(p)
    assert df[list(row)].to_dict('records')==[row,second]
    assert df.Title.tolist()==[row['claim'],second['claim']]
    assert df.Disinformation.tolist()==['','']
    assert df.Date.tolist()==['01.03.2020','']
    assert df.Links.tolist()==[SOURCE_URL,SOURCE_URL]
    grid={'grid':[[0]*3 for _ in range(3)],'xRange':[0,2],'yRange':[0,2]}
    years,meta=add_year_slices(grid,[0.,1.],[0.,1.],[json.dumps(r) for r in df.to_dict('records')],allow_missing_dates=True)
    assert years==['2020','']
    assert grid['timeCounter']=={'2020':1}
    assert meta['undated_cases']==1
