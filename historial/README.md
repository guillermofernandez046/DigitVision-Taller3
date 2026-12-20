# Talleres 1 y 2 · Reproducción

El [notebook del Taller 1](DigitVision.ipynb) conserva la ejecución original. Los [nueve candidatos](exports/model_comparison.csv) se compararon en validación. El modelo elegido se evaluó en 360 imágenes de prueba. Para entrenar otro lote instala requirements.txt en un entorno separado, abre Jupyter dentro de historial y sigue la primera sección. En otra terminal desde historial ejecuta

```bash
mkdir -p digitvision/tracking
mlflow server --backend-store-uri sqlite:///digitvision/tracking/mlflow.db --artifacts-destination ./digitvision/tracking/artifacts --host 127.0.0.1 --port 5000
```

Un lote nuevo genera identificadores propios. Para auditar el original en el Mac, copia desde actividad_sem2 los archivos privados tracking_DigitVision.zip y exports/digit_recognizer.joblib a esas mismas rutas dentro de historial. Conserva el mismo origen para ambos. La [guía del Taller 2](semana2/README.md) explica la recuperación. Los commits del manifiesto pertenecen al proyecto de origen.

Para usar el dashboard con el release del Taller 3 ya restaurado, desde la raíz del repositorio ejecuta en un entorno con las dependencias de semana2

```bash
mkdir -p historial/semana2/release
cp release/model.pkl release/manifest.json historial/semana2/release/
cd historial/semana2
python -m jupyterlab
```

Abre DigitVision_Dashboard.ipynb. Para conectar por HTTP inicia el servidor de la guía del Taller 2 en otra terminal. El puerto 8003 debe estar libre.
