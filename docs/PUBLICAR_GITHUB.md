# Publicar cambios de GRIBO DEV en tuieditor

El repositorio de distribución elegido es [zentaker/tuieditor](https://github.com/zentaker/tuieditor). Es público. El paquete Python, el producto y el comando siguen siendo `gribo-dev`. No es necesario crear otro repositorio.

## Descargar una copia para contribuir

```bash
git clone https://github.com/zentaker/tuieditor.git
cd tuieditor
```

Para descargarlo no necesitas autenticación. Para subir cambios necesitas una cuenta con permisos de escritura:

```bash
gh auth login --hostname github.com --git-protocol https --web
gh auth setup-git
gh api user --jq .login
git remote -v
```

Comprueba que el remoto corresponde a `zentaker/tuieditor`. En Windows puedes utilizar GitHub CLI instalado en PATH. La herramienta preparada durante la entrega también está en `work/gh/bin/gh.exe` dentro del espacio de trabajo original.

## Validar y subir cambios

Dentro del clon descargado:

```bash
git pull --ff-only
git status
python -m pytest -q
```

Para las pruebas necesitas un entorno de desarrollo con `python -m pip install -e '.[dev]'`, como se explica en README.md. Selecciona únicamente los archivos de tu cambio. Por ejemplo, para documentación:

```bash
git add README.md docs
git commit -m "docs: actualizar guía de uso"
git push origin main
```

No subas `.venv`, bases de datos personales, claves ni tokens. Los cambios de aplicación usan SemVer y siguen `AGENTS.md`; no reemplaces tags ya distribuidos. Conserva el historial remoto y evita `push --force`.

## Comprobar GitHub Actions

```bash
gh repo view zentaker/tuieditor --json nameWithOwner,visibility,url
gh run list --repo zentaker/tuieditor --limit 5
```

Revisa la ejecución `Tests` del commit correspondiente. Su definición incluye pruebas sobre Ubuntu con Python 3.10/3.12 y ciclo de instalación/reinstalación/desinstalación. Que el workflow exista no significa que haya pasado; espera su resultado y revisa los registros si falla.

La guía de descarga y uso desde el teléfono está en [GUIA_ANDROID.md](GUIA_ANDROID.md). La prueba física de Termux ARM64 se registra por separado de CI Linux.
