from textual.app import ComposeResult
from textual.containers import Vertical, Horizontal
from textual.screen import ModalScreen
from textual.widgets import Button, Input, Label


class Prompt(ModalScreen[str | None]):
    BINDINGS = [("escape", "cancel", "Cancelar")]

    def __init__(self, title: str, value: str = ""):
        super().__init__()
        self.prompt_title, self.value = title, value

    def compose(self) -> ComposeResult:
        with Vertical(id="dialog"):
            yield Label(self.prompt_title, markup=False)
            yield Input(self.value, id="answer")
            with Horizontal():
                yield Button("Aceptar", id="ok", variant="primary")
                yield Button("Cancelar", id="cancel")

    def on_mount(self):
        self.query_one(Input).focus()

    def on_input_submitted(self, event: Input.Submitted):
        self.dismiss(event.value)

    def on_button_pressed(self, event: Button.Pressed):
        self.dismiss(self.query_one(Input).value if event.button.id == "ok" else None)

    def action_cancel(self):
        self.dismiss(None)


class Confirm(ModalScreen[bool]):
    BINDINGS = [("escape", "cancel", "Cancelar")]

    def __init__(self, question: str):
        super().__init__()
        self.question = question

    def compose(self) -> ComposeResult:
        with Vertical(id="dialog"):
            yield Label(self.question, markup=False)
            with Horizontal():
                yield Button("Descartar / salir", id="yes", variant="error")
                yield Button("Cancelar", id="no", variant="primary")

    def on_button_pressed(self, event: Button.Pressed):
        self.dismiss(event.button.id == "yes")

    def action_cancel(self):
        self.dismiss(False)
