# DigitVision · Clasificación de dígitos manuscritos

Guillermo Fernández · MMIA 6024 · Talleres 1 a 3

A partir de 64 intensidades de una imagen de 8 × 8, el servicio predice un dígito de 0 a 9. La versión 1 de SVM_Standard alcanzó 98,61 % de exactitud y F1 macro de 0,9861 en prueba. Se completaron 22 pruebas locales. El primer despliegue privado en Cloud Run se completó con el commit 7198dda.

![Muestras de dígitos](historial/evidence/muestras.png)

| Etapa | Laboratorio | Evidencia |
|---|---|---|
| 1 · Experimentación | [Entrenamiento y MLflow](historial/DigitVision.ipynb) | [Comparación de nueve candidatos](historial/exports/model_comparison.csv) y [matriz de confusión](historial/evidence/matriz_prueba.png) |
| 2 · Servicio | [Registro y API](historial/semana2/DigitVision_Semana2_MLOps.ipynb) y [dashboard](historial/semana2/DigitVision_Dashboard.ipynb) | [Datos](historial/semana2/datos.json), [pruebas](historial/semana2/evidencias/) y [ficha](MODEL_CARD.md) |
| 3 · Automatización | [Empaquetado y carga](DigitVision_Semana3_MLOps.ipynb) | [Manifiesto](docs/manifest.json), [SHA-256 y run](evidencias/release.json), [pytest](evidencias/pytest.txt), [CI](.github/workflows/ci.yml) y [CD](.github/workflows/deploy.yml) |

## Laboratorio de escritura

Con el servicio local iniciado, abre [el panel](http://127.0.0.1:8003/) o entra en la ruta raíz de la vista previa autenticada de Cloud Run. Swagger sigue disponible en `/docs`.

1. Pulsa **Reconocer** para enviar el ejemplo original del 7 a `POST /predict`.
2. Elige un dígito y alterna las variantes A, B y C. Son las primeras tres muestras de cada clase de `sklearn.datasets.load_digits`, como en el Taller 2.
3. Pulsa **Limpiar**, dibuja con el ratón o el dedo y ajusta la intensidad entre 0 y 16. Con teclado, usa Tab y la barra espaciadora. Al editar se descarta la etiqueta esperada.
4. Compara la predicción con la etiqueta cuando esté disponible. El tiempo de respuesta incluye la comunicación entre el navegador y la API.

El panel consulta el estado en `GET /health` y muestra la versión que devuelve la API. No requiere Jupyter. Para desplegarlo, ejecuta el flujo de CD después de publicar los archivos web en GitHub.

## Cómo evaluar el proyecto

Para revisar los resultados basta con abrir los notebooks. Para reproducir los [talleres anteriores](historial/README.md) utiliza sus entornos por separado. Desde la raíz del repositorio, con Python 3.11 propuesto para CI, el contrato se prueba sin descargar el modelo.

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-test.txt
python -m pytest tests/test_schema.py -v
```

Para evaluar la API completa, coloca el ZIP privado de origen autorizado en la raíz. En el Mac del autor se encuentra en la carpeta hermana DigitVision. Comprueba el SHA contra la referencia aprobada antes de cargar el modelo.

```bash
# Solo en el Mac original
cp ../DigitVision/release-bundle.zip .
# Para cualquier copia autorizada
python scripts/release.py fb405343043140e1bc5c8f3009f43747f72e9589c78eece197bbb70a0ff226d8 .
python -m pytest tests -q
python -m scripts.check asgi
python -m scripts.check
bash scripts/docker_local.sh
```

Las ejecuciones actualizan los JSON de evidencias. El servicio temporal se detiene al finalizar. Para probar manualmente usa `python -m uvicorn app.main:app --port 8003` y abre [Swagger](http://127.0.0.1:8003/docs). GET /health devuelve estado y versión. POST /predict recibe pixels con 64 enteros de 0 a 16. El ejemplo devuelve 7 y un objeto vacío produce HTTP 422.

## Rendimiento observado

Cada modalidad procesó 104 solicitudes sin errores. La tabla muestra solicitudes por segundo. El notebook incluye también latencia media y percentil 95.

| Trabajadores | Solicitudes | [En memoria](evidencias/asgi.json) | [HTTP](evidencias/local.json) | [Docker](evidencias/docker.json) |
|---:|---:|---:|---:|---:|
| 1 | 12 | 703,69 | 431,71 | 447,01 |
| 4 | 12 | 753,83 | 775,12 | 648,77 |
| 5 | 30 | 765,57 | 962,55 | 741,21 |
| 10 | 50 | 754,53 | 951,27 | 702,00 |

El mayor rendimiento observado en los tres modos ocurrió con cinco trabajadores. En Docker, pasar a diez elevó la latencia media de 6,29 a 13,21 ms. Son mediciones locales exploratorias.

## Operación y entrega

Consulta la [guía de publicación](docs/publicacion.md) y la [arquitectura híbrida, costos y rollback](docs/operacion.md). Quedan por adjuntar el enlace de Actions, la revisión y el digest del registro, la URL privada, los resultados autenticados y el costo estimado para la región elegida. No se incluyen modelos, claves, archivos ZIP ni bases de MLflow.
