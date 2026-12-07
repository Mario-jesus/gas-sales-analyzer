# -*- coding: utf-8 -*-
import sys
from tkinter import TclError

import pytest

import main
import models.setting
from controllers import FindErrorsController, SettingController
from main import Main
from models import File
from pandas import DataFrame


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


@pytest.fixture
def errors(monkeypatch):
    shown = []
    monkeypatch.setattr(main.messagebox, "showerror", lambda title, message: shown.append((title, message)))
    return shown


def test_failed_action_is_reported_and_stale_results_are_cleared(app, errors, tmp_path):
    # The loaded data lacks every configured column, so "Analizar" raises KeyError.
    app._Main__run_object(FindErrorsController)
    screen = app._Main__main
    screen.df = screen.model.df = DataFrame({"Otra columna": [1]})
    screen.check_dataframe()
    screen.interface.showDataFrame(DataFrame({"Resultado anterior": [1, 2, 3]}))

    screen.interface.analyze.invoke()

    assert screen.interface.table0.model.df.empty
    assert len(errors) == 1
    title, message = errors[0]
    assert title == "Error"
    assert "No se pudo completar 'Analizar errores'." in message
    assert "KeyError" in message
    assert str(tmp_path / "errores.log") in message
    log = (tmp_path / "errores.log").read_text(encoding="utf-8")
    assert "Analizar errores" in log and "Traceback" in log and "KeyError" in log


def test_errors_are_appended_to_the_log(app, errors, tmp_path):
    for _ in range(2):
        try:
            raise ValueError("fallo de prueba")
        except ValueError:
            app.report_callback_exception(*sys.exc_info())

    assert (tmp_path / "errores.log").read_text(encoding="utf-8").count("ValueError: fallo de prueba") == 2
    assert len(errors) == 2


def test_error_is_still_shown_when_the_log_cannot_be_written(app, errors, tmp_path):
    (tmp_path / "errores.log").mkdir()  # a directory cannot be opened as the log file
    try:
        raise ValueError("fallo de prueba")
    except ValueError:
        app.report_callback_exception(*sys.exc_info())

    assert len(errors) == 1
    assert "ValueError: fallo de prueba" in errors[0][1]
    assert "No se pudo guardar el detalle" in errors[0][1]


def test_configuration_shows_the_sheet_saved_after_startup(app):
    File().set_data({"sheet_data": {"sheet_name": "Ventas", "start_header": 3}})

    screen = open_screen(app, SettingController)

    assert screen.interface.get_sheet_data() == {"sheet_name": "Ventas", "start_header": 3}
