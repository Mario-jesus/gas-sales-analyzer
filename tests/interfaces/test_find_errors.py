# -*- coding: utf-8 -*-
from tkinter import Tk, TclError

import pytest

from interfaces import FindErrorsInterface
from models.errors_summary import FIND_ERRORS_OPTIONS

THEME = {"background_color": "#363636", "text_color": "#FFFFFF", "button_color": "#292929"}


@pytest.fixture
def interface():
    try:
        root = Tk()
    except TclError:
        pytest.skip("Tk needs a display")
    root.withdraw()
    yield FindErrorsInterface(root, THEME)
    root.destroy()


def test_options_match_the_errors_summary_and_model_indexes(interface):
    labels = list(interface.combobox_option["values"])

    assert labels == ["IDFP", "#NOTA", "PD", "Tipo Servicio", "Servicio incorrecto", "Cliente público"]
    # The errors summary sends users to these exact labels and runs the model with their index.
    assert labels == FIND_ERRORS_OPTIONS
