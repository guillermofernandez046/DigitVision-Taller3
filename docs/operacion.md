# Operación de DigitVision

[Guía de evaluación](../README.md) · [Historial de despliegues](publicacion.md)

## Arquitectura desplegada

```mermaid
flowchart TD
    M[Modelo registrado en MLflow] --> Z[ZIP con manifiesto y SHA-256]
    Z --> B[Cloud Storage privado]
    G[GitHub] --> C[CI de contrato]
    G -->|Inicio manual en main| D[CD con identidad federada]
    B --> D
    D --> A[Artifact Registry]
    A -->|Imagen por digest| R[Cloud Run]
    U[Navegador del evaluador] --> I[Google OAuth e IAP]
    I --> R
    R --> F[FastAPI y panel interactivo]
```

El contenedor incluye el modelo validado y los archivos del panel. La cuenta de ejecución no necesita descargar el ZIP. La revisión observada usa 1 CPU, 1 GiB, puerto 8000, concurrencia 8 y máximo 3 instancias por revisión. El mínimo del servicio es 0.

## Acceso del evaluador

El responsable confirma la cuenta de Google del docente por un canal privado. Si la aplicación OAuth externa sigue en modo de prueba, incluye esa cuenta en Google Auth Platform → Público → Usuarios de prueba. Después concede el rol de acceso de IAP únicamente sobre el servicio. Desde Cloud Shell, con el proyecto del taller seleccionado, puede usar el siguiente bloque.

```bash
read -r -p "Correo de Google autorizado: " DOCENTE
if [[ "$DOCENTE" == *@* ]]; then
  gcloud iap web add-iam-policy-binding \
    --project=project-8c9dfe7c-6c8b-47ff-aa7 \
    --resource-type=cloud-run --region=us-central1 --service=digitvision \
    --member="user:$DOCENTE" --role=roles/iap.httpsResourceAccessor
fi
```

El docente abre el [panel](https://digitvision-1038859435617.us-central1.run.app/) con esa cuenta. El agente de IAP invoca Cloud Run. Para el acceso web del docente basta la autorización de IAP y la admisión en OAuth cuando corresponda. Conserva privadas las políticas con direcciones personales.

Si el navegador abre otra cuenta, [reinicia la sesión de IAP](https://digitvision-1038859435617.us-central1.run.app/?gcp-iap-mode=CLEAR_LOGIN_COOKIE). Si aparece el error 11, revisa que el cliente, el secreto vigente y la URI de retorno correspondan al mismo cliente OAuth. Al cerrar la evaluación, retira los permisos temporales de IAP y revisa por separado las concesiones directas de Cloud Run y la lista de usuarios de prueba.

## Pruebas automatizadas con IAP

Los resultados del primer CD corresponden a Cloud Run con IAM. Después de activar IAP, una visita anónima desde el navegador puede devolver HTTP 302 hacia Google. El inicio de sesión se comprobó con una cuenta externa. La ejecución automática posterior al cambio de autenticación sigue sin validarse.

Antes de lanzar un nuevo CD, adapta el token del [workflow](../.github/workflows/deploy.yml) a la audiencia del cliente OAuth de IAP y concede a la cuenta de despliegue acceso IAP sobre el servicio. Actualmente usa la URL de Cloud Run como audiencia. [Google documenta los requisitos para clientes programáticos](https://docs.cloud.google.com/run/docs/securing/identity-aware-proxy-cloud-run).

El [verificador](../scripts/check.py) actual exige 401 o 403 para una petición anónima. Si IAP redirige, valida el destino de autenticación y comprueba que no se entregue contenido protegido. Mantén las comprobaciones autenticadas de salud, versión, predicción y entrada inválida. Registra la prueba en una ejecución nueva sin reemplazar las mediciones históricas.

## Recuperación y costos

Si falla una revisión, identifica una anterior que haya superado las pruebas. En Cloud Shell, revisa la lista y sustituye el valor de la variable por el nombre de la revisión sana antes de cambiar el tráfico.

```bash
gcloud run revisions list --service=digitvision --region=us-central1
read -r -p "Revisión verificada: " REVISION_SANA
if [[ "$REVISION_SANA" == digitvision-* ]]; then
  gcloud run services update-traffic digitvision --region=us-central1 \
    --to-revisions="$REVISION_SANA=100"
fi
```

Confirma el reparto de tráfico y vuelve a probar el acceso, la salud y la predicción. El cambio de tráfico conserva las políticas de acceso del servicio. Un fallo de OAuth requiere revisar la configuración de identidad por separado.

Para evaluar costos, filtra Facturación → Informes por proyecto y período. Revisa Cloud Run, Artifact Registry, Cloud Storage, registros y transferencia. No se dispone de un reporte de facturación para atribuir un importe a estas ejecuciones. El mínimo de cero instancias permite reducir cómputo en reposo, pero los artefactos siguen almacenados.
