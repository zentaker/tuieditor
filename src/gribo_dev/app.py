"""Textual presentation layer; services remain independently testable."""
import asyncio
import hashlib
import os
import shutil
import subprocess
from pathlib import Path

from rich.text import Text
from textual import events, work
from textual.app import App, ComposeResult, SystemCommand
from textual.binding import Binding
from textual.containers import Horizontal, Vertical, HorizontalScroll
from textual.widgets import Button, DirectoryTree, Footer, Input, RichLog, Static, TabbedContent, TabPane, TextArea

from .config import Settings
from . import __version__
from .dialogs import Confirm, Prompt
from .files import Document, project_path
from .process import Runner
from .projects import clone_args


class ProjectTree(DirectoryTree):
    def filter_paths(self, paths):
        return [p for p in paths if p.name not in {".git", ".venv", "__pycache__", "node_modules"}]


class GriboApp(App):
    TITLE = "GRIBO DEV"
    CSS_PATH = "app.tcss"
    BINDINGS = [
        Binding("ctrl+s", "save", "Guardar", priority=True),
        Binding("ctrl+o", "open_file", "Abrir", priority=True),
        Binding("ctrl+n", "new_file", "Nuevo", priority=True),
        Binding("ctrl+w", "close_file", "Cerrar", priority=True),
        Binding("ctrl+b", "explorer", "Archivos", priority=True),
        Binding("ctrl+j", "terminal", "Terminal", priority=True),
        Binding("ctrl+r", "run_command", "Ejecutar", priority=True),
        Binding("ctrl+q", "request_quit", "Salir", priority=True),
        Binding("ctrl+c", "stop", "Detener", priority=True),
    ]

    def __init__(self, root: Path, settings: Settings | None = None):
        super().__init__()
        self.root = root.resolve()
        self.settings = settings or Settings()
        self.documents: dict[str, Document] = {}
        self.counter = 0
        self.runner = Runner()
        self.output_tail = ""
        self.theme = "textual-dark"

    def compose(self) -> ComposeResult:
        with HorizontalScroll(id="navigation"):
            for label, action in [("☰", "explorer"), ("Proyecto", "project"),
                                  ("Abrir", "open_file"), ("Nuevo", "new_file"),
                                  ("Guardar", "save"), ("Cerrar", "close_file"),
                                  ("Clonar", "clone"), ("Git", "git_status"),
                                  ("Ejecutar", "run_command"), ("Terminal", "terminal"),
                                  ("Shell", "shell"), ("Detener", "stop"),
                                  ("Comandos", "command_palette"), ("Salir", "request_quit")]:
                yield Button(label, id=f"nav-{action}")
        with Horizontal(id="workspace"):
            yield ProjectTree(self.root, id="explorer")
            with Vertical(id="main"):
                with TabbedContent(id="editors"):
                    with TabPane("Inicio", id="welcome"):
                        yield Static(f"GRIBO DEV {__version__}\n\nAbre un archivo o crea uno nuevo.\n"
                                     "Ctrl+P: paleta · Ctrl+S: guardar\n"
                                     "Ctrl+B: archivos · Ctrl+J: terminal\n\n"
                                     "Los comandos se ejecutan solo al solicitarlos.\n"
                                     "Shell abre tmux para programas interactivos.", markup=False)
                with Vertical(id="terminal"):
                    yield RichLog(id="output", max_lines=1500, markup=False, wrap=True)
                    yield Input(placeholder="$ comando / entrada al proceso activo", id="command")
        yield Static(id="status", markup=False)
        yield Footer()

    def on_mount(self):
        self.settings.set("last_project", str(self.root))
        self.query_one("#explorer").display = self.size.width >= 80
        self.query_one("#terminal").display = self.size.height >= 26
        self.update_status()

    def on_resize(self, event: events.Resize):
        self.set_class(event.size.width < 80, "compact")
        if self.is_mounted and event.size.width < 60:
            self.query_one("#explorer").display = False

    def get_system_commands(self, screen):
        yield from super().get_system_commands(screen)
        for title, action, help_text in [
            ("Abrir proyecto", self.action_project, "Cambiar carpeta local"),
            ("Clonar repositorio", self.action_clone, "GitHub owner/repo o URL"),
            ("Nuevo archivo", self.action_new_file, "Crear archivo sin sobrescribir"),
            ("Abrir archivo", self.action_open_file, "Ruta relativa al proyecto"),
            ("Guardar archivo", self.action_save, "Guardar pestaña activa"),
            ("Cerrar archivo", self.action_close_file, "Cerrar pestaña activa"),
            ("Explorador", self.action_explorer, "Plegar/desplegar archivos"),
            ("Terminal", self.action_terminal, "Plegar/desplegar salida"),
            ("Ejecutar / compilar", self.action_run_command, "Comando shell explícito"),
            ("Git status", self.action_git_status, "Estado de cambios y rama"),
            ("Shell interactiva", self.action_shell, "Tmux, SSH, gh y programas con TTY"),
            ("Detener proceso", self.action_stop, "Cancelar comando y sus hijos"),
            ("Salir", self.action_request_quit, "Comprobar cambios pendientes"),
        ]:
            yield SystemCommand(title, help_text, action)

    def active_editor(self) -> tuple[str, TextArea] | None:
        pane = self.query_one(TabbedContent).active
        if pane not in self.documents:
            return None
        return pane, self.query_one(f"#{pane}", TabPane).query_one(TextArea)

    def dirty(self) -> bool:
        return any(self.query_one(f"#{key}", TabPane).query_one(TextArea).text != doc.text
                   for key, doc in self.documents.items())

    def update_status(self):
        # Tab activation can remain queued while the screen is being unmounted.
        if not self.query("#editors") or not self.query("#status"):
            return
        active = self.active_editor()
        label = str(self.root)
        if active:
            key, editor = active
            row, column = editor.cursor_location
            mark = "● " if editor.text != self.documents[key].text else ""
            label = f"{mark}{self.documents[key].path.relative_to(self.root)} | {row + 1}:{column + 1} | UTF-8"
        state = "EN EJECUCIÓN" if self.runner.busy else "Listo"
        self.query_one("#status", Static).update(f" GRIBO DEV | {label} | {state}")

    def on_text_area_changed(self, event: TextArea.Changed):
        self.update_status()

    def on_text_area_selection_changed(self, event: TextArea.SelectionChanged):
        self.update_status()

    def on_tabbed_content_tab_activated(self, event):
        self.update_status()

    async def on_button_pressed(self, event: Button.Pressed):
        if event.button.id and event.button.id.startswith("nav-"):
            await self.run_action(event.button.id.removeprefix("nav-"))

    async def on_directory_tree_file_selected(self, event: DirectoryTree.FileSelected):
        await self.open_path(event.path)

    async def open_path(self, path: Path):
        try:
            path = project_path(self.root, path)
            tabs = self.query_one(TabbedContent)
            for key, doc in self.documents.items():
                if doc.path == path:
                    tabs.active = key
                    self.query_one(f"#{key}").query_one(TextArea).focus()
                    return
            doc = Document.open(path)
            self.counter += 1
            key = f"file-{self.counter}"
            # Plain TextArea remains usable without native Tree-sitter libraries.
            editor = TextArea(doc.text, show_line_numbers=True, soft_wrap=False, tab_behavior="indent")
            self.documents[key] = doc
            await tabs.add_pane(TabPane(str(path.relative_to(self.root)), editor, id=key))
            tabs.active = key
            editor.focus()
            self.update_status()
        except (OSError, ValueError, UnicodeError) as exc:
            self.notify(str(exc), severity="error")

    def action_open_file(self):
        def chosen(value):
            if value:
                self.run_worker(self.open_path(self.root / value))
        self.push_screen(Prompt("Abrir archivo (ruta del proyecto)"), chosen)

    def action_new_file(self):
        def chosen(value):
            if value:
                try:
                    path = project_path(self.root, value)
                    # Require existing parent; exclusive mode prevents data loss.
                    with path.open("x", encoding="utf-8"):
                        pass
                    self.query_one(ProjectTree).reload()
                    self.run_worker(self.open_path(path))
                except (OSError, ValueError) as exc:
                    self.notify(str(exc), severity="error")
        self.push_screen(Prompt("Nuevo archivo (el directorio padre debe existir)"), chosen)

    def action_save(self):
        active = self.active_editor()
        if active:
            key, editor = active
            try:
                # Recheck containment in case a directory became a symlink.
                if project_path(self.root, self.documents[key].path) != self.documents[key].path:
                    raise ValueError("La ruta cambió desde que se abrió.")
                self.documents[key].save(editor.text)
                self.notify("Archivo guardado")
                self.update_status()
            except (OSError, ValueError) as exc:
                self.notify(str(exc), severity="error")

    @work
    async def action_close_file(self):
        active = self.active_editor()
        if active:
            key, editor = active
            if editor.text != self.documents[key].text:
                if not await self.push_screen_wait(Confirm("Hay cambios sin guardar. ¿Descartarlos?")):
                    return
            await self.query_one(TabbedContent).remove_pane(key)
            del self.documents[key]
            self.update_status()

    @work
    async def action_project(self):
        value = await self.push_screen_wait(Prompt("Carpeta del proyecto", str(self.root)))
        if not value:
            return
        path = Path(value).expanduser()
        if not path.is_absolute():
            path = self.root / path
        await self.switch_project(path)

    async def switch_project(self, path: Path):
        if self.runner.busy:
            self.notify("Detén el comando antes de cambiar proyecto.", severity="warning")
            return
        if not path.is_dir():
            self.notify("La carpeta no existe.", severity="error")
            return
        if self.dirty() and not await self.push_screen_wait(Confirm("¿Descartar los cambios y cambiar proyecto?")):
            return
        for key in list(self.documents):
            await self.query_one(TabbedContent).remove_pane(key)
            del self.documents[key]
        self.root = path.resolve()
        tree = self.query_one(ProjectTree)
        tree.path = self.root
        tree.reload()
        self.settings.set("last_project", str(self.root))
        self.update_status()

    @work
    async def action_clone(self):
        if self.runner.busy:
            self.notify("Ya hay un comando en ejecución.", severity="warning")
            return
        source = await self.push_screen_wait(Prompt("Clonar: owner/repo o URL HTTPS/SSH"))
        if not source:
            return
        target = await self.push_screen_wait(Prompt("Carpeta destino (nueva)"))
        if not target:
            return
        destination = Path(target).expanduser()
        if not destination.is_absolute():
            destination = self.root / destination
        destination = destination.resolve()
        try:
            args = clone_args(source, destination)
            if await self.execute(args) == 0:
                await self.switch_project(destination)
        except (ValueError, OSError, RuntimeError) as exc:
            self.notify(str(exc), severity="error")

    def action_explorer(self):
        panel = self.query_one("#explorer")
        panel.display = not panel.display

    def action_terminal(self):
        panel = self.query_one("#terminal")
        panel.display = not panel.display
        if panel.display:
            self.query_one("#command", Input).focus()

    def action_run_command(self):
        self.query_one("#terminal").display = True
        self.query_one("#command", Input).focus()

    async def on_input_submitted(self, event: Input.Submitted):
        if event.input.id != "command" or not event.value.strip():
            return
        event.input.value = ""
        if self.runner.busy:
            try:
                await self.runner.send(event.value)
            except (RuntimeError, OSError) as exc:
                self.notify(str(exc), severity="error")
        else:
            self.run_worker(self.execute(event.value))

    def write_output(self, text: str):
        # Buffer partial lines, cap unterminated lines, and render as literal text.
        self.output_tail += text.replace("\r", "")
        while "\n" in self.output_tail or len(self.output_tail) > 4096:
            if "\n" in self.output_tail:
                line, self.output_tail = self.output_tail.split("\n", 1)
            else:
                line, self.output_tail = self.output_tail[:4096], self.output_tail[4096:]
            self.query_one(RichLog).write(Text(line))

    async def execute(self, command):
        self.query_one("#terminal").display = True
        self.query_one(RichLog).write(Text(f"$ {command if isinstance(command, str) else ' '.join(command)}"))
        try:
            # State is acquired synchronously by Runner before spawning the process.
            task = asyncio.create_task(self.runner.run(command, self.root, self.write_output))
            await asyncio.sleep(0)
            self.update_status()
            code = await task
            if self.output_tail:
                self.query_one(RichLog).write(Text(self.output_tail))
                self.output_tail = ""
            self.query_one(RichLog).write(Text(f"[salida {code}]"))
            return code
        except (OSError, RuntimeError) as exc:
            self.notify(str(exc), severity="error")
            return -1
        finally:
            self.update_status()

    def action_git_status(self):
        if not self.runner.busy:
            self.run_worker(self.execute(["git", "status", "--short", "--branch"]))

    async def action_stop(self):
        await self.runner.stop()

    @work(thread=True)
    def action_shell(self):
        if os.name != "posix" or not shutil.which("tmux"):
            self.call_from_thread(self.notify, "La shell interactiva requiere tmux en Termux/Linux.")
            return
        if self.runner.busy:
            self.call_from_thread(self.notify, "Detén el comando antes de abrir la shell.")
            return
        session = "gribo-" + hashlib.sha256(str(self.root).encode()).hexdigest()[:12]
        # Suspend Textual so tmux receives the real terminal, resize, touch and control keys.
        try:
            with self.suspend():
                if os.environ.get("TMUX"):
                    subprocess.run(["tmux", "new-window", "-c", str(self.root)], check=True)
                else:
                    subprocess.run(["tmux", "new-session", "-A", "-s", session,
                                    "-c", str(self.root)], check=True)
        except (OSError, subprocess.CalledProcessError, RuntimeError) as exc:
            self.call_from_thread(self.notify, str(exc), severity="error")

    @work
    async def action_request_quit(self):
        if self.dirty() or self.runner.busy:
            if not await self.push_screen_wait(Confirm("¿Salir descartando cambios y deteniendo el comando activo?")):
                return
        await self.runner.stop()
        self.exit()

    async def action_quit(self):
        # Route framework quit commands through the same unsaved-change guard.
        self.action_request_quit()

    async def on_unmount(self):
        await self.runner.stop()
        self.settings.close()
