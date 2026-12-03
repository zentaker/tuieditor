# Instalar y usar GRIBO DEV en Android con Termux

Esta guía está dirigida a la persona que utilizará el teléfono. Necesita acceso al repositorio `zentaker/gribo-dev` una vez que su propietario lo haya publicado. Al ser privado, su cuenta debe estar invitada y haber aceptado la invitación. El soporte físico de Android ARM64 está en fase de validación: registra y comunica cualquier error siguiendo el apartado de diagnóstico.

## Instalar Termux

Instala Termux desde una fuente indicada en su [repositorio oficial](https://github.com/termux/termux-app#installation), como F-Droid o las publicaciones oficiales de GitHub. Mantén Termux y sus complementos en la misma fuente para evitar incompatibilidades de firmas. No necesitas instalar X11, un escritorio, proot, Docker ni obtener root.

Abre Termux, espera que termine su configuración inicial y ejecuta:

```bash
pkg update
pkg upgrade
pkg install git gh
```

Acepta las confirmaciones del gestor de paquetes cuando corresponda y mantén conexión a Internet.

## Autenticar y descargar el proyecto privado

```bash
gh auth login --hostname github.com --git-protocol https --web
gh auth setup-git
gh api user --jq .login
```

Termux mostrará un código temporal y un enlace. Abre ese enlace en el navegador del teléfono, inicia sesión con tu cuenta autorizada e introduce el código. Después vuelve a Termux. El último comando debe mostrar tu usuario de GitHub.

Guarda el código en el HOME privado de Termux. No lo instales en Descargas ni en `/sdcard`: el entorno virtual y el launcher necesitan permisos y enlaces del sistema de archivos de Termux.

```bash
cd ~
gh repo clone zentaker/gribo-dev
cd gribo-dev
bash install.sh
```

El instalador obtiene Python, pip, Git, gh, tmux y OpenSSH mediante `pkg`, crea un entorno virtual e instala el comando `gribo-dev`. No cierres Termux durante la instalación. Si muestra un error, detente y conserva el mensaje; no lo sustituyas por comandos que requieran root.

## Comprobar la instalación y abrir la TUI

```bash
gribo-dev --version
gribo-dev --doctor
mkdir -p ~/projects/demo-gribo
gribo-dev ~/projects/demo-gribo
```

La versión esperada es `0.1.0`. El diagnóstico informa de arquitectura, Python, SQLite y herramientas. Es normal que `tree_sitter_optional` sea `false`: no es necesario para editar en esta versión. La arquitectura ARM64 suele identificarse como `aarch64`.

Para abrir la aplicación en otra ocasión, escribe `gribo-dev`. Para escoger una carpeta concreta, escribe `gribo-dev ~/projects/demo-gribo`.

## Crear y ejecutar el primer programa

1. Pulsa `Nuevo` en la barra superior. Si no puedes usar el botón, abre la paleta con Ctrl+P y busca `Nuevo archivo`.
2. Introduce `main.py` y acepta. El archivo aparece en una pestaña.
3. Escribe este contenido:

```python
print("Hola desde GRIBO DEV en Android")
```

4. Pulsa `Guardar` o Ctrl+S. Se ejecuta siempre el contenido guardado en disco.
5. Pulsa `Ejecutar` o Ctrl+R. En el campo inferior escribe y pulsa Enter:

```bash
python main.py
```

6. La salida esperada es `Hola desde GRIBO DEV en Android` y `[salida 0]`.

Para comprobar compilación de Python escribe en el mismo campo:

```bash
python -m compileall .
```

Puedes crear otro archivo y cambiar de pestaña sin perder el buffer. Para compilar C, usar Node.js u otros lenguajes, instala antes sus herramientas compatibles con Termux; el editor no instala automáticamente las dependencias de cada proyecto.

## Controles útiles en el teléfono

| Acción | Control |
| --- | --- |
| Buscar acciones | Ctrl+P |
| Guardar | Ctrl+S |
| Abrir archivo por ruta | Ctrl+O |
| Crear archivo | Ctrl+N |
| Cerrar archivo | Ctrl+W |
| Ocultar o mostrar explorador | Ctrl+B o botón ☰ |
| Ocultar o mostrar panel inferior | Ctrl+J |
| Escribir un comando | Ctrl+R |
| Detener el proceso activo | Ctrl+C o botón Detener |
| Salir | Ctrl+Q o botón Salir |

Usa la fila de teclas adicionales de Termux para Ctrl, Esc, Tab y flechas. La traducción de toques y gestos depende de Termux: si un control no responde al toque, usa Tab/flechas/Enter o la paleta. En vertical puede empezar oculto el explorador; en terminales con pocas filas también puede empezar oculto el panel inferior. Puedes desplegarlos manualmente. Guarda antes de cerrar Termux o cambiar de aplicación durante mucho tiempo.

## Abrir otro repositorio y utilizar una shell

`Proyecto` abre una carpeta local existente. `Clonar` solicita un origen como `usuario/proyecto` y una carpeta destino nueva; debes tener acceso si es privado. Para crear una carpeta de trabajo fuera de la TUI utiliza `mkdir -p ~/projects/nombre`.

El panel inferior ejecuta un comando a la vez y permite enviar líneas al proceso activo. No mantiene una shell persistente entre comandos: utiliza `cd subcarpeta && comando` cuando lo necesites. Si cambias archivos por Git o desde otra herramienta, reabre las pestañas afectadas y comprueba sus cambios antes de guardar.

Para autenticación, REPL, SSH y programas interactivos, pulsa `Shell`. Se abre tmux usando la terminal real. Fuera de una sesión tmux previa, pulsa Ctrl+B, suelta ambas teclas y después pulsa D para separar la sesión y regresar al editor. Si ya estabas dentro de tmux, GRIBO crea otra ventana: vuelve a la ventana del editor con el selector de tmux. El prefijo Ctrl+B de tmux tiene prioridad sobre el atajo del explorador; dentro de tmux usa el botón ☰ o la paleta.

## Actualizar y desinstalar

Sal de la TUI antes de actualizar. En Termux:

```bash
cd ~/gribo-dev
bash update.sh
```

El actualizador exige que no existan cambios locales pendientes y que la rama pueda actualizarse por avance directo. Si los hay, revisa `git status` y guárdalos en un commit o consérvalos por otro medio antes de reintentar. No descartes cambios que no entiendas.

Para retirar la aplicación:

```bash
cd ~/gribo-dev
bash uninstall.sh
```

Se conservan el código, tus proyectos y la configuración. No muevas el clon instalado: si necesitas otra ubicación, desinstala y vuelve a instalar allí.

## Resolver problemas y reportarlos

| Síntoma | Comprobación y acción |
| --- | --- |
| `Repository not found` | Confirma que el propietario ya creó el repositorio, que aceptaste la invitación y que `gh api user --jq .login` muestra la cuenta correcta |
| `gribo-dev: command not found` | Comprueba que `install.sh` terminó sin errores. Desde `~/gribo-dev`, prueba `.venv/bin/gribo-dev --version`; si funciona, revisa el PATH que indicó el instalador |
| Error en paquetes `pkg` | Revisa red y mirror de Termux. Conserva el error exacto antes de reintentar |
| Error al instalar una dependencia Python | Envía nombre de paquete y error; no instales Tree-sitter para resolver la edición base ni actualices el pip de Termux indiscriminadamente |
| Archivo rechazado | El editor acepta UTF-8, archivos regulares de hasta 2 MiB y rutas que permanezcan dentro del proyecto |
| Conflicto al guardar | Otro proceso cambió el archivo. Conserva tu texto y compara con la versión en disco antes de cerrar o reabrir |
| Comando que exige terminal interactiva | Usa `Shell` en lugar del panel por líneas |
| Pantalla con poco espacio | Pliega explorador/terminal, prueba horizontal y ajusta el tamaño de fuente de Termux |

Adjunta la salida de `gribo-dev --doctor`, modelo del teléfono, versión Android, versión/fuente de Termux, orientación, teclado usado, pasos y mensaje de error. No adjuntes tokens, contraseñas ni claves SSH. En esta primera validación comprueba especialmente instalación completa, edición con teclado virtual, giro del teléfono, retorno desde tmux y cancelación de procesos.
