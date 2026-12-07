# -*- coding: utf-8 -*-
from pickle import dump

import pytest

from models import File


@pytest.fixture(autouse=True)
def isolated_config(tmp_path, monkeypatch):
    # File reads and writes "setting.config" in the working directory.
    monkeypatch.chdir(tmp_path)


def test_sale_prices_are_persisted():
    prices = {"litro_8": 10.18, "litro_16": None, "kilo_8": 18.85, "kilo_16": 20.25}

    File().set_data({"sale_prices": prices})

    assert File().get_data("sale_prices") == prices
    assert File().get_data()["sale_prices"] == prices


def test_config_saved_before_sale_prices_existed_still_loads(tmp_path):
    old = {"sheet_data": {"start_header": 5, "sheet_name": "Datos"}, "columns": {"nota": "Nota"},
           "theme": "dark_blue", "ciphered_login_data": "secret"}
    with open(tmp_path / "setting.config", "wb") as file:
        dump(old, file)

    config = File()

    assert config.get_data("sale_prices") == {}
    assert config.get_data("sheet_data") == old["sheet_data"]
    assert config.get_data("theme") == "dark_blue"
    assert config.get_data("ciphered_login_data") == "secret"


def test_saving_prices_keeps_the_rest_of_the_config():
    File().set_data({"theme": "dark_red"})

    File().set_data({"sale_prices": {"litro_8": 9.86}})

    assert File().get_data("theme") == "dark_red"
