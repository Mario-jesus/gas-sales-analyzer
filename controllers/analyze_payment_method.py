# -*- coding: utf-8 -*-
from interfaces import AnalyzePaymentMethodInterface
from models import AnalyzePaymentMethodModel
from .base import Base, DataFrame


class AnalyzePaymentMethodController(Base):

    interface: AnalyzePaymentMethodInterface
    model: AnalyzePaymentMethodModel

    def __init__(self, master, theme: dict, columns: dict | None = None, dataframe: DataFrame | None = None) -> None:
        super().__init__(master, AnalyzePaymentMethodModel, AnalyzePaymentMethodInterface, theme, columns, dataframe)
        self.create_combobox_distribuitors()

    def create_combobox_distribuitors(self):
        try:
            self.interface.create_combobox_distribuitors(
                self.model.get_list_dist()
            )
        except:
            pass

    def handdle_action(self) -> None:
        dataframe, data_entries = self.model.analyze_paymentmethod(
            self.interface.get_current_payment_method(),
            self.interface.get_current_distribuitor(),
            self.interface.get_group_by()
        )
        self.interface.showDataFrame(dataframe)
        self.interface.set_data_entries(data_entries)
