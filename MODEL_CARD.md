# DigitVision · SVM_Standard

Clasificación académica de dígitos manuscritos aislados del 0 al 9. El pipeline elimina píxeles constantes, estandariza y aplica SVC con C=1. El run 566b4d536513463196ab34aae10e2396 obtuvo F1 macro de validación 0,980424 entre nueve candidatos. La diferencia con SVM_Flexible fue de solo 0,000038.

## Datos y evaluación

Alpaydin y Kaynak (1998), [Optical Recognition of Handwritten Digits](https://doi.org/10.24432/C50P49), CC BY 4.0. Subconjunto load_digits exportado a CSV. Partición estratificada con semilla 42, 1.078 ejemplos de entrenamiento, 359 de validación y 360 de prueba. En prueba acertó 355 de 360 (98,61 %) con F1 macro de 0,9861. Son métricas del Taller 1. La comparación de archivos del Taller 2 solo verifica equivalencia.

## Condiciones y riesgos

Introduce un único dígito centrado sobre fondo oscuro con trazos claros en una cuadrícula de 8 × 8. El modelo siempre elige una clase incluso ante ruido o imágenes vacías. No produce probabilidades calibradas. La posición, el grosor y el estilo de escritura pueden cambiar el resultado. No se evaluó equidad por grupos ni rendimiento en fotografías o documentos completos.

Utiliza ejemplos sin datos personales tanto en el entorno local como en el panel privado de Cloud Run. No automatices decisiones de identidad, pagos o calificaciones. Revisa manualmente las lecturas y evalúa nuevas muestras antes de cambiar de dominio. Carga únicamente modelos de procedencia autorizada y compara sus huellas con una referencia confiable.
