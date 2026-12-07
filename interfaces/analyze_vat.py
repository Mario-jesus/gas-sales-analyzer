# -*- coding: utf-8 -*-
from .base import Base
from models.sale_prices import PRODUCTS, VATS, sale_price_key


class AnalyzeVatInterface(Base):

    __attribute_sale_price = "sale_price"
    __attribute_cmb_vat = "cmb_vat"
    __attribute_cmb_product = "cmb_product"

    def __init__(self, master, theme: dict) -> None:
        self.__sale_prices: dict = {}
        super().__init__(master, theme, title="Analizar IVA")

    def _reset(self) -> None:
        super()._reset()
        getattr(self, self.__attribute_sale_price).delete(0, "end")

    def get_saleprice(self) -> float:
        return float(getattr(self, self.__attribute_sale_price).get())

    def get_currentvat(self) -> int:
        return VATS[getattr(self, self.__attribute_cmb_vat).current()]

    def set_sale_prices(self, prices: dict) -> None:
        """Keep the persisted weekly prices and show the one of the current selection."""
        self.__sale_prices = prices or {}
        self.__load_sale_price()

    def __load_sale_price(self, *_) -> None:
        if not any(price is not None for price in self.__sale_prices.values()):
            # The user does not persist prices: keep whatever they typed.
            return
        product = getattr(self, self.__attribute_cmb_product).get()
        price = self.__sale_prices.get(sale_price_key(product, self.get_currentvat()))
        entry = getattr(self, self.__attribute_sale_price)
        entry.delete(0, "end")
        # Clear it when this selection has no persisted price, so another product's price is never kept.
        if price is not None:
            entry.insert(0, str(price))

    def row1(self) -> None:
        super().row1()
        self.create_combobox(self.fr_row1, self.__attribute_cmb_product, PRODUCTS)
        self.create_entry(self.fr_row1, self.__attribute_sale_price, "Precio de venta:")
        self.create_combobox(self.fr_row1, self.__attribute_cmb_vat, [f"IVA al {vat}" for vat in VATS])
        for name in (self.__attribute_cmb_product, self.__attribute_cmb_vat):
            getattr(self, name).bind("<<ComboboxSelected>>", self.__load_sale_price)
