"""Recupera el modelo del Taller 1 en una copia local del registro."""
import hashlib
import json
import shutil
import subprocess
import zipfile
from pathlib import Path

import joblib
import mlflow
import pandas as pd
from sklearn.datasets import load_digits

local = Path('.local').resolve()
meta = json.loads(Path('../exports/model_metadata.json').read_text())
data = json.loads(Path('datos.json').read_text())
name = 'DigitVision'


def verify(path, expected):
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(f'Integridad incorrecta en {path.name}')


def dataset():
    local.mkdir(exist_ok=True)
    x, y = load_digits(return_X_y=True)
    frame = pd.DataFrame(x.astype(int), columns=meta['columns'])
    path = local / 'digits.csv'
    frame.assign(digit=y).to_csv(path, index=False, lineterminator='\n')
    verify(path, data['sha256'])
    verify(path, meta['sha256'])
    return frame


def revision():
    if Path('../../.git').exists():
        return subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip()
    return json.loads(Path('../../docs/manifest.json').read_text())['code_commit']


def prepare():
    frame = dataset()
    archive = Path('../tracking_DigitVision.zip')
    verify(archive, data['archive_sha256'])
    db = local / 'mlflow.db'
    mid = meta['model_uri'].split('/')[-1]
    with zipfile.ZipFile(archive) as z:
        if not db.exists():
            z.extract('mlflow.db', local)
        for member in z.namelist():
            if member.startswith(f'artifacts/5/models/{mid}/artifacts/'):
                z.extract(member, local)
    source = local / 'artifacts' / '5' / 'models' / mid / 'artifacts'
    verify(source / 'model.pkl', data['model_sha256'])
    uri = f'sqlite:///{db}'
    mlflow.set_tracking_uri(uri)
    mlflow.set_registry_uri(uri)
    client = mlflow.MlflowClient()
    run = client.get_run(meta['run_id'])
    if client.get_logged_model(mid).source_run_id != run.info.run_id:
        raise ValueError('El modelo no corresponde al run')
    if not client.search_registered_models(filter_string=f"name='{name}'"):
        client.create_registered_model(name)
    versions = client.search_model_versions(f"name='{name}'")
    version = next((v for v in versions if v.run_id == meta['run_id']
                    and v.source == source.as_uri()), None)
    if version is None:
        version = client.create_model_version(name, source.as_uri(), run_id=meta['run_id'])
    ref = f'models:/{name}/{version.version}'
    recovered = Path(mlflow.artifacts.download_artifacts(artifact_uri=ref)) / 'model.pkl'
    verify(recovered, data['model_sha256'])
    model = joblib.load(recovered)
    original = joblib.load('../exports/digit_recognizer.joblib')
    if not (original.predict(frame) == model.predict(frame)).all():
        raise ValueError('Diferencias frente al pipeline exportado')
    target = Path('release')
    target.mkdir(exist_ok=True)
    shutil.copyfile(recovered, target / 'model.pkl')
    manifest = dict(data, registry=ref, model_version=str(version.version),
                    code_commit=revision(),
                    serving=Path('requirements-serving.lock').read_text().splitlines(),
                    **{k: meta[k] for k in ('model','run_id','model_uri','test_metrics','environment','columns')})
    (target / 'manifest.json').write_text(json.dumps(manifest, indent=2)+'\n')
    print(ref, meta['run_id'], len(frame), 'predicciones coincidentes')
    return manifest


if __name__ == '__main__':
    prepare()
