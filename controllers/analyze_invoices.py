# -*- coding: utf-8 -*-
from interfaces import AnalyzeInvoicesInterface
from models import AnalyzeInvoicesModel
from .base import Base, DataFrame


class AnalyzeInvoicesController(Base):

    interface: AnalyzeInvoicesInterface
    model: AnalyzeInvoicesModel

    def __init__(self, master, theme: dict, columns: dict | None = None, dataframe: DataFrame | None = None) -> None:
        super().__init__(master, AnalyzeInvoicesModel, AnalyzeInvoicesInterface, theme, columns, dataframe)

    def handdle_action(self) -> None:
        self.interface.showDataFrame(self.model.analyze_invoices(
            self.interface.get_current_invoice()
        ))
