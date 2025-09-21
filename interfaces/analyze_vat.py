# -*- coding: utf-8 -*-
from .base import Base


class AnalyzeVatInterface(Base):

    __attribute_sale_price = "sale_price"
    __attribute_cmb_vat = "cmb_vat"

    def __init__(self, master, theme: dict) -> None:
        super().__init__(master, theme, title="Analizar IVA")

    def _reset(self) -> None:
        super()._reset()
        getattr(self, self.__attribute_sale_price).delete(0, "end")

    def get_saleprice(self) -> float:
        return float(getattr(self, self.__attribute_sale_price).get())

    def get_currentvat(self) -> int:
        return 8 if getattr(self, self.__attribute_cmb_vat).current() == 0 else 16

    def row1(self) -> None:
        super().row1()
        self.create_entry(self.fr_row1, self.__attribute_sale_price, "Precio de venta:")
        self.create_combobox(self.fr_row1, self.__attribute_cmb_vat, ["IVA al 8", "IVA al 16"])
