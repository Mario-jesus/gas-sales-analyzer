# -*- coding: utf-8 -*-
from tkinter import Tk, TclError

import pytest
from numpy import nan
from pandas import DataFrame

from interfaces.base import Base

THEME = {"background_color": "#363636", "text_color": "#FFFFFF", "button_color": "#292929"}


@pytest.fixture
def interface():
    try:
        root = Tk()
    except TclError:
        pytest.skip("Tk needs a display")
    root.withdraw()
    yield Base(root, THEME)
    root.destroy()


def test_shows_tables_whose_columns_have_empty_cells(interface):
    # Under pandas 3 pandastable measured these widths as floats and Table.show() crashed,
    # hiding rows such as invoices of 2,000 or more (resources/140226.xlsx).
    dataframe = DataFrame({
        "Forma de Pago": ["EFECTIVO", nan, "TARJETA DE DEBITO"],
        "Vales de Cortesia": [nan, 10.5, nan],
        "Vacía": [nan, nan, nan],
    })

    interface.showDataFrame(dataframe)
    interface.update()

    assert interface.table0.model.df.equals(dataframe)
