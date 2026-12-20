# DigitVision · Taller 2

El servicio recupera SVM_Standard del Taller 1. Usa el repositorio completo y trabaja desde semana2. El registro local se reconstruye sin reentrenamiento. Solo utiliza artefactos de una copia de confianza.

## Reproducir

Desde la raíz del repositorio, en macOS o Linux con Python 3.11 recomendado para los paquetes binarios de scikit-learn 1.2.2, ejecuta

```bash
cd historial/semana2
python3.11 -m venv ../.venv
source ../.venv/bin/activate
python -m pip install -r requirements.txt
python preparar.py
python -m pytest -q
python -m jupyterlab
```

Antes de ejecutar la sección 5, inicia Uvicorn y deja activo el contenedor con los comandos de las secciones siguientes. El script docker_test.sh es una alternativa temporal y requiere el puerto 8004 libre.

Abre [el laboratorio](DigitVision_Semana2_MLOps.ipynb) y después [el dashboard](DigitVision_Dashboard.ipynb). Usa el kernel del entorno. Si trabajas en el Mac original con Anaconda configurado, puedes ejecutar preparar.py y las pruebas desde el entorno existente.

## Datos y linaje

Consulta los [requisitos de recuperación](../README.md) antes de iniciar. Los artefactos privados se obtienen por separado.

[datos.json](datos.json) identifica la fuente y las huellas SHA-256. Para recuperar solo los datos ejecuta `python -c "from preparar import dataset; print(dataset().shape)"`. Se genera .local/digits.csv con 64 píxeles enteros y la etiqueta digit, sin índice y con LF. El hash se compara con el del Taller 1.

preparar.py verifica el ZIP y el modelo, copia el tracking en .local, relaciona el modelo con su run y recupera la versión registrada. Compara las 1.797 predicciones con el pipeline exportado. [El manifiesto](../../docs/manifest.json) contiene el commit del código ejecutado, dependencias, versión y métricas. El archivo release/model.pkl se regenera localmente. Para ver el registro usa `mlflow ui --backend-store-uri sqlite:///.local/mlflow.db --host 127.0.0.1 --port 5001` y abre Models → DigitVision. La copia solo extrae el modelo ganador. No traslades .local entre equipos.

## Inferencia local

En una terminal con el entorno activo dentro de semana2 ejecuta

```bash
python -m uvicorn app.main:app --host 127.0.0.1 --port 8003
```

En otra terminal en semana2 con el mismo entorno ejecuta

```bash
python comprobar.py 8003 > evidencias/http.json
curl http://127.0.0.1:8003/health
curl -H 'Content-Type: application/json' --data-binary @../exports/input_example.json http://127.0.0.1:8003/predict
```

El contrato espera pixels con 64 enteros de 0 a 16 ordenados por filas. La salida incluye predicted_digit y model_version. Consulta /docs para el esquema. Un cuerpo inválido devuelve 422.

## Docker

Con Docker en ejecución, usa `sh docker_test.sh` para construir, verificar y retirar el contenedor. El script guarda la respuesta y el identificador de imagen en evidencias. Para mantenerlo activo mientras usas el dashboard ejecuta

```bash
docker build -t digitvision:sem2 .
docker run --rm -p 127.0.0.1:8004:8000 digitvision:sem2
```

Selecciona Docker en el panel o ejecuta `python comprobar.py 8004` en otra terminal.

## Evidencia y uso de IAG

Las [pruebas](evidencias/pytest.txt) y [respuestas integradas](evidencias/integrado.json) se obtuvieron con Anaconda, Python 3.12.2 e ipywidgets 7.8.1. Las advertencias corresponden a interfaces obsoletas de TestClient/httpx y pandas/scikit-learn. En Jupyter se comprobaron [FastAPI local](evidencias/http.json) y [Docker](evidencias/docker.json). Ambos servicios devolvieron la versión 1, el dígito 7 y HTTP 422 ante una entrada vacía. La instalación en un entorno nuevo de Python 3.11 queda sin verificar.

Se usó ChatGPT Codex para adaptar los ejemplos de clase, escribir código, notebooks y documentación y ejecutar comprobaciones. Se verificaron los hashes, el run, la equivalencia de predicciones y el contrato con entradas válidas e inválidas. Revisa la [ficha del modelo](MODEL_CARD.md) antes de reutilizarlo.
