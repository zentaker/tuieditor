# Arquitectura técnica

## Componentes

`cli.py` valida argumentos y ofrece diagnóstico sin iniciar la UI. `app.py` compone widgets y coordina servicios. `dialogs.py` implementa entradas y confirmaciones. La apariencia se distribuye como recurso `app.tcss` en el wheel.

`files.py` mantiene un documento por pestaña: ruta canónica, texto guardado, huella SHA-256 y terminador de línea. Guarda un temporal en el directorio original, fuerza escritura, conserva permisos y reemplaza atómicamente. Compara la huella anterior para rechazar modificaciones externas. No es un bloqueo entre procesos: una carrera entre comprobación y reemplazo sigue siendo posible. No preserva ACL/xattrs; los buffers no sobreviven a un cierre forzoso.

`process.py` usa asyncio sin bloquear el bucle de Textual. Acepta argv para servicios o un comando shell introducido por el usuario. Decodifica UTF-8 incrementalmente, combina stdout/stderr, permite stdin y termina el grupo POSIX en cancelación. Los comandos del panel no mantienen estado de shell entre ejecuciones: `cd ruta && comando` o utiliza tmux. El código no abre puertos ni servidores SSH automáticamente.

`projects.py` valida fuentes de clonación y destinos nuevos. Git usa su propio sistema de autenticación. Un clon fallido puede dejar una carpeta parcial: se conserva para inspección y nunca se elimina automáticamente.

`config.py` crea una tabla SQLite `settings(key TEXT PRIMARY KEY, value TEXT NOT NULL)` bajo `$XDG_CONFIG_HOME/gribo-dev` o `~/.config/gribo-dev`. Solo se persiste `last_project` en esta versión. Consultas parametrizadas; no se persisten credenciales. Futuras migraciones deben versionar el esquema antes de cambiarlo.

## UI y concurrencia

Un `TabbedContent` contiene un `TextArea` por archivo; cambiar de pestaña no reemplaza el buffer. El árbol excluye `.git`, `.venv`, `node_modules` y `__pycache__` para reducir carga. Se rechazan archivos binarios, no UTF-8 y mayores de 2 MiB. La apertura y guardado de archivos pequeños son síncronos; el límite acota el coste, pero directorios en almacenamiento lento pueden causar pausas.

Los diálogos usan workers de Textual para esperar confirmaciones. El ejecutor tiene exclusión de comandos concurrentes. La shell interactiva se abre en un worker de hilo y suspende Textual para entregar el TTY real a tmux; no depende de una emulación VT de terceros. El panel Rich es deliberadamente por líneas y no interpreta ANSI como una terminal completa. Las salidas se muestran como texto literal y se limita su historial.

Los paneles se pueden plegar. Debajo de 80 columnas el árbol empieza oculto; al estrechar a menos de 60 se oculta para proteger el editor. No se asumen píxeles de pantalla: la disposición depende de columnas y filas del emulador.

## Distribución y evolución

Setuptools produce un wheel puro `py3-none-any`; la base usa Textual 1.x/Rich, SQLite de stdlib y herramientas POSIX de Termux. El instalador exige wheels para dependencias y no instala `textual[syntax]`. El editor de texto no falla por ausencia de Tree-sitter. Los rangos de dependencias se mantienen dentro de las líneas admitidas; no constituyen un lock reproducible con hashes.

El comando global es un enlace al ejecutable del entorno local. El instalador rechaza entornos o launchers ajenos. El actualizador exige árbol limpio y `git pull --ff-only`, después reinstala. No ofrece rollback transaccional de dependencias: si falla pip, conserva el clon y muestra el error para reintentar. El desinstalador verifica el marcador y la ruta antes de retirar únicamente el entorno administrado; conserva SQLite y proyectos.

Próximas extensiones propuestas: historial de proyectos/comandos, búsqueda, perfiles de tareas con aprobación explícita, resaltado opcional y adaptador PTY. LSP, depuración y extensiones de VS Code quedan fuera de 0.1.0.
