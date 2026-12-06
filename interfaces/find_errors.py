# -*- coding: utf-8 -*-
from .base import Base


class FindErrorsInterface(Base):

    def __init__(self, master, theme: dict):
        super().__init__(master, theme, "Analizar errores")

    def get_combobox_current(self) -> int:
        return getattr(self, 'combobox_option').current()

    def row1(self):
        super().row1()
        self.create_combobox(self.fr_row1, "combobox_option", ["IDFP", "#NOTA", "PD", "Tipo Servicio", "Servicio incorrecto", "Cliente público"], 15)
