# Operación en Termux

## Requisitos

Android con Termux actualizado, arquitectura ARM64 objetivo, Python >=3.10 y acceso a sus repositorios `pkg`. No se necesita root ni entorno de escritorio. El código y su `.venv` deben estar dentro del almacenamiento privado de Termux (HOME). El almacenamiento compartido puede impedir ejecutar archivos, crear enlaces o preservar permisos.

`install.sh` usa `pkg install python python-pip git gh tmux openssh`. No modifica repositorios Git vecinos ni configuración global Git/SSH. Si falla la conexión a paquetes, revisa la red y el mirror de Termux antes de reintentar. No sustituyas pip administrado por `pip install --upgrade pip`.

## Flujo de comprobación física

1. Clona este repositorio privado tras autenticar tu acceso y ejecuta `bash install.sh`.
2. Ejecuta `gribo-dev --version` y `gribo-dev --doctor`; comprueba `aarch64`, SQLite y herramientas disponibles.
3. Crea `~/projects/demo`, abre con `gribo-dev ~/projects/demo`, crea `main.py`, escribe `print('hola Android')` y guarda.
4. Ejecuta `python main.py` y comprueba salida/código 0. Ejecuta `python -m compileall .`.
5. Abre dos archivos, edita, cambia de pestaña, cancela un cierre con cambios y verifica ambos buffers.
6. Gira el teléfono; verifica 40×24 y 120×40 aproximadamente, teclado virtual abierto/cerrado, botones, paleta, scroll y paneles plegados.
7. Ejecuta un programa que espere `input()` y envía texto desde el campo de comandos. Cancela un proceso largo y comprueba que termina.
8. Abre `Shell`, verifica tmux y su retorno con Ctrl+B, D. Dentro ejecuta `gh auth status`, un REPL y SSH hacia un servidor de prueba propio; verifica redimensionado y teclas.
9. Clona un repositorio de prueba nuevo; prueba `git status`, commit local y push a una rama de prueba autorizada. Nunca uses otro repositorio de producción para este ensayo.
10. En un clon desechable ejecuta actualización y desinstalación; comprueba que proyectos y SQLite sobreviven y el launcher se retira.

Registra modelo, Android, versión/fuente de Termux, Python, arquitectura, teclado/IME, dimensiones y resultados. Esta matriz sigue pendiente hasta disponer de un dispositivo.

## Diagnóstico

`bash scripts/doctor.sh` imprime capacidades, versiones y arquitectura sin leer tokens. Falta de tmux solo afecta a `Shell`; el editor y el ejecutor por líneas siguen disponibles. Falta de Git impide clonar. Falta de gh no impide Git autenticado por otros medios. Falta de Tree-sitter no afecta a la edición base.

Si un proyecto requiere una biblioteca binaria de escritorio, busca primero un paquete compatible de Termux. GRIBO no garantiza que todos los proyectos de GitHub puedan compilar en Android. Si Android finaliza Termux, los buffers no guardados se pierden: guarda con frecuencia.

Referencias: [TextArea y dependencia opcional de sintaxis](https://textual.textualize.io/widgets/text_area/), [gestión de paquetes de Termux](https://github.com/termux/termux-packages/wiki/Package-Management).
