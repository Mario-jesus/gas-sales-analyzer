# -*- coding: utf-8 -*-
from tkinter import Tk, TclError

import pytest

from interfaces import AnalyzeVatInterface
from models.review_summary import VAT_MENU, vat_location

THEME = {"background_color": "#363636", "text_color": "#FFFFFF", "button_color": "#292929"}
PRICES = {"litro_8": 10.18, "litro_16": 10.93, "kilo_8": 18.85, "kilo_16": None}


@pytest.fixture
def interface():
    try:
        root = Tk()
    except TclError:
        pytest.skip("Tk needs a display")
    root.withdraw()
    yield AnalyzeVatInterface(root, THEME)
    root.destroy()


def select(interface, product: str, vat: str):
    interface.cmb_product.set(product)
    interface.cmb_vat.set(vat)
    interface.cmb_vat.event_generate("<<ComboboxSelected>>")
    interface.update()


def test_selectors_and_default_selection(interface):
    assert list(interface.cmb_product["values"]) == ["LITRO", "KILO"]
    assert list(interface.cmb_vat["values"]) == ["IVA al 8", "IVA al 16"]
    assert (interface.cmb_product.get(), interface.cmb_vat.get()) == ("LITRO", "IVA al 8")


def test_persisted_price_of_the_selection_is_shown_on_entry(interface):
    interface.set_sale_prices(PRICES)

    assert interface.sale_price.get() == "10.18"
    assert interface.get_saleprice() == 10.18
    assert interface.get_currentvat() == 8


def test_changing_the_selection_loads_its_persisted_price(interface):
    interface.set_sale_prices(PRICES)

    select(interface, "KILO", "IVA al 8")
    assert interface.sale_price.get() == "18.85"

    select(interface, "LITRO", "IVA al 16")
    assert interface.sale_price.get() == "10.93"
    assert interface.get_currentvat() == 16


def test_selection_without_persisted_price_clears_the_previous_price(interface):
    # kilo_16 is not persisted: keeping 10.18 (litro IVA 8) would analyze the wrong price.
    interface.set_sale_prices(PRICES)

    select(interface, "KILO", "IVA al 16")

    assert interface.sale_price.get() == ""


def test_without_any_persisted_price_the_typed_price_is_kept(interface):
    for prices in ({}, {"litro_8": None, "litro_16": None, "kilo_8": None, "kilo_16": None}):
        interface.set_sale_prices(prices)
        interface.sale_price.delete(0, "end")
        interface.sale_price.insert(0, "20.25")

        select(interface, "KILO", "IVA al 16")

        assert interface.sale_price.get() == "20.25"


def test_without_persisted_prices_the_entry_starts_empty(interface):
    interface.set_sale_prices({})

    assert interface.sale_price.get() == ""


def test_summary_locations_use_the_screen_title_and_selector_labels(interface):
    assert VAT_MENU == interface.title
    for product in interface.cmb_product["values"]:
        for vat_label in interface.cmb_vat["values"]:
            vat = int(vat_label.rsplit(" ", 1)[1])
            assert vat_location(product, vat) == f"{interface.title} > {product} > {vat_label}"


def test_clear_results_keeps_the_typed_price(interface):
    from pandas import DataFrame
    interface.sale_price.insert(0, "10.18")
    interface.showDataFrame(DataFrame({"a": [1]}))

    interface.clear_results()

    assert interface.table0.model.df.empty
    assert interface.sale_price.get() == "10.18"
