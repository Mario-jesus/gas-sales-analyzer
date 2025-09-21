# -*- coding: utf-8 -*-
from interfaces import LoginInterface
from models import LoginModel


class LoginController:

    interface: LoginInterface
    model: LoginModel

    def __init__(self, master, theme: dict, ciphered_login_data: str | None = None):
        self.interface = LoginInterface(master, theme)
        self.model = LoginModel(ciphered_login_data)
        self.toggle_interface()

    def bind_method(self, method: object):
        self.interface.bind("<Destroy>", lambda _: method())

    def toggle_interface(self):
        current_interface = self.interface.get_current_interface()
        if current_interface and current_interface == "login":
            self.interface.create_reset_password()
            self.interface.btn_change_password.config(command=self.reset_password)
            self.interface.btn_toggle_login.config(command=self.toggle_interface)
        else:
            self.interface.create_login()
            self.interface.btn_login.config(command=self.login)
            self.interface.btn_toggle_reset_password.config(command=self.toggle_interface)

    def login(self):
        login_data = self.interface.get_login_data()
        if login_data is None and not login_data.get("type_interface") == "login":
            return
        is_login, message = self.model.login(
            login_data.get("username"),
            login_data.get("password")
        )
        if not is_login:
            self.interface.show_message("Error", message)
        else:
            self.interface.destroy()

    def reset_password(self):
        login_data = self.interface.get_login_data()
        if login_data is None and not login_data.get("type_interface") == "reset_password":
            return
        is_saved, message = self.model.change_password(
            login_data.get("username"),
            login_data.get("new_username"),
            login_data.get("password"),
            login_data.get("new_password"),
            login_data.get("confirm_password")
        )
        if not is_saved:
            self.interface.show_message("Error", message)
        else:
            self.interface.show_message("Atención", message, "showinfo")
            self.interface.destroy()
