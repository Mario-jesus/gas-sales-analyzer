# -*- coding: utf-8 -*-
from tkinter import Tk, TclError

import pytest

import interfaces.setting
import models.setting
from controllers import SettingController
from models import File

THEME = {"background_color": "#363636", "text_color": "#FFFFFF", "button_color": "#292929"}


@pytest.fixture
def root(tmp_path, monkeypatch):
    # File reads and writes "setting.config" in the working directory; dialogs would block the tests.
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(models.setting.messagebox, "showinfo", lambda *args: None)
    try:
        root = Tk()
    except TclError:
        pytest.skip("Tk needs a display")
    root.withdraw()
    yield root
    root.destroy()


def open_settings(root, errors=None):
    config = File()
    controller = SettingController(root, THEME, config.get_data("columns"), config.get_data("sheet_data"))
    if errors is not None:
        controller.interface.show_error = errors.append
    return controller


def test_persisted_sale_prices_are_shown_in_the_entries(root):
    File().set_data({"sale_prices": {"litro_8": 10.18, "litro_16": None, "kilo_8": 18.85, "kilo_16": 20.25}})

    controller = open_settings(root)

    assert controller.interface.get_sale_prices() == {
        "litro_8": "10.18", "litro_16": "", "kilo_8": "18.85", "kilo_16": "20.25"
    }


def test_update_saves_the_typed_sale_prices(root):
    controller = open_settings(root)
    controller.interface.set_sale_prices({"litro_8": 9.86, "kilo_16": 19.61})

    controller.update()

    assert File().get_data("sale_prices") == {"litro_8": 9.86, "litro_16": None, "kilo_8": None, "kilo_16": 19.61}


def test_invalid_sale_price_shows_an_error_and_saves_nothing(root):
    File().set_data({"sale_prices": {"litro_8": 10.18}})
    errors = []
    controller = open_settings(root, errors)
    controller.interface.sheet_name.delete(0, "end")
    controller.interface.sheet_name.insert(0, "OtraHoja")
    controller.interface.set_sale_prices({"litro_8": 10.18, "kilo_8": "abc"})

    controller.update()

    assert errors == ["Precio de venta no válido en 'Kilo IVA 8': abc"]
    assert File().get_data("sale_prices") == {"litro_8": 10.18}
    assert File().get_data("sheet_data")["sheet_name"] == "Hoja1"
