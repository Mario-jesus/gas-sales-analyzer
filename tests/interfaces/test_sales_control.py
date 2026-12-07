# -*- coding: utf-8 -*-
from tkinter import Tk, TclError

import pytest
from pandas import DataFrame

from interfaces import SalesControlInterface

THEME = {"background_color": "#363636", "text_color": "#FFFFFF", "button_color": "#292929"}


@pytest.fixture
def interface():
    try:
        root = Tk()
    except TclError:
        pytest.skip("Tk needs a display")
    root.withdraw()
    yield SalesControlInterface(root, THEME)
    root.destroy()


def test_clear_results_keeps_what_the_user_typed(interface):
    interface.combobox_n_dist.insert(0, "0F2")
    interface.initial_totalizer_frame.insert(0, "1000")
    interface.final_totalizer_frame.insert(0, "2000")
    interface.showDataFrame((DataFrame({"a": [1]}), DataFrame({"b": [2]})))
    interface.set_data_entries({"liters": 1.5, "kilos": 0.8, "amount": 15.0})

    interface.clear_results()

    assert interface.table0.model.df.empty and interface.table1.model.df.empty
    assert (interface.liters.get(), interface.kilos.get(), interface.amount.get()) == ("", "", "")
    assert interface.combobox_n_dist.get() == "0F2"
    assert (interface.initial_totalizer_frame.get(), interface.final_totalizer_frame.get()) == ("1000", "2000")
