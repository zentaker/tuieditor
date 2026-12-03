# Instrucciones para colaboradores y agentes

- Trabaja exclusivamente en este repositorio. No cambies repositorios vecinos ni configuración Git global.
- Mantén la instalación nativa en Termux ARM64 sin root, Docker, proot, X11 ni GUI.
- Python >=3.10; dependencias base puramente Python. Tree-sitter y cualquier extensión compilada deben ser opcionales y tener alternativa funcional.
- No uses rutas de una máquina concreta. Respeta HOME, XDG_CONFIG_HOME y PREFIX.
- Separa widgets (`app.py`, `dialogs.py`) de servicios (`files.py`, `process.py`, `projects.py`, `config.py`).
- Nunca ejecutes tareas de un repositorio automáticamente al abrirlo. Git y herramientas externas reciben argv salvo comandos escritos explícitamente por el usuario.
- No pierdas buffers sin confirmación. Mantén guardado atómico y detección de modificaciones externas.
- No guardes tokens, contraseñas o claves en SQLite, registros ni pruebas.
- Antes de entregar: `python -m pytest -q`, `python -m build`, `bash -n install.sh update.sh uninstall.sh scripts/doctor.sh`. Para cambios POSIX ejecuta las pruebas también en Linux.
- Documenta el entorno de cada prueba y distingue pruebas de escritorio de validación física en Android. No declares que CI pasó sin observar su resultado.
- Usa SemVer. Actualiza `pyproject.toml`, `src/gribo_dev/__init__.py` y CHANGELOG.md al cambiar versión. Los tags siguen `vMAJOR.MINOR.PATCH`.
- No publiques el repositorio como público sin una instrucción explícita del propietario.
