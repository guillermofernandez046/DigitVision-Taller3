# DigitVision · Taller 3
Clasificación de dígitos manuscritos con el SVM del Taller 2. La fase local funciona sin cuenta de Google. La fase cloud queda pendiente.

## Reproducción local
Tras restaurar el paquete privado según el README, abre una terminal en esta carpeta. En el Mac original se usó Anaconda con Python 3.12.2. Para un entorno nuevo se propone Python 3.11 como en Docker, aún sin validar en limpio.

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-test.txt
python scripts/release.py
python -m pytest tests -q
python -m scripts.check asgi
```

El notebook usa además Jupyter, pandas y matplotlib. Selecciona el kernel de Anaconda del Taller 2 y ejecuta las celdas en orden. Para probar HTTP temporal ejecuta `python -m scripts.check`. Con Docker Desktop activo usa `bash scripts/docker_local.sh` y deja libre el puerto 8003. Ambos métodos cierran su servidor al terminar. Para explorar la API usa `python -m uvicorn app.main:app --port 8003` y abre http://127.0.0.1:8003/docs.

## Linaje y recuperación
Consulta MODEL_CARD.md, release/manifest.json y evidencias/release.json. El ZIP determinista incluye modelo, manifiesto, ejemplo y dependencias. El hash del modelo y las dependencias se contrastan con el manifiesto. Conserva el SHA del ZIP en un canal confiable independiente. Solo carga modelos de origen conocido. En un clon sin release, descarga primero el ZIP privado y restaura antes de ejecutar los comandos anteriores.

```bash
gcloud storage cp "gs://$RELEASE_BUCKET/releases/$BUNDLE_SHA256.zip" release-bundle.zip
python scripts/release.py "$BUNDLE_SHA256" .
```

## Arquitectura híbrida prevista
```mermaid
flowchart TD
 A["Mac · MLflow y DigitVision"] --> B["ZIP verificado"]
 B --> C["Cloud Storage privado"]
 A --> D["GitHub · código y tests"]
 D --> E["Actions CI · contrato"]
 E -->|Aprobación manual| F["Actions CD · WIF"]
 C --> F
 F --> G["Artifact Registry · digest"]
 G --> H["Cloud Run privado"]
 H --> I["Smoke tests y carga"]
 J["Docente · IAM"] --> H
```

## Operación futura en la nube
1. Crear bucket privado con acceso público bloqueado y repositorio Docker mlops. Publicar una sola vez con `gcloud storage cp --no-clobber release-bundle.zip "gs://$RELEASE_BUCKET/releases/$BUNDLE_SHA256.zip"`. Verificar el objeto descargado contra el SHA aprobado.
2. Publicar solo código y evidencias revisadas desde esta raíz. Excluir release, ZIP, credenciales y tracking. CI comprueba el contrato sin modelo. Exigir CI satisfactorio en main y revisión del entorno production antes de autorizar CD manual.
3. Restringir WIF al repositorio, rama main y entorno production. Configurar GCP_PROJECT, GCP_REGION, RELEASE_BUCKET, BUNDLE_SHA256, WIF_PROVIDER, DEPLOY_SA y RUNTIME_SA en GitHub. La identidad federada debe poder asumir la cuenta de despliegue. Limitar lectura al bucket, escritura al registro, despliegue al servicio y uso a la cuenta de ejecución. Preconfigurar IAM del servicio privado, autorización de invocación y emisión de tokens de identidad para los tests. La cuenta de ejecución no requiere acceso al bucket. Verificar permisos efectivos antes de desplegar.
4. Ejecutar CD desde Actions y comprobar digest, revisión, URL, rechazo anónimo, salud, versión, dígito 7 y error 422. Conceder al correo Google del docente únicamente roles/run.invoker sobre digitvision. Compartir la URL y solicitar que use su propia sesión de gcloud con un token de identidad. Nunca compartir tokens.
5. Si falla la revisión, identificar la última revisión sana con `gcloud run revisions list --service digitvision --region "$GCP_REGION"`. Ejecutar `gcloud run services update-traffic digitvision --region "$GCP_REGION" --to-revisions "$REVISION_SANA=100"` y repetir los smoke tests. En el primer despliegue sin revisión previa, corregir y desplegar un digest verificado. Tras un rollback verificar el reparto de tráfico antes de probar la próxima versión.

## Rendimiento y costos
Los resultados ASGI miden el proceso local, sin red ni arranque en frío. Cada escenario usa un cliente compartido, concurrencia fija y p95 por rango más cercano. Las muestras pequeñas son exploratorias. Repetir en Cloud Run y registrar por separado el arranque en frío. Concurrencia prevista de 8 por instancia, mínimo 0 y máximo 3. La ejecución local no crea consumo en GCP. Para estimar el costo mensual sumar cómputo y memoria facturables, solicitudes, almacenamiento de ZIP e imágenes, logs y transferencia según región y tarifas vigentes. Configurar alertas, revisar consumo y retirar recursos tras la evaluación. Las alertas no limitan por sí solas el gasto.
