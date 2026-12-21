# Publicación de DigitVision

[Volver al README](../README.md) · [Operación y recuperación](operacion.md)

## Qué se publicó

El repositorio público contiene código, notebooks y resultados. El modelo y su paquete de distribución permanecen en almacenamiento privado. El panel y la API comparten el servicio `digitvision` en Cloud Run, región `us-central1`.

| Hito | Evidencia |
|---|---|
| Primer contrato en CI | [7020fae](https://github.com/guillermofernandez046/DigitVision-Taller3/commit/7020fae) · ocho pruebas de esquema aprobadas |
| Mediciones locales actualizadas | [9b1badb](https://github.com/guillermofernandez046/DigitVision-Taller3/commit/9b1badb) · ASGI, HTTP y Docker |
| Primer CD privado | [7198dda](https://github.com/guillermofernandez046/DigitVision-Taller3/commit/7198dda) · ejecución manual satisfactoria en 2 min 17 s |
| Segundo CD con panel web | [0be4ca5](https://github.com/guillermofernandez046/DigitVision-Taller3/commit/0be4ca5) · revisión activa observada `digitvision-00002-6m8` |
| Acceso por navegador | Tras activar IAP y actualizar OAuth, el autor confirmó el ingreso de una cuenta externa de prueba. Cada evaluador requiere autorización individual. |

### Imagen de la segunda revisión

Referencia observada en la salida de Cloud Run con el 100 % del tráfico dirigido a la última revisión. El digest identifica la imagen completa. La huella del ZIP y la del modelo se registran por separado en [release.json](../evidencias/release.json).

```text
us-central1-docker.pkg.dev/project-8c9dfe7c-6c8b-47ff-aa7/mlops/digitvision@sha256:a3b185389e1472e760da4876feaa9cc672698f8da3efcf9454566b984cdc1f2d
```

Para cotejar la imagen con el servicio desde Cloud Shell, selecciona el proyecto del taller y ejecuta esta consulta de solo lectura.

```bash
gcloud run services describe digitvision --region=us-central1
```

## Flujo de publicación

1. El [notebook del Taller 3](../DigitVision_Semana3_MLOps.ipynb) y [release.py](../scripts/release.py) preparan un ZIP reproducible con el modelo, manifiesto, ejemplo de entrada y dependencias. El objeto privado sigue el patrón `gs://$RELEASE_BUCKET/releases/$BUNDLE_SHA256.zip`.
2. La [integración continua](../.github/workflows/ci.yml) ejecuta las pruebas de contrato en cada push o pull request. En [Contrato DigitVision](https://github.com/guillermofernandez046/DigitVision-Taller3/actions/workflows/ci.yml) se puede descargar el artefacto `contrato` mientras esté disponible.
3. Tras revisar CI, el responsable inicia [CD privado DigitVision](https://github.com/guillermofernandez046/DigitVision-Taller3/actions/workflows/deploy.yml) manualmente desde `main`. El [workflow](../.github/workflows/deploy.yml) usa el entorno `production` y federación de identidad de GitHub con Google Cloud.
4. CD comprueba el SHA-256 aprobado antes de restaurar el ZIP, contrasta el manifiesto y las dependencias, ejecuta pytest, construye la imagen y la publica en Artifact Registry. Despliega por digest y comprueba el servicio.
5. En el resumen de cada ejecución, `evidencias-cd` reúne los archivos generados, entre ellos `imagen.txt`, `revision.txt`, `tests.xml` y, cuando se completa la prueba remota, `cloud.json`. Verifica que los archivos correspondan al mismo commit y ejecución.

## Variables de GitHub Actions

En Settings → Secrets and variables → Actions → Variables se configuraron estos nombres. Los secretos OAuth y los tokens de sesión no se incluyen en el repositorio.

| Variable | Uso |
|---|---|
| `GCP_PROJECT` | Proyecto que aloja la imagen y Cloud Run |
| `GCP_REGION` | Región del servicio y del repositorio Docker |
| `RELEASE_BUCKET` | Nombre del bucket sin prefijo ni ruta |
| `BUNDLE_SHA256` | Huella aprobada del ZIP, sin extensión |
| `WIF_PROVIDER` | Nombre completo del proveedor de Workload Identity Federation |
| `DEPLOY_SA` | Cuenta que recupera el paquete, publica y despliega |
| `RUNTIME_SA` | Identidad de ejecución del contenedor |

**Antes de repetir el CD**, revisa la [autenticación de las pruebas tras activar IAP](operacion.md#pruebas-automatizadas-con-iap). Los dos despliegues registrados preceden a ese cambio.
