# -*- coding: utf-8 -*-
from cryptocode import encrypt, decrypt
from models import File

class LoginModel:

    ciphered_login_data_default = "D8QR*gGUsLhoLQu7rtH2AOk6OVA==*nvAbULJBRD+KmJWupjcpMQ==*CGuwbgJSbFP3JwB9jeM3HQ=="

    def __init__(self, ciphered_login_data: str | None = None):
        # Obtener cifrado guardado en fichero o obtener cifrado personalizado o obtener cifrado por defecto
        self.__ciphered_login_data = ciphered_login_data if isinstance(ciphered_login_data, str) else self.ciphered_login_data_default

    def login(self, user: str, password: str) -> tuple[bool, str]:
        user_decrypt = decrypt(self.__ciphered_login_data, password)
        return (True, "Acceso concedido") if user_decrypt and user_decrypt == user else (False, "Usuario y/o contraseña incorrectos")

    def change_password(self, current_user: str, new_user: str, current_password: str, new_password: str, new_password_repited: str) -> tuple[bool, str]:
        user_decrypt = decrypt(self.__ciphered_login_data, current_password)
        print(current_user, new_user, user_decrypt)
        if not user_decrypt or not user_decrypt == current_user:
            return (False, "Usuario y/o contraseña incorrectos")
        if not new_password == new_password_repited:
            return (False, "Las contraseñas no coinsiden")
        ciphered_login_data = encrypt(new_user, new_password)
        File().set_data({"ciphered_login_data": ciphered_login_data})
        return (True, "Se ha cambiado la contraseña con éxito")
