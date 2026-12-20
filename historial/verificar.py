"""Verificar la entrega desde su directorio sin servidor ni entrenamiento."""
from pathlib import Path
import hashlib
import json
import joblib
import numpy as np
import pandas as pd
from sklearn.datasets import load_digits
from sklearn.metrics import classification_report
from sklearn.model_selection import train_test_split

folder = Path(__file__).resolve().parent / "exports"

def read(name):
    return json.loads((folder / name).read_text(encoding="utf-8"))

meta = read("model_metadata.json")
ranking = pd.read_csv(folder / "model_comparison.csv")
assert len(ranking) == ranking.run_id.nunique() == 9
assert ranking.iloc[0].run_id == meta["run_id"]
assert ranking.iloc[0].uri == meta["model_uri"]
assert ranking.iloc[0].f1 == ranking.f1.max()
X, y = load_digits(return_X_y=True, as_frame=True)
X, y = X.astype("int64"), y.astype("int64").rename("digit")
csv = X.join(y).to_csv(index=False, lineterminator="\n").encode("utf-8")
assert hashlib.sha256(csv).hexdigest() == meta["sha256"] == read("data_quality.json")["sha256"]
assert list(X.columns) == meta["columns"]
seed = meta["seed"]
_, rest, _, labels = train_test_split(X, y, test_size=.4, stratify=y, random_state=seed)
_, test, _, truth = train_test_split(rest, labels, test_size=.5, stratify=labels, random_state=seed)
# Cargar únicamente el archivo de una fuente de confianza.
model = joblib.load(folder / "digit_recognizer.joblib")
prediction = model.predict(test)
report = classification_report(truth, prediction, output_dict=True)
expected = read("test_report.json")
for key, values in expected.items():
    if isinstance(values, dict):
        for field, value in values.items():
            np.testing.assert_allclose(report[key][field], value)
    else:
        np.testing.assert_allclose(report[key], values)
example = pd.DataFrame([read("input_example.json")["pixels"]], columns=X.columns)
assert int(model.predict(example)[0]) == read("output_example.json")["digit"]
print("Hash, ranking, informe y predicción de ejemplo verificados.")
print("Aciertos", sum(truth == prediction), "de", len(test))
print("Errores (real, predicción)", list(zip(truth[truth != prediction].tolist(), prediction[truth != prediction].tolist())))
