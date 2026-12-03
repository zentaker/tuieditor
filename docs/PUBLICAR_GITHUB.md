# Publicar GRIBO DEV en GitHub

La copia entregada ya contiene un repositorio Git, la rama `main` y el tag `v0.1.0`. No ejecutes `git init` de nuevo ni crees el repositorio remoto con README, licencia u otros archivos: esos archivos ya están en el proyecto local. El propietario previsto es `zentaker` y la visibilidad solicitada es privada.

## Preparar GitHub CLI

En este equipo Windows, abre PowerShell dentro de la carpeta `outputs/gribo-dev`. La herramienta que se preparó para esta entrega puede utilizarse sin instalar otra copia:

```powershell
$gh = (Resolve-Path '../../work/gh/bin/gh.exe').Path
& $gh auth login --hostname github.com --git-protocol https --web
& $gh auth setup-git
& $gh api user --jq .login
```

Completa el inicio de sesión en el navegador con tu cuenta. El último comando debe mostrar `zentaker`; si muestra otra cuenta, detente y cambia la cuenta antes de crear el repositorio. Genera un código nuevo con este comando: el código de una sesión anterior puede haber caducado. No compartas contraseñas ni tokens por chat.

Si ya tienes `gh` instalado en PATH, puedes escribir `gh` en lugar de `& $gh`. Desde Linux o Termux se utilizan los mismos subcomandos con `gh`.

## Comprobar el nombre y crear el repositorio

```powershell
& $gh repo view zentaker/gribo-dev --json nameWithOwner,visibility,url
```

Si muestra un repositorio existente, **no continúes con la creación ni subas código a ese destino sin revisarlo**. Si la API autenticada devuelve expresamente que el repositorio no existe, crea el repositorio nuevo. Un error de conexión, permisos o autenticación no acredita disponibilidad del nombre.

```powershell
& $gh repo create zentaker/gribo-dev --private --source=. --remote=origin --push
```

`--source=.` utiliza los commits de la carpeta actual y `--push` los sube al repositorio creado. Esto evita modificar otros repositorios locales. Consulta el comportamiento de estas opciones en la [documentación oficial de GitHub CLI](https://cli.github.com/manual/gh_repo_create).

## Subir el tag y comprobar el resultado

```powershell
git push origin v0.1.0
git remote -v
& $gh repo view zentaker/gribo-dev --json nameWithOwner,visibility,url
& $gh run list --repo zentaker/gribo-dev --limit 5
```

Confirma que el remoto apunta a `zentaker/gribo-dev` y que `visibility` es `PRIVATE`. Revisa la ejecución de `Tests` en Actions; espera su resultado y corrige cualquier fallo antes de dar por validado Linux. Si aparece que Actions está deshabilitado, revisa su configuración para este repositorio. El tag inicial identifica la implementación 0.1.0; `main` también incluye la documentación de entrega posterior.

El enlace previsto, después de completar la creación, será `https://github.com/zentaker/gribo-dev`. Antes de ese paso no debe tratarse como un repositorio ya publicado.

## Dar acceso a la persona del teléfono

Mientras sea privado, invita su cuenta de GitHub desde **Settings → Collaborators** del repositorio y espera que acepte la invitación. Esa persona se autentica en Termux con su propia cuenta. No compartas tu contraseña ni tu token personal. Cambiar la visibilidad a pública es una decisión separada del propietario.

## Subir cambios posteriores

Dentro de este repositorio:

```bash
git status
git add docs README.md
git commit -m "docs: actualizar guía de uso"
git push origin main
```

Selecciona los archivos que realmente deseas incluir. No subas `.venv`, bases de datos personales, claves ni tokens. Para cambios de aplicación utiliza SemVer y sigue `AGENTS.md`; no reemplaces tags ya distribuidos.
