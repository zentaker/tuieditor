# Informe de validación — 0.1.0

## Actualización de la versión 0.1.1

El 3 de diciembre de 2026 se completó la publicación en `zentaker/tuieditor`. La [CI del código 0.1.1](https://github.com/zentaker/tuieditor/actions/runs/47063071673) pasó en Ubuntu con Python 3.10 y 3.12: 17 pruebas correctas en cada entorno, build, análisis individual de los cuatro scripts Bash e instalación/reinstalación/desinstalación con un prefijo aislado. En Windows: 16 correctas y una omitida por POSIX; sdist y wheel 0.1.1 construidos correctamente.

Esta revisión corrige eventos tardíos al desmontar la TUI y añade una prueba de regresión. La validación Android física, tmux interactivo y SSH real sigue pendiente. Las secciones siguientes conservan la evidencia de la entrega inicial 0.1.0; la preparación de CI descrita allí ya tiene el resultado observado de esta actualización.

Fecha: 2026-12-02, zona America/Lima. Este informe distingue lo ejecutado de lo pendiente; un diseño compatible no equivale a una prueba física en Android.

## Entorno observado

- Windows AMD64, CPython 3.12.16, Textual 1.0.0, Rich 14.3.4.
- SQLite de la biblioteca estándar; Git instalado; Bash de Git for Windows para análisis sintáctico.
- Sin Tree-sitter, sin tmux y sin dispositivo Android/entorno Linux local.

## Pruebas ejecutadas

| Comprobación | Resultado |
| --- | --- |
| Suite `python -m pytest -q` | 15 correctas, 1 omitida por requerir POSIX |
| Textual Pilot en 40×24, 80×24, 120×40 | Abrir/editar/guardar, cambio de pestañas sin pérdida, panel plegable, paleta y comando con salida 0 |
| Botones con eventos de ratón simulados | Crear archivo y guardar desde la barra superior |
| Buffers modificados | Confirmación de cierre/salida, cancelar sin perder texto y cerrar descartando explícitamente |
| Cambio de proyecto | Retira pestañas anteriores, actualiza raíz y persiste última carpeta |
| Documentos | UTF-8, CRLF, rechazo de binarios/archivos grandes, guardado atómico y conflicto externo |
| Configuración | Persistencia SQLite, valores Unicode y parámetros SQL |
| Ejecutor | Salida incremental, stdin Unicode, código de salida 7, rechazo de concurrencia, cancelación y fallo de ejecutable |
| Git local | Inicializar, commit y clonación de un repositorio temporal, sin modificar otros repositorios |
| Clonación: validación | Formato owner/repo, argv sin interpolación y rechazo de destino existente/rutas no admitidas |
| Distribución | Build de sdist y wheel `py3-none-any`, instalación del wheel y diagnóstico del ejecutable |
| Scripts | `bash -n` de los cuatro scripts sin errores de sintaxis |

Los tests usan directorios temporales y SQLite aislado. Pilot simula entrada de terminal: no demuestra gestos, IME, orientación física ni renderizado en Termux real. El ejecutor se ha comprobado con procesos reales; las operaciones Git del ensayo fueron locales, sin push remoto a repositorios ajenos.

## CI preparada

`.github/workflows/test.yml` configura Python 3.10 y 3.12 sobre Ubuntu, suite completa incluyendo cancelación del grupo de procesos POSIX, build, Bash y ciclo instalar/reinstalar/desinstalar con launcher aislado. Su resultado se debe observar en GitHub Actions después de publicar; la definición de CI por sí sola no acredita que se haya ejecutado.

## Pendiente en Android ARM64

- Instalación real de paquetes `pkg` y dependencias Python en un Termux limpio, sin binarios incompatibles.
- Ejecución nativa sin root, Docker, proot, X11 ni GUI.
- Teclado virtual/IME, selección, toque, scroll horizontal de navegación y redimensionado al girar el teléfono.
- Tmux: suspensión/retorno, sesiones persistentes, prefijo dentro de tmux, REPL y programas de TTY.
- SSH contra un servidor de prueba autorizado y autenticación `gh`/Git HTTPS/SSH.
- Clonación remota privada, push autorizado y errores de red/credenciales en un dispositivo.
- Instalación, actualización `--ff-only` y desinstalación completas; conservación de configuración y proyectos.
- Consumo de memoria, autonomía, directorios grandes, suspensión y terminación de Termux por Android.

Utiliza la lista reproducible de `TERMUX.md` y registra versiones y dispositivo antes de declarar compatibilidad comprobada.
