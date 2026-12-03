# GRIBO DEV

Entorno de desarrollo en terminal para Android con Termux. Versión **0.1.0**, licencia MIT; el repositorio se mantiene privado durante su preparación inicial.

Desarrolla desde el teléfono: abre proyectos locales, clona repositorios, edita varios archivos, guarda cambios y ejecuta herramientas de compilación o programas sin salir del entorno de terminal.

## Instalación en Termux

Usa una instalación actual de Termux y guarda el repositorio en su directorio HOME, no en almacenamiento compartido de Android: allí los permisos ejecutables y los enlaces simbólicos pueden no funcionar.

```bash
pkg update
pkg install git gh
gh auth login
gh repo clone zentaker/gribo-dev
cd gribo-dev
bash install.sh
gribo-dev
```

Mientras el repositorio sea privado necesitas acceso a `zentaker/gribo-dev`. También puedes usar `git clone https://github.com/zentaker/gribo-dev.git` si Git ya está autenticado, o clonar mediante SSH con una clave autorizada.

El instalador instala Python, pip, Git, GitHub CLI, tmux y OpenSSH desde `pkg` cuando está disponible. Crea un entorno virtual local, instala dependencias Python sin exigir compilación nativa y enlaza `gribo-dev` en `$PREFIX/bin` (Termux) o `~/.local/bin` (Linux). No actualiza el pip administrado por Termux. Python mínimo: 3.10.

```bash
gribo-dev ~/projects/mi-app
gribo-dev --doctor
bash scripts/doctor.sh
bash update.sh
bash uninstall.sh
```

No se requieren root, Docker, proot, X11 ni servidor gráfico. Las rutas se resuelven desde HOME, XDG, PREFIX y la carpeta del proyecto. La configuración se conserva al desinstalar. Si eliges `GRIBO_BIN_DIR` durante la instalación, usa el mismo valor para actualizar o desinstalar. No muevas el clon instalado: desinstala y vuelve a instalar en su nueva ubicación.

## Uso

La barra superior contiene botones para usar con ratón o toque enviado por Termux. En pantallas estrechas se desplaza horizontalmente; la paleta permite encontrar todas las acciones. El explorador se oculta inicialmente por debajo de 80 columnas y puede desplegarse cuando lo necesites. El panel de comandos empieza oculto en terminales de menos de 26 filas.

| Acción | Atajo |
| --- | --- |
| Paleta de comandos | Ctrl+P |
| Abrir / crear archivo | Ctrl+O / Ctrl+N |
| Guardar / cerrar archivo | Ctrl+S / Ctrl+W |
| Mostrar explorador / terminal | Ctrl+B / Ctrl+J |
| Foco en comando | Ctrl+R |
| Detener proceso | Ctrl+C |
| Salir con protección de cambios | Ctrl+Q |

Usa la fila de teclas adicionales de Termux para Ctrl, Tab, Esc y flechas. Tab cambia el foco entre controles; dentro del editor inserta sangría (Shift+Tab deshace sangría). Ctrl+P abre la paleta aun estando en el editor. La interacción táctil depende de cómo Termux traduzca gestos a eventos de terminal; selección de texto, teclado virtual e IME requieren validación en dispositivo.

**Archivos:** selecciona un archivo del árbol o introduce una ruta del proyecto. Las pestañas conservan los buffers al cambiar entre ellas. El estado muestra `●` si el buffer activo está modificado. Guardar es atómico y rechaza cambios externos; si hay conflicto, conserva tu texto y compara con la versión externa antes de cerrar/reabrir. Los archivos nuevos se crean exclusivamente en un directorio existente. Los enlaces que salgan del proyecto se rechazan. Se admiten archivos UTF-8 de hasta 2 MiB y se conservan saltos LF/CRLF y permisos. No hay autosave ni recuperación de buffers tras cierre forzoso de Android.

**Proyectos:** `Proyecto` cambia la carpeta; recuerda la última en SQLite. `Clonar` solicita `owner/repo`, URL HTTPS o `git@github.com:owner/repo.git` y una carpeta destino que no exista. No ejecuta código del proyecto al abrirlo o clonarlo.

**Ejecutar y compilar:** escribe un comando y pulsa Enter. Se ejecuta en la raíz del proyecto; se muestra salida, error combinado y código de terminación. Durante la ejecución, el mismo campo envía líneas a stdin. Ctrl+C o `Detener` cancela el grupo de procesos en POSIX. Solo hay un comando activo. Guarda antes de ejecutar: los comandos leen los archivos en disco.

```bash
python main.py
python -m compileall src
python -m pytest
make
git status
git add src && git commit -m "Implementar función"
git pull --ff-only
git push
```

Instala el compilador o runtime de cada proyecto con las herramientas adecuadas de Termux (`pkg install clang make`, por ejemplo). GRIBO DEV orquesta herramientas instaladas; no traduce dependencias de escritorio a Android.

**Terminal interactiva:** el panel inferior es un ejecutor de comandos por líneas, con salida acotada a 1500 líneas; no emula una PTY/VT completa. Para shells persistentes, REPL, `ssh`, autenticación `gh`, editores y programas que requieren TTY, pulsa `Shell`. Textual cede la terminal real a tmux. Fuera de tmux se crea/reutiliza una sesión por proyecto; Ctrl+B, D la separa y vuelve al editor. Dentro de tmux se abre una ventana nueva; vuelve a la ventana de GRIBO con los atajos de tmux. El prefijo Ctrl+B de tmux tiene prioridad sobre el atajo del explorador: usa el botón o la paleta.

**GitHub y SSH:** autentica con `gh auth login` en la shell y, para Git HTTPS, ejecuta `gh auth setup-git`. Para SSH utiliza `ssh-keygen` y añade tu clave pública a GitHub; verifica la huella del servidor. GRIBO no guarda tokens ni claves en SQLite. Operaciones que pidan autenticación interactiva deben hacerse en `Shell`.

## Desarrollo y pruebas

```bash
python -m venv .dev-venv
source .dev-venv/bin/activate
python -m pip install -e '.[dev]'
python -m pytest -q
python -m build
```

Textual 1.x es la línea admitida y comprobada para esta versión; una actualización mayor requiere pruebas de migración. Rich renderiza la salida como texto literal. Tree-sitter no forma parte de la instalación base: el editor funciona con números de línea y edición de texto aunque no haya bibliotecas nativas. El extra `syntax` queda disponible para desarrollo futuro; 0.1.0 no activa resaltado de sintaxis.

Consulta el [informe para el analista](docs/INFORME_ANALISTA.md), la [guía para publicar en GitHub](docs/PUBLICAR_GITHUB.md), la [guía paso a paso para Android](docs/GUIA_ANDROID.md), [arquitectura](docs/ARCHITECTURE.md), [validación y límites](docs/VALIDATION.md), [guía Termux](docs/TERMUX.md), [contribuciones](CONTRIBUTING.md) y [cambios](CHANGELOG.md).

## Estado

Primera versión funcional con pruebas automáticas de servicios y de TUI mediante Textual Pilot. La compatibilidad física con Android ARM64 está **pendiente de validación**; no se presenta como certificada. La matriz exacta está en `docs/VALIDATION.md`. Aún no incluye LSP, depurador, extensiones de VS Code, búsqueda global ni terminal VT integrada.
