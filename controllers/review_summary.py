# -*- coding: utf-8 -*-
from interfaces import ReviewSummaryInterface
from models import ReviewSummaryModel
from .base import Base, DataFrame


class ReviewSummaryController(Base):

    interface: ReviewSummaryInterface
    model: ReviewSummaryModel

    def __init__(self, master, theme: dict, columns: dict | None = None, dataframe: DataFrame | None = None) -> None:
        super().__init__(master, ReviewSummaryModel, ReviewSummaryInterface, theme, columns, dataframe)

    def handdle_action(self) -> None:
        self.interface.showDataFrame(self.model.summarize())
