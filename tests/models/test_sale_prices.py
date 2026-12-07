# -*- coding: utf-8 -*-
import pytest

from models.sale_prices import SALE_PRICE_LABELS, parse_sale_prices, sale_price_key


def test_there_is_one_optional_price_per_product_and_vat():
    assert SALE_PRICE_LABELS == {
        "litro_8": "Litro IVA 8",
        "litro_16": "Litro IVA 16",
        "kilo_8": "Kilo IVA 8",
        "kilo_16": "Kilo IVA 16",
    }
    assert sale_price_key("LITRO", 8) == "litro_8"
    assert sale_price_key("KILO", 16) == "kilo_16"


def test_parse_accepts_empty_dot_and_comma_values():
    prices = parse_sale_prices({"litro_8": "10.18", "litro_16": " 10,93 ", "kilo_8": "", "kilo_16": "20.25"})

    assert prices == {"litro_8": 10.18, "litro_16": 10.93, "kilo_8": None, "kilo_16": 20.25}


@pytest.mark.parametrize("value", ["abc", "0", "-5", "10.1.1"])
def test_parse_rejects_values_that_are_not_positive_numbers(value):
    with pytest.raises(ValueError) as error:
        parse_sale_prices({"litro_8": "10.18", "kilo_16": value})

    assert str(error.value) == f"Precio de venta no válido en 'Kilo IVA 16': {value}"
