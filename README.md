# DigitVision · Clasificación de dígitos manuscritos

Guillermo Fernández · MMIA 6024 · Talleres 1 a 3

**[Abrir el dashboard de DigitVision](https://digitvision-1038859435617.us-central1.run.app/)** · [Swagger](https://digitvision-1038859435617.us-central1.run.app/docs) · [Estado del servicio](https://digitvision-1038859435617.us-central1.run.app/health) · [GitHub Actions](https://github.com/guillermofernandez046/DigitVision-Taller3/actions)

## Prueba para el docente

1. Abre el dashboard desde el navegador e inicia sesión con la **cuenta de Google autorizada**. No necesitas instalar software ni crear un proyecto en Google Cloud.
2. Pulsa **Restaurar el 7** y luego **Reconocer**. Para el ejemplo de referencia se espera el dígito **7** y la versión **1** del modelo.
3. Cambia de dígito, prueba las variantes A, B y C o pulsa **Limpiar** para dibujar. El panel muestra el tiempo de respuesta y compara la predicción con la etiqueta de las muestras.

Si se abre otra cuenta, [cambia de sesión en IAP](https://digitvision-1038859435617.us-central1.run.app/?gcp-iap-mode=CLEAR_LOGIN_COOKIE) o usa una ventana privada. Si el acceso sigue denegado, confirma por privado con el autor el correo autorizado. El acceso con una cuenta externa de prueba se verificó tras configurar IAP.

En Swagger, ejecuta `GET /health` para comprobar el estado y la versión. En `POST /predict`, usa el campo `original` de [las muestras](app/web/examples.json) como valor de `pixels`. El servicio espera 64 enteros de 0 a 16 en orden por filas. Enviar `{"pixels":[1,2,3]}` debe devolver HTTP 422.

## Modelo y trazabilidad

DigitVision clasifica imágenes de 8 × 8 píxeles en diez clases. El modelo SVM_Standard, versión 1 en MLflow, acertó 355 de 360 imágenes del conjunto de prueba (98,61 % de exactitud y F1 macro de 0,9861). Un trazo libre puede producir un resultado diferente según su posición y grosor.

![Muestras de dígitos](historial/evidence/muestras.png)

| Etapa | Laboratorio | Evidencia |
|---|---|---|
| 1 · Experimentación | [Entrenamiento y MLflow](historial/DigitVision.ipynb) | [Comparación de nueve candidatos](historial/exports/model_comparison.csv) y [matriz de confusión](historial/evidence/matriz_prueba.png) |
| 2 · Servicio | [Registro y API](historial/semana2/DigitVision_Semana2_MLOps.ipynb) y [dashboard](historial/semana2/DigitVision_Dashboard.ipynb) | [Datos](historial/semana2/datos.json), [pruebas](historial/semana2/evidencias/) y [ficha](MODEL_CARD.md) |
| 3 · Automatización | [Empaquetado y carga](DigitVision_Semana3_MLOps.ipynb) | [Manifiesto](docs/manifest.json), [SHA-256 y run](evidencias/release.json), [pytest](evidencias/pytest.txt), [CI](.github/workflows/ci.yml) y [CD](.github/workflows/deploy.yml) |

## Ejecución local

Para revisar los resultados basta con abrir los notebooks. Para reproducir los [talleres anteriores](historial/README.md) utiliza sus entornos por separado. Desde la raíz del repositorio, con Python 3.11, el contrato se prueba sin descargar el modelo.

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-test.txt
python -m pytest tests/test_schema.py -v
```

Para evaluar la API completa, coloca el paquete privado autorizado en la raíz como `release-bundle.zip`. El acceso web permite evaluar el modelo sin descargar el paquete. Comprueba el SHA contra la referencia aprobada antes de cargar el modelo.

```bash
python scripts/release.py fb405343043140e1bc5c8f3009f43747f72e9589c78eece197bbb70a0ff226d8 .
python -m pytest tests -q
python -m scripts.check asgi
python -m scripts.check
bash scripts/docker_local.sh
```

Los scripts regeneran las evidencias locales y detienen el servidor temporal. Con el puerto 8003 libre, ejecuta `python -m uvicorn app.main:app --host 127.0.0.1 --port 8003` y abre el [panel local](http://127.0.0.1:8003/). Detén el servidor con Ctrl+C.

## Resultados del despliegue

El primer despliegue verificó el rechazo del acceso anónimo (403), salud `ok`, predicción 7, versión 1 y rechazo de una entrada inválida (422). El segundo incorporó el dashboard en la revisión `digitvision-00002-6m8`. Después se habilitó el inicio de sesión mediante Google e IAP.

[Historial y digest de la imagen](docs/publicacion.md) · [Arquitectura, permisos, costos y recuperación](docs/operacion.md) · [Pruebas locales previas al panel](evidencias/pytest.txt)

### Latencia media por solicitud en milisegundos

| Concurrencia | Solicitudes por entorno | [ASGI](evidencias/asgi.json) | [HTTP local](evidencias/local.json) | [Docker](evidencias/docker.json) | [Cloud Run · CD 1](evidencias/cloud_cd1.json) |
|---:|---:|---:|---:|---:|---:|
| 1 | 12 | 1,37 | 1,90 | 4,39 | 50,59 |
| 4 | 12 | 4,92 | 4,28 | 4,87 | 54,28 |
| 5 | 30 | 5,75 | 4,46 | 6,96 | 52,69 |
| 10 | 50 | 15,11 | 9,37 | 12,72 | 414,81 |

Cada entorno completó 104 solicitudes sin errores. En Cloud Run, con diez trabajadores, el percentil 95 fue 112,56 ms y el máximo llegó a 9.640,50 ms. La media refleja el efecto de las respuestas lentas. La muestra es exploratoria y no permite atribuir el pico a una causa específica.

El JSON de Cloud Run es una transcripción del registro de GitHub Actions del primer CD, anterior a IAP. Los JSON locales corresponden a una ejecución posterior a la guardada en el notebook. Las mediciones incluyen el tiempo observado por el cliente en cada entorno.
