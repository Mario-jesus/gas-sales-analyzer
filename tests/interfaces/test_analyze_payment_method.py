# -*- coding: utf-8 -*-
from tkinter import Tk, TclError

import pytest

from interfaces import AnalyzePaymentMethodInterface

THEME = {"background_color": "#363636", "text_color": "#FFFFFF", "button_color": "#292929"}


@pytest.fixture
def interface():
    try:
        root = Tk()
    except TclError:
        pytest.skip("Tk needs a display")
    root.withdraw()
    yield AnalyzePaymentMethodInterface(root, THEME)
    root.destroy()


def test_payment_method_options_order_and_codes(interface):
    combobox = interface.cmb_payment_method
    labels = list(combobox["values"])

    codes = []
    for index in range(len(labels)):
        combobox.current(index)
        codes.append(interface.get_current_payment_method())

    assert list(zip(labels, codes)) == [
        ("TODO", "TODOS"),
        ("EFECTIVO", "EF"),
        ("DEBITO", "TD"),
        ("CREDITO", "TC"),
        ("TRANSFERENCIA", "TE"),
        ("ANTICIPO", "AA"),
        ("CHEQUE", "CH"),
    ]
