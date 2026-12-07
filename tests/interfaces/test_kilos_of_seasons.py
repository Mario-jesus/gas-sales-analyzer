# -*- coding: utf-8 -*-
from tkinter import Tk, TclError

import pytest

from interfaces import KilosOfSeasonsInterface
from models.kilos_of_seasons import KILOS_OF_SEASONS_CLIENTS, KILOS_OF_SEASONS_DISTRIBUTORS

THEME = {"background_color": "#363636", "text_color": "#FFFFFF", "button_color": "#292929"}


@pytest.fixture
def interface():
    try:
        root = Tk()
    except TclError:
        pytest.skip("Tk needs a display")
    root.withdraw()
    yield KilosOfSeasonsInterface(root, THEME)
    root.destroy()


def test_selectors_list_the_clients_and_distributors_the_model_filters(interface):
    assert list(interface.combobox_n_client["values"]) == ["TODOS"] + KILOS_OF_SEASONS_CLIENTS
    assert list(interface.combobox_id_boom["values"]) == ["TODOS"] + KILOS_OF_SEASONS_DISTRIBUTORS
