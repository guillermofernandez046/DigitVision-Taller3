"""Paquete reproducible de DigitVision. Ejecutar desde la raíz."""
import hashlib, json, sys, zipfile
from pathlib import Path

names = ['release/'+n for n in ('model.pkl','manifest.json','input_example.json')] + ['requirements-serving.lock']
bundle = Path('release-bundle.zip')

def sha(data):
    return hashlib.sha256(data).hexdigest()

def validate(files):
    info = json.loads(files[names[1]])
    if sha(files[names[0]]) != info['model_sha256']:
        raise ValueError('Modelo alterado')
    if files[names[3]].decode().splitlines() != info['serving']:
        raise ValueError('Dependencias distintas al manifiesto')
    return info

def build():
    files = {n:Path(n).read_bytes() for n in names}
    info = validate(files)
    with zipfile.ZipFile(bundle,'w') as z:
        for n,data in files.items():
            z.writestr(zipfile.ZipInfo(n), data)
    report = {k:info[k] for k in ('registry','run_id','training_commit','code_commit','model_sha256','model_version')}
    report['bundle_sha256'] = sha(bundle.read_bytes())
    Path('evidencias').mkdir(exist_ok=True)
    Path('evidencias/release.json').write_text(json.dumps(report,indent=2))
    print(report)

def restore(expected, dest):
    import io
    data = bundle.read_bytes()
    if sha(data) != expected:
        raise ValueError('SHA-256 incorrecto')
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        if z.namelist() != names:
            raise ValueError('Contenido inesperado')
        files = {n:z.read(n) for n in names}
    validate(files)
    for n,data in files.items():
        p = dest/n
        p.parent.mkdir(parents=True,exist_ok=True)
        p.write_bytes(data)

if __name__ == '__main__':
    if len(sys.argv)==1:
        build()
    else:
        restore(sys.argv[1],Path(sys.argv[2]))
