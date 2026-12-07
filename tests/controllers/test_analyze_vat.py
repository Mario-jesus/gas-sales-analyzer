# -*- coding: utf-8 -*-
from tkinter import Tk, TclError

import pytest

from controllers import AnalyzeVatController
from models import File

THEME = {"background_color": "#363636", "text_color": "#FFFFFF", "button_color": "#292929"}


@pytest.fixture
def root(tmp_path, monkeypatch):
    # File reads and writes "setting.config" in the working directory.
    monkeypatch.chdir(tmp_path)
    try:
        root = Tk()
    except TclError:
        pytest.skip("Tk needs a display")
    root.withdraw()
    yield root
    root.destroy()


def test_opening_the_screen_shows_the_persisted_price(root):
    File().set_data({"sale_prices": {"litro_8": 9.86, "litro_16": None, "kilo_8": 18.26, "kilo_16": 19.61}})

    controller = AnalyzeVatController(root, THEME, File().get_data("columns"))

    assert controller.interface.sale_price.get() == "9.86"
