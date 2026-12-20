# Comprobación visual en MLflow

Para consultar la copia privada autorizada, sigue las instrucciones del [README](../README.md) y usa el puerto 5001. En el servidor original usa el puerto 5000. En una reproducción usa los identificadores que imprime el notebook.

1. Abre [MLflow](http://127.0.0.1:5001) y entra en Experiments → DigitVision_Classification2. Comprueba que el lote sea c8a806a41490. Si el experimento 5 no aparece, revisa la dirección y la base del servidor original. Una base vacía no recuperará el historial.
2. En la tabla de runs escribe el filtro siguiente y pulsa Enter. Expande las familias si la vista está agrupada.

```text
tags.batch = 'c8a806a41490' AND tags.role = 'candidate'
```

## Captura 1 · Comparación de validación

Muestra las columnas de nombre, val_f1_macro, latency_ms y size_kib. Ordena por F1 descendente. Selecciona los nueve candidatos y pulsa Compare. Captura la tabla o la vista de comparación que mejor muestre los nombres y resultados. En macOS pulsa Mayús + Comando + 4 y selecciona la región. Guarda la imagen como 01_comparacion.png en esta carpeta.

## Captura 2 · Evidencia del ganador

Abre SVM_Standard desde la tabla. En Artifacts → validation selecciona confusion_matrix.png. Conserva visible el nombre del run y el árbol de archivos. Guarda 02_validacion.png. Para revisar los cinco errores de prueba abre el [run padre](http://127.0.0.1:5001/#/experiments/5/runs/495ea8133dc14cc7a1b71a60b7a0c2ad) y selecciona test → misclassified_digits.png.

Comprueba que no aparezcan datos privados de otras ventanas. Estas capturas son opcionales. Las imágenes incluidas inicialmente se extrajeron de las salidas del notebook o se generaron con el CSV. No son capturas de la interfaz.


## Captura 3 · Firma y ejemplo de entrada

Abre SVM_Standard y sigue el enlace al modelo asociado. En la vista del modelo localiza la firma de entrada y salida. Si la interfaz no muestra una sección de firma, abre el archivo MLmodel en los artefactos del modelo y busca signature. Revisa también input_example.json. La firma describe las 64 columnas enteras del pipeline. El contrato JSON de la futura API las agrupa en una lista llamada pixels. Guarda 03_firma.png en esta carpeta.

Si agregas las capturas, puedes mostrarlas en el README con estas líneas una vez que existan los archivos.

```markdown
![Comparación de candidatos](evidence/01_comparacion.png)
![Diagnóstico del ganador](evidence/02_validacion.png)
![Firma del pipeline](evidence/03_firma.png)
```
