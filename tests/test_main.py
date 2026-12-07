# -*- coding: utf-8 -*-
from tkinter import TclError

import pytest

import models.setting
from controllers import FindErrorsController, SettingController
from main import Main
from models import File


@pytest.fixture
def app(tmp_path, monkeypatch):
    # File reads and writes "setting.config" in the working directory.
    monkeypatch.chdir(tmp_path)
    try:
        app = Main()
    except TclError:
        pytest.skip("Tk needs a display")
    app.withdraw()
    yield app
    app.destroy()


def open_screen(app, controller):
    app._Main__run_object(controller)
    return app._Main__main


def test_screens_use_the_columns_saved_after_startup(app):
    columns = {**File().get_data("columns"), "nota": "Folio"}
    File().set_data({"columns": columns})

    screen = open_screen(app, FindErrorsController)

    assert screen.model._columns["nota"] == "Folio"


def test_column_changed_in_the_configuration_screen_applies_to_the_next_screen(app, monkeypatch):
    monkeypatch.setattr(models.setting.messagebox, "showinfo", lambda *args: None)
    settings = open_screen(app, SettingController)
    settings.interface.c_nota.delete(0, "end")
    settings.interface.c_nota.insert(0, "Folio")

    settings.update()
    screen = open_screen(app, FindErrorsController)

    assert screen.model._columns["nota"] == "Folio"


def test_configuration_shows_the_sheet_saved_after_startup(app):
    File().set_data({"sheet_data": {"sheet_name": "Ventas", "start_header": 3}})

    screen = open_screen(app, SettingController)

    assert screen.interface.get_sheet_data() == {"sheet_name": "Ventas", "start_header": 3}
