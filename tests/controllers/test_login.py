# -*- coding: utf-8 -*-
from tkinter import Tk, TclError

import pytest
from cryptocode import encrypt

import models.login
from controllers import LoginController

THEME = {"background_color": "#363636", "text_color": "#FFFFFF", "button_color": "#292929"}
CIPHERED = encrypt("admin", "secret")


class FakeFile:
    def set_data(self, data: dict) -> None:
        raise AssertionError("tests must not write setting.config")


@pytest.fixture
def controller(monkeypatch):
    monkeypatch.setattr(models.login, "File", FakeFile)
    try:
        root = Tk()
    except TclError:
        pytest.skip("Tk needs a display")
    root.withdraw()
    controller = LoginController(root, THEME, CIPHERED)
    controller.messages = []
    controller.interface.show_message = lambda title, message, *args: controller.messages.append(message)
    yield controller
    root.destroy()


def login_data(**data):
    return lambda: data or None


def test_login_without_form_data_is_ignored(controller):
    controller.interface.get_login_data = login_data()

    controller.login()

    assert controller.messages == []
    assert controller.interface.winfo_exists()


def test_login_ignores_data_from_the_reset_password_form(controller):
    controller.interface.get_login_data = login_data(type_interface="reset_password", username="admin", password="secret")

    controller.login()

    assert controller.messages == []
    assert controller.interface.winfo_exists()


def test_login_with_wrong_password_shows_error_and_keeps_the_form(controller):
    controller.interface.get_login_data = login_data(type_interface="login", username="admin", password="wrong")

    controller.login()

    assert controller.messages == ["Usuario y/o contraseña incorrectos"]
    assert controller.interface.winfo_exists()


def test_login_with_valid_credentials_closes_the_form(controller):
    controller.interface.get_login_data = login_data(type_interface="login", username="admin", password="secret")

    controller.login()

    assert controller.messages == []
    assert not controller.interface.winfo_exists()


def test_reset_password_without_form_data_is_ignored(controller):
    controller.interface.get_login_data = login_data()

    controller.reset_password()

    assert controller.messages == []


def test_reset_password_ignores_data_from_the_login_form(controller):
    controller.interface.get_login_data = login_data(type_interface="login", username="admin", password="secret")

    controller.reset_password()

    assert controller.messages == []
