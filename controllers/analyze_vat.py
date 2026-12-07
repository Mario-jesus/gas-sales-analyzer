# -*- coding: utf-8 -*-
from interfaces import AnalyzeVatInterface
from models import AnalyzeVatModel
from models.sale_prices import load_sale_prices
from .base import Base, DataFrame


class AnalyzeVatController(Base):

    interface: AnalyzeVatInterface
    model: AnalyzeVatModel

    def __init__(self, master, theme: dict, columns: dict | None = None, dataframe: DataFrame | None = None) -> None:
        super().__init__(master, AnalyzeVatModel, AnalyzeVatInterface, theme, columns, dataframe)
        # Read on every visit so prices saved in the configuration show up without restarting.
        self.interface.set_sale_prices(load_sale_prices())

    def handdle_action(self) -> None:
        self.interface.showDataFrame(self.model.analyze_vat(
            sale_price=self.interface.get_saleprice(),
            current_vat=self.interface.get_currentvat()
        ))
