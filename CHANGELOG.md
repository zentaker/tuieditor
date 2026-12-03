# Changelog

Este proyecto utiliza versionado semántico (SemVer).

## [0.1.1] - 2026-12-03

### Corregido

- Evitar que eventos tardíos de pestañas consulten widgets ya desmontados al cerrar la TUI.
- Comprobar por separado la sintaxis de todos los scripts Bash en CI.

### Documentación

- Distribución desde `zentaker/tuieditor` y guías de instalación pública en Termux.

## [0.1.0] - 2026-12-02

### Añadido

- TUI Textual con árbol de archivos, editor con números de línea, pestañas, navegación superior, estado, paleta y paneles plegables.
- Creación/apertura de archivos UTF-8, guardado atómico, conservación de permisos y CRLF, protección de buffers modificados y detección de conflictos externos.
- Proyectos locales y clonación Git HTTPS/SSH con destino exclusivo.
- Ejecución asíncrona, entrada por líneas, salida Rich acotada, códigos de salida y cancelación de procesos.
- Integración con terminal real mediante tmux para shell, GitHub CLI y OpenSSH.
- Configuración SQLite, diagnóstico JSON e instalador/actualizador/desinstalador Bash.
- Pruebas de servicios y TUI; CI Linux y documentación de validación Android pendiente.
