# -*- coding: utf-8 -*-
from tkinter import Tk, TclError

import pytest

from interfaces import AnalyzeInvoicesInterface
from models.review_summary import INVOICES_OPTIONS

THEME = {"background_color": "#363636", "text_color": "#FFFFFF", "button_color": "#292929"}


@pytest.fixture
def interface():
    try:
        root = Tk()
    except TclError:
        pytest.skip("Tk needs a display")
    root.withdraw()
    yield AnalyzeInvoicesInterface(root, THEME)
    root.destroy()


def test_options_match_the_review_summary_and_model_indexes(interface):
    labels = list(interface.combobox_option["values"])

    assert labels == ["FACTURA", "NO FACTURA"]
    # The review summary sends users to these exact labels and runs the model with their index.
    assert labels == INVOICES_OPTIONS
