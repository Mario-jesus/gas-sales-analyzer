# -*- coding: utf-8 -*-
from .base import Base


class AnalyzeInvoicesInterface(Base):

    __attribute_combobox_option = "combobox_option"

    def __init__(self, master, theme: dict) -> None:
        super().__init__(master, theme, "Analizar facturas")

    def get_current_invoice(self) -> int:
        return getattr(self, self.__attribute_combobox_option).current()

    def row1(self) -> None:
        super().row1()
        self.create_combobox(self.fr_row1, self.__attribute_combobox_option, ["FACTURA", "NO FACTURA"])
