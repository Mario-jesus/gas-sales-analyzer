# -*- coding: utf-8 -*-
from interfaces import AnalyzeTypeSaleInterface
from models import AnalyzeTypeSaleModel
from .base import Base, DataFrame


class AnalyzeTypeSaleController(Base):

    interface: AnalyzeTypeSaleInterface
    model: AnalyzeTypeSaleModel

    def __init__(self, master, theme: dict, columns: dict | None = None, dataframe: DataFrame | None = None) -> None:
        super().__init__(master, AnalyzeTypeSaleModel, AnalyzeTypeSaleInterface, theme, columns, dataframe)

    def handdle_action(self) -> None:
        dataframe = self.model.analyze_type_sale(
            self.interface.get_current_iva(),
            self.interface.get_current_type_sale()
        )
        self.interface.showDataFrame(dataframe)
