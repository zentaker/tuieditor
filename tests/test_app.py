import sys

import pytest
from textual.widgets import Input, TabbedContent

from gribo_dev.app import GriboApp
from gribo_dev.config import Settings
from gribo_dev.dialogs import Confirm


async def test_late_tab_event_after_screen_unmounted(tmp_path):
    app = GriboApp(tmp_path, Settings(tmp_path / "config.db"))
    async with app.run_test() as pilot:
        await pilot.pause()
    # Events already queued by a removed tab must not query destroyed widgets.
    app.on_tabbed_content_tab_activated(None)


@pytest.mark.parametrize("size", [(40, 24), (80, 24), (120, 40)])
async def test_edit_tabs_save_panels_palette_and_command(tmp_path, size):
    path = tmp_path / "hello.py"
    path.write_text("print('hola')\n", encoding="utf-8")
    other = tmp_path / "other.txt"
    other.write_text("otro", encoding="utf-8")
    app = GriboApp(tmp_path, Settings(tmp_path / "config.db"))
    async with app.run_test(size=size) as pilot:
        await app.open_path(path)
        await pilot.pause()
        assert app.active_editor()
        key, editor = app.active_editor()
        editor.load_text("print('edited')\n")
        await pilot.pause()
        assert app.dirty()
        await pilot.press("ctrl+s")
        await pilot.pause()
        assert path.read_text() == "print('edited')\n"
        await app.open_path(other)
        await app.open_path(path)
        assert len(app.documents) == 2
        assert app.query_one(TabbedContent).active == key
        before = app.query_one("#explorer").display
        await pilot.press("ctrl+b")
        assert app.query_one("#explorer").display != before
        await pilot.press("ctrl+p")
        await pilot.pause()
        assert app.screen.__class__.__name__ == "CommandPalette"
        await pilot.press("escape")
        assert await app.execute([sys.executable, "-c", "print('compiled output')"]) == 0
        assert not app.runner.busy


async def test_dirty_close_cancel_and_confirm(tmp_path):
    path = tmp_path / "a.txt"
    path.write_text("original")
    app = GriboApp(tmp_path, Settings(tmp_path / "config.db"))
    async with app.run_test() as pilot:
        await app.open_path(path)
        app.active_editor()[1].load_text("changed")
        await pilot.pause()
        await pilot.press("ctrl+w")
        await pilot.pause()
        assert isinstance(app.screen, Confirm)
        await pilot.press("escape")
        await pilot.pause()
        assert app.dirty()
        await pilot.press("ctrl+w")
        await pilot.pause()
        await pilot.click("#yes")
        await pilot.pause()
        assert not app.documents
        assert path.read_text() == "original"


async def test_touch_open_new_and_save(tmp_path):
    app = GriboApp(tmp_path, Settings(tmp_path / "config.db"))
    async with app.run_test(size=(100, 30)) as pilot:
        await pilot.click("#nav-new_file")
        await pilot.pause()
        app.screen.query_one(Input).value = "new.py"
        await pilot.press("enter")
        await pilot.pause()
        assert (tmp_path / "new.py").exists()
        app.active_editor()[1].load_text("print(42)\n")
        await pilot.click("#nav-save")
        assert (tmp_path / "new.py").read_text() == "print(42)\n"


async def test_quit_and_project_change_preserve_unsaved_on_cancel(tmp_path):
    path = tmp_path / "a.txt"
    path.write_text("original")
    destination = tmp_path / "next"
    destination.mkdir()
    app = GriboApp(tmp_path, Settings(tmp_path / "config.db"))
    async with app.run_test() as pilot:
        await app.open_path(path)
        app.active_editor()[1].load_text("changed")
        await pilot.pause()
        await pilot.press("ctrl+q")
        await pilot.pause()
        assert isinstance(app.screen, Confirm)
        await pilot.press("escape")
        await pilot.pause()
        assert app.dirty() and app.is_running
        await pilot.press("ctrl+s")
        await pilot.pause()
        # A clean switch is also used after successful cloning.
        await app.switch_project(destination)
        assert app.root == destination.resolve()
        assert not app.documents
        assert app.settings.get("last_project") == str(destination.resolve())
