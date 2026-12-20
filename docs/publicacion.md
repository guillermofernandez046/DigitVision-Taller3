# Publicación por HTTPS y preparación de Google Cloud

## GitHub desde el Mac

Desde la raíz, revisa el commit y comprueba qué cuenta tiene sesión activa. Si falta la sesión usa `gh auth login --hostname github.com --git-protocol https --web`. El ejemplo crea un repositorio nuevo privado. Si el nombre ya existe, elige otro antes de crear el remoto.

```bash
git status --short
git log -1 --stat
gh auth status
gh auth setup-git
GH_HOST=github.com gh repo create DigitVision-Taller3 --private
owner=$(gh api user --jq .login)
git remote add origin "https://github.com/$owner/DigitVision-Taller3.git"
git push -u origin main
gh run list --workflow ci.yml
```

En GitHub abre Actions → Contrato DigitVision. Guarda el enlace a la ejecución y descarga el artefacto contrato. Si el repositorio sigue privado invita al docente como colaborador. El permiso para invocar la API se gestiona aparte.

## Google Cloud desde el navegador

1. Selecciona el proyecto en [Google Cloud](https://console.cloud.google.com/), revisa facturación y presupuesto. Abre Cloud Shell. No se requiere instalar herramientas de Google ni crear claves SSH en el Mac.
2. Define el ID real, una región y un nombre de bucket único. Comprueba el proyecto antes de habilitar servicios que pueden generar costos.

```bash
export PROJECT="REEMPLAZAR_ID"
export REGION="us-central1"
export RELEASE_BUCKET="$PROJECT-digitvision-releases"
gcloud config set project "$PROJECT"
gcloud config get-value project
gcloud services enable run.googleapis.com artifactregistry.googleapis.com storage.googleapis.com iam.googleapis.com iamcredentials.googleapis.com sts.googleapis.com
gcloud storage buckets create "gs://$RELEASE_BUCKET" --location="$REGION" --uniform-bucket-level-access --public-access-prevention
gcloud artifacts repositories create mlops --repository-format=docker --location="$REGION"
```

3. Sube release-bundle.zip a Cloud Shell mediante el menú de carga. Ejecuta en la carpeta que contiene el ZIP y verifica la huella antes de publicar.

```bash
export BUNDLE_SHA256=fb405343043140e1bc5c8f3009f43747f72e9589c78eece197bbb70a0ff226d8
echo "$BUNDLE_SHA256  release-bundle.zip" | sha256sum -c - &&
gcloud storage cp --no-clobber release-bundle.zip "gs://$RELEASE_BUCKET/releases/$BUNDLE_SHA256.zip"
```

4. Sigue la [configuración de identidad federada de GitHub](https://docs.cloud.google.com/iam/docs/workload-identity-federation-with-deployment-pipelines). Crea cuentas distintas para despliegue y ejecución. Restringe el proveedor OIDC por propietario, repositorio, rama y entorno. Asocia la identidad autorizada a la cuenta de despliegue mediante Workload Identity User. Revisa permisos y variables en [operación](operacion.md). El archivo deploy.yml requiere el nombre completo del proveedor en WIF_PROVIDER y los correos de ambas cuentas. Verifica la capacidad de emitir el token de invocación antes de lanzar CD.
5. En GitHub configura Settings → Environments → production y limita el despliegue a main. Tras aprobar CI ejecuta Actions → CD privado DigitVision → Run workflow. Conserva el enlace, el digest y la revisión. Si la primera validación falla por permisos, revisa los registros y la autorización de invocación sobre el servicio creado.
6. Con el correo confirmado del docente, en Cloud Run → digitvision → Permisos concede Cloud Run Invoker únicamente a ese usuario. Comparte la URL por un canal autorizado. El docente puede ejecutar desde su Cloud Shell con su cuenta y la URL recibida

```bash
URL="REEMPLAZAR_URL"
curl -fsS -H "Authorization: Bearer $(gcloud auth print-identity-token)" "$URL/health"
```

No publiques tokens, capturas de credenciales ni el ZIP. Verifica el rechazo de accesos anónimos. Documenta los costos del período y revisa los recursos al cerrar la evaluación.
