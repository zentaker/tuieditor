# Informe de implementación de GRIBO DEV

Fecha de revisión: 3 de diciembre de 2026, America/Lima. Versión funcional actual: 0.1.1. Destinatarios: analista de sistemas, responsable del proyecto y persona que realizará la validación en Android.

## Validación posterior a la publicación

El código y las guías están publicados en [zentaker/tuieditor](https://github.com/zentaker/tuieditor). La versión 0.1.1 corrige una condición de cierre detectada por CI: un evento de pestaña tardío intentaba actualizar widgets ya desmontados. Se añadió una prueba de regresión y la pantalla de inicio obtiene la versión del paquete.

La [ejecución de CI del código 0.1.1](https://github.com/zentaker/tuieditor/actions/runs/47063071673) finalizó correctamente sobre Ubuntu con Python 3.10 y 3.12. En cada entorno pasaron las 17 pruebas, incluidas las de procesos POSIX, la construcción del paquete y el ciclo de instalar/reinstalar/desinstalar. Windows obtuvo 16 correctas y una omitida por requerir POSIX. Todos los scripts Bash se analizaron individualmente. Estos resultados amplían la evidencia inicial descrita abajo; no sustituyen la validación física de Termux ARM64.

GRIBO DEV permite abrir un proyecto, crear y editar archivos en pestañas, guardar cambios y ejecutar comandos desde una interfaz de terminal. La primera versión funciona en pruebas automáticas de escritorio. Su aceptación como aplicación nativa para Termux ARM64 requiere completar la validación en un teléfono real.

El destino de distribución elegido por el propietario es `zentaker/tuieditor`, un repositorio público con licencia MIT para este código. La incorporación conserva como antecesor el commit inicial del repositorio de destino. El nombre del paquete y el comando continúan siendo `gribo-dev`.

## Objetivo y alcance entregado

El producto busca permitir desarrollo desde Android sin computadora durante el uso cotidiano. Su interfaz toma como referencia la organización de un editor de escritorio: explorador lateral, editor central, pestañas, comandos inferiores, navegación y estado. La ejecución de herramientas externas permite trabajar con proyectos de distintos lenguajes siempre que sus runtimes, compiladores y dependencias estén disponibles en Termux.

El alcance de 0.1.0 es un editor y entorno de ejecución funcional. No incluye el catálogo de funciones ni las extensiones de VS Code. La compilación se realiza mediante comandos del usuario, como `python -m compileall .` o `make`; no hay un compilador universal incorporado.

## Matriz de funciones implementadas

| Área | Comportamiento entregado | Implementación y alcance |
| --- | --- | --- |
| Inicio | Comando `gribo-dev`, carpeta opcional, versión y diagnóstico | `cli.py`; recuerda el último proyecto o usa la carpeta actual |
| Explorador | Árbol lateral y apertura de archivos | `ProjectTree` en `app.py`; excluye `.git`, `.venv`, `node_modules` y `__pycache__` |
| Editor | Edición de texto, números de línea y sangría | `TextArea`; UTF-8, hasta 2 MiB por archivo; sin resaltado de sintaxis activo |
| Pestañas | Varios buffers abiertos y selección del archivo activo | `TabbedContent`; cambiar de pestaña conserva el texto en memoria |
| Archivos nuevos | Creación exclusiva sin sobrescribir | Directorio padre existente; creación de carpetas, renombrado y borrado se realizan mediante comandos externos |
| Guardado | Escritura temporal, sincronización y reemplazo atómico | `files.py`; conserva permisos básicos y terminación LF/CRLF; detecta cambios externos con SHA-256 |
| Protección de trabajo | Confirmación al cerrar, salir o cambiar de proyecto con cambios | Diálogos en `dialogs.py`; no hay autosave ni recuperación después de cierre forzoso |
| Proyectos locales | Cambiar carpeta y persistir la última ubicación | `app.py` y SQLite |
| Clonación | Solicitar origen y destino nuevo, ejecutar Git y abrir el proyecto si tiene éxito | `projects.py`; owner/repo, HTTPS o SSH de GitHub; no sobrescribe destinos existentes |
| Git | Botón de estado y ejecución de comandos Git | No hay pantallas dedicadas de diff, staging, commit o pull requests; se usan comandos o la shell |
| Comandos | Ejecución asíncrona en la raíz del proyecto | `process.py`; stdout/stderr combinados, stdin por líneas, código de salida y un proceso activo |
| Cancelación | Detener el comando activo | Grupo de procesos en POSIX; implementación alternativa con `taskkill` en Windows para pruebas |
| Terminal inferior | Registro de salida y campo de comando/entrada | Rich; hasta 1500 líneas; no es un emulador completo de terminal VT/PTY |
| Shell interactiva | Entregar el terminal real a tmux | Sesión por proyecto o ventana nueva si ya se está dentro de tmux; requiere validación POSIX y Android |
| GitHub CLI y SSH | Disponibles como herramientas de la shell | No se implementó un cliente SSH propio ni se abre un servidor SSH automáticamente |
| Interfaz | Barra superior, estado, paleta y tema oscuro | Controles de Textual; atajos y botones para eventos de ratón/toque transmitidos por el emulador |
| Tamaños de pantalla | Paneles plegables y ajustes por columnas y filas | Explorador inicialmente oculto por debajo de 80 columnas; terminal inicialmente oculto por debajo de 26 filas |
| Configuración | Persistencia local de la última carpeta | SQLite, tabla `settings`; sin tokens ni claves en esta base |
| Distribución | Paquete Python, instalación, actualización y desinstalación | `pyproject.toml`, `requirements.txt`, scripts Bash y diagnóstico JSON |
| Gobernanza | MIT, instrucciones para agentes, cambios y contribuciones | `LICENSE`, `AGENTS.md`, `CHANGELOG.md`, `CONTRIBUTING.md`; SemVer 0.1.0 |

## Arquitectura y dependencias

| Archivo | Responsabilidad |
| --- | --- |
| `src/gribo_dev/cli.py` | Entrada de línea de comandos y diagnóstico |
| `src/gribo_dev/app.py` | Composición de la TUI, acciones y coordinación de servicios |
| `src/gribo_dev/app.tcss` | Tema, dimensiones y disposición de paneles |
| `src/gribo_dev/dialogs.py` | Solicitudes de datos y confirmaciones |
| `src/gribo_dev/files.py` | Documentos, límites, rutas y guardado |
| `src/gribo_dev/projects.py` | Validación del origen y destino de clonación |
| `src/gribo_dev/process.py` | Procesos, salida, entrada y cancelación |
| `src/gribo_dev/config.py` | Ubicación y acceso a SQLite |
| `tests/test_app.py` | Pruebas de interacción con Textual Pilot |
| `tests/test_services.py` | Pruebas de documentos, SQLite, procesos y Git local |

Python mínimo: 3.10. Dependencias base: Textual `>=1.0,<2` y Rich `>=13.9,<15`; SQLite pertenece a la biblioteca estándar. Git, gh, tmux y OpenSSH se instalan mediante el gestor de paquetes del sistema.

La instalación base evita Tree-sitter y exige wheels para las dependencias Python. El extra `syntax` está declarado, pero esta versión usa el editor de texto sin activar resaltado. El wheel de GRIBO se construyó como `py3-none-any`; esto acredita que el paquete propio no contiene una extensión nativa, pero no sustituye la instalación y prueba de toda la cadena en Android.

Las rutas de ejecución se obtienen del proyecto, HOME, XDG_CONFIG_HOME y PREFIX. La aplicación no contiene rutas fijas de Windows ni exige root, Docker, proot, X11 o escritorio gráfico.

## Instalación y ciclo de mantenimiento

`install.sh` detecta `pkg`, instala herramientas de Termux, crea `.venv` junto al código y enlaza el comando global en `$PREFIX/bin` o `~/.local/bin`. Rechaza un entorno ajeno, un enlace simbólico como `.venv` y un launcher de otro origen. No actualiza el pip administrado por Termux.

`update.sh` exige un árbol Git limpio, ejecuta `git pull --ff-only` y reinstala. No tiene rollback transaccional si falla la instalación de dependencias. `uninstall.sh` retira el launcher propio y el entorno identificado con su marcador; conserva código, proyectos y SQLite. `scripts/doctor.sh` ejecuta el diagnóstico de capacidades sin leer credenciales.

Los scripts están preparados y su sintaxis fue comprobada. Su ciclo operativo completo en Termux está pendiente. La guía para publicación está en `PUBLICAR_GITHUB.md`; el procedimiento para el usuario del teléfono está en `GUIA_ANDROID.md`.

## Pruebas ejecutadas y evidencia

La suite se volvió a ejecutar el 3 de diciembre de 2026 sobre Windows AMD64, CPython 3.12.16, Textual 1.0.0 y Rich 14.3.4, sin Tree-sitter. Resultado: **15 pruebas correctas y 1 omitida**. La omitida verifica terminación de procesos hijos mediante grupos POSIX y requiere Linux o Termux.

Las pruebas de interfaz usan Textual Pilot en 40×24, 80×24 y 120×40 columnas/filas. Comprueban apertura, edición, guardado, pestañas, panel plegable, paleta, ejecución de comandos, botones simulados y confirmaciones para no perder buffers. También se comprueba cambio de proyecto y persistencia de la última carpeta.

Los servicios se comprueban con archivos y repositorios temporales: Unicode y SQLite parametrizado, CRLF, rechazo de binarios y archivos grandes, conflicto externo, validación de rutas y clonación, Git local con commit y clon, stdin, salida incremental, código 7, exclusión de concurrencia y cancelación de un proceso real.

En la entrega inicial se construyeron sdist y wheel, se instaló el wheel en un entorno limpio, se verificaron dependencias, versión y diagnóstico, y se inició la TUI de ese paquete con su CSS distribuido. En esta revisión se comprobó por separado la sintaxis de `install.sh`, `update.sh`, `uninstall.sh` y `scripts/doctor.sh` con Bash de Git for Windows.

La configuración de GitHub Actions incluye Ubuntu con Python 3.10/3.12, suite, build y ciclo de instalar/reinstalar/desinstalar. El resultado de CI debe comprobarse en GitHub Actions para el commit publicado; no se considera aprobado solo por incluir el workflow. No se realizaron pruebas remotas de push, SSH ni autenticación desde Android.

## Límites que afectan la aceptación

1. Android ARM64 y Termux real siguen pendientes de validación. Los tamaños simulados no demuestran comportamiento del teclado virtual, IME, toque ni giro físico.
2. La shell tmux y la cancelación de grupos POSIX tienen implementación, pero no se han ejecutado en el entorno Android objetivo.
3. El panel inferior procesa entrada por líneas. Para REPL, prompts de autenticación y programas que exigen TTY se utiliza `Shell`.
4. No hay autosave; si Android finaliza Termux, se pierden los buffers no guardados.
5. El guardado verifica cambios externos, pero no bloquea el archivo frente a otro proceso. Existe una ventana de carrera entre comprobación y reemplazo; no preserva ACL ni atributos extendidos.
6. La apertura y el guardado de archivos son síncronos y están limitados a 2 MiB por archivo. No hay mediciones de rendimiento, consumo energético ni carga con muchos buffers.
7. El resaltado, LSP, autocompletado semántico, depurador, búsqueda global y extensiones de VS Code no forman parte de 0.1.0.
8. La compatibilidad de un proyecto depende de sus herramientas y bibliotecas. Clonarlo no garantiza que compile en Android.

## Validación que debe dirigir el analista

| Caso | Procedimiento y criterio de aceptación |
| --- | --- |
| Acceso y distribución | Confirmar destino público zentaker/tuieditor, comprobar contenido en main y observar CI sin errores |
| Instalación limpia | En ARM64, instalar Termux desde una fuente oficial, clonar tuieditor en HOME y ejecutar `bash install.sh`; `gribo-dev --version` devuelve 0.1.0 |
| Edición real | Crear dos archivos, escribir con teclado Android, cambiar pestañas y guardar; el contenido en disco coincide |
| Protección de buffers | Editar y solicitar cerrar/salir; cancelar conserva el texto; descartar solo actúa con confirmación |
| Ejecución | Ejecutar un programa Python desde el panel; muestra salida y código 0; enviar entrada y cancelar un proceso largo |
| Adaptación móvil | Probar vertical/horizontal, teclado abierto/cerrado, paleta y botones; editor accesible sin controles bloqueados |
| Shell | Entrar y volver desde tmux; ejecutar un REPL y comprobar redimensionado y teclas |
| GitHub y SSH | Con una cuenta autorizada, clonar un repositorio de prueba privado, realizar commit/push de prueba y usar SSH hacia servidor de prueba |
| Mantenimiento | En clon desechable, actualizar y desinstalar; conservar proyectos/configuración y retirar solo el launcher propio |

Cada ensayo debe registrar modelo, Android, fuente/versión de Termux, arquitectura, Python, teclado/IME, dimensiones, resultado y error reproducible si lo hay. El hito siguiente es una validación controlada en dispositivo, seguida de correcciones antes de declarar soporte Android comprobado.

## Documentos de entrega

- `README.md`: propósito, instalación, uso y limitaciones generales.
- `PUBLICAR_GITHUB.md`: repositorio de destino, push y comprobación del resultado.
- `GUIA_ANDROID.md`: instrucciones para quien instala y utiliza la TUI en el teléfono.
- `ARCHITECTURE.md`: diseño y decisiones técnicas.
- `VALIDATION.md`: resultados de la entrega inicial y matriz pendiente.
- `TERMUX.md`: operación y lista de validación física.
- `AGENTS.md`, `CHANGELOG.md`, `CONTRIBUTING.md` y `LICENSE`: mantenimiento, versión y condiciones de uso.
