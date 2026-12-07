# -*- coding: utf-8 -*-
from cryptocode import decrypt, encrypt

import models.login
from models import LoginModel

CIPHERED = encrypt("admin", "secret")


class FakeFile:
    saved: list[dict] = []

    def set_data(self, data: dict) -> None:
        FakeFile.saved.append(data)


def test_change_password_saves_new_credentials_without_printing_them(monkeypatch, capsys):
    FakeFile.saved = []
    monkeypatch.setattr(models.login, "File", FakeFile)

    ok, message = LoginModel(CIPHERED).change_password("admin", "nuevo", "secret", "clave2", "clave2")

    assert (ok, message) == (True, "Se ha cambiado la contraseña con éxito")
    assert decrypt(FakeFile.saved[0]["ciphered_login_data"], "clave2") == "nuevo"
    assert capsys.readouterr().out == ""


def test_change_password_with_wrong_current_password_saves_nothing(monkeypatch, capsys):
    FakeFile.saved = []
    monkeypatch.setattr(models.login, "File", FakeFile)

    ok, message = LoginModel(CIPHERED).change_password("admin", "nuevo", "wrong", "clave2", "clave2")

    assert (ok, message) == (False, "Usuario y/o contraseña incorrectos")
    assert FakeFile.saved == []
    assert capsys.readouterr().out == ""


def test_login_checks_user_and_password():
    model = LoginModel(CIPHERED)

    assert model.login("admin", "secret") == (True, "Acceso concedido")
    assert model.login("admin", "wrong") == (False, "Usuario y/o contraseña incorrectos")
    assert model.login("otro", "secret") == (False, "Usuario y/o contraseña incorrectos")
