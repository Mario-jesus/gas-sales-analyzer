# -*- coding: utf-8 -*-
from interfaces import ErrorsSummaryInterface
from models import ErrorsSummaryModel
from .base import Base, DataFrame


class ErrorsSummaryController(Base):

    interface: ErrorsSummaryInterface
    model: ErrorsSummaryModel

    def __init__(self, master, theme: dict, columns: dict | None = None, dataframe: DataFrame | None = None) -> None:
        super().__init__(master, ErrorsSummaryModel, ErrorsSummaryInterface, theme, columns, dataframe)

    def handdle_action(self) -> None:
        self.interface.showDataFrame(self.model.summarize())
