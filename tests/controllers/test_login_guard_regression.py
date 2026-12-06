# -*- coding: utf-8 -*-
import pytest

from controllers.login import LoginController


@pytest.mark.parametrize("method,other", [
    ("login", "reset_password"),
    ("reset_password", "login"),
])
@pytest.mark.parametrize("data_kind", ["none", "empty", "other"])
def test_guard_does_not_process_unrelated_data(method, other, data_kind):
    class Interface:
        def get_login_data(self):
            return {
                "none": None,
                "empty": {},
                "other": {"type_interface": other},
            }[data_kind]

    class Model:
        def login(self, *args):
            raise AssertionError("unexpected login")

        def change_password(self, *args):
            raise AssertionError("unexpected password change")

    controller = LoginController.__new__(LoginController)
    controller.interface = Interface()
    controller.model = Model()
    getattr(controller, method)()
