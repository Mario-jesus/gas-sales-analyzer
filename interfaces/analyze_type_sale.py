# -*- coding: utf-8 -*-
from .base import Base


class AnalyzeTypeSaleInterface(Base):

    __attribute_combobox_iva = "combobox_iva"
    __attribute_combobox_type_sale = "combobox_type_sale"

    def __init__(self, master, theme: dict) -> None:
        super().__init__(master, theme, "Analizar tipos ventas", "1010x670")

    def get_current_iva(self) -> int:
        return getattr(self, self.__attribute_combobox_iva).current()

    def get_current_type_sale(self) -> str:
        return getattr(self, self.__attribute_combobox_type_sale).get()

    def row1(self) -> None:
        super().row1()
        self.create_combobox(self.fr_row1, self.__attribute_combobox_iva, ["IVA al 8", "IVA al 16"])
        self.create_combobox(self.fr_row1, self.__attribute_combobox_type_sale, ["ESTACIONES", "ESTACIONARIO", "PORTATIL"], 13)
