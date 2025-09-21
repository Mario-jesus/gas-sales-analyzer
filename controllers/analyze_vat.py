# -*- coding: utf-8 -*-
from interfaces import AnalyzeVatInterface
from models import AnalyzeVatModel
from .base import Base, DataFrame


class AnalyzeVatController(Base):

    interface: AnalyzeVatInterface
    model: AnalyzeVatModel

    def __init__(self, master, theme: dict, columns: dict | None = None, dataframe: DataFrame | None = None) -> None:
        super().__init__(master, AnalyzeVatModel, AnalyzeVatInterface, theme, columns, dataframe)

    def handdle_action(self) -> None:
        self.interface.showDataFrame(self.model.analyze_vat(
            sale_price=self.interface.get_saleprice(),
            current_vat=self.interface.get_currentvat()
        ))
