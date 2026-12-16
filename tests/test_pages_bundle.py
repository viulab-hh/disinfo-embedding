import hashlib
import runpy
from pathlib import Path
from zipfile import ZipFile
import pytest

module = runpy.run_path(str(Path(__file__).parents[1] / 'scripts/pages_bundle.py'))


def test_bundle_excludes_models_and_roundtrips(tmp_path):
    source = tmp_path / 'source'
    source.mkdir()
    for name in module['FILES']:
        (source / name).write_text('Synthetic ' + name)
    (source / 'model.joblib').write_text('must not ship')
    archive = tmp_path / 'site.zip'
    module['pack'](source, archive)
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    module['unpack'](archive, tmp_path / 'site', digest)
    assert sorted(p.name for p in (tmp_path / 'site').iterdir()) == sorted(module['FILES'])
    with pytest.raises(ValueError, match='SHA256'):
        module['unpack'](archive, tmp_path / 'bad', '0' * 64)
    with ZipFile(archive, 'a') as bundle:
        bundle.writestr('../outside.txt', 'Synthetic unexpected entry')
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    with pytest.raises(ValueError, match='allowlisted'):
        module['unpack'](archive, tmp_path / 'bad', digest)
