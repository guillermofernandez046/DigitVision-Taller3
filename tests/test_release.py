from scripts.release import restore, names
import json, pytest
from pathlib import Path

def test_restore(tmp_path):
    restore(json.loads(Path('evidencias/release.json').read_text())['bundle_sha256'],tmp_path)
    for name in names:
        assert (tmp_path/name).read_bytes()==Path(name).read_bytes()

def test_wrong_hash(tmp_path):
    with pytest.raises(ValueError,match='SHA-256'):
        restore('0'*64,tmp_path)
    assert not list(tmp_path.iterdir())
