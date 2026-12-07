# -*- coding: utf-8 -*-
from interfaces import ReviewSummaryInterface
from models import ReviewSummaryModel
from models.sale_prices import load_sale_prices
from .base import Base, DataFrame


class ReviewSummaryController(Base):

    interface: ReviewSummaryInterface
    model: ReviewSummaryModel

    def __init__(self, master, theme: dict, columns: dict | None = None, dataframe: DataFrame | None = None) -> None:
        super().__init__(master, ReviewSummaryModel, ReviewSummaryInterface, theme, columns, dataframe)

    def handdle_action(self) -> None:
        # Read on every run so prices saved in the configuration are used right away.
        self.model.sale_prices = load_sale_prices()
        self.interface.showDataFrame(self.model.summarize())
