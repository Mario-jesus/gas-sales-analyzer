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


def test_clear_results_removes_table_and_totals_but_keeps_the_selection(interface):
    from pandas import DataFrame
    interface.cmb_payment_method.current(2)
    interface.showDataFrame(DataFrame({"a": [1]}))
    interface.set_data_entries({"summatory": 100.0, "counts": 3, "billings": 1})

    interface.clear_results()

    assert interface.table0.model.df.empty
    assert (interface.summatory.get(), interface.counts.get(), interface.billings.get()) == ("", "", "")
    assert interface.cmb_payment_method.get() == "DEBITO"
