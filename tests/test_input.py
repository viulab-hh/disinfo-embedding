import pandas as pd
import pytest
from respirAR_embeddings import read_input


def test_original_attributes_and_claim_only(tmp_path):
    p = tmp_path / 'cases.csv'
    original = pd.DataFrame({'Title': ['  Example A ', 'Example B'],
                             'Disinformation': ['Synthetic text', None],
                             'Information': ['Not included in embedding', 'Other rebuttal'],
                             'Outlets': ['Example publisher', 'Another publisher']})
    original.to_csv(p, index=False)
    df, texts = read_input(p)
    assert list(df.columns) == list(original.columns)
    assert texts.tolist() == ['Example A\nSynthetic text', 'Example B']
    assert df['Information'].tolist() == original['Information'].tolist()


def test_empty_case_and_column_normalization(tmp_path):
    p = tmp_path / 'cases.csv'
    p.write_text(' title ; DISINFORMATION ; Date\n ; ;2020-01-01\nExample; text ;2020-01-02\n', encoding='utf-8-sig')
    df, texts = read_input(p)
    assert texts.tolist() == ['', 'Example\ntext']
    assert len(df) == 2


def test_missing_required_column(tmp_path):
    p = tmp_path / 'cases.csv'
    p.write_text('Title,Date\nExample,2020-01-01\n', encoding='utf-8')
    with pytest.raises(ValueError, match='Missing column disinformation'):
        read_input(p)
