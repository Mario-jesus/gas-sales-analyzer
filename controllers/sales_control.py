# -*- coding: utf-8 -*-
from interfaces import SalesControlInterface
from models import SalesControlModel
from .base import Base, DataFrame


class SalesControlController(Base):

    interface: SalesControlInterface
    model: SalesControlModel

    def __init__(self, master, theme: dict, columns: dict | None = None, dataframe: DataFrame | None = None) -> None:
        super().__init__(master, SalesControlModel, SalesControlInterface, theme, columns, dataframe)

    def handdle_action(self) -> None:
        sales_control_data = self.model.analyze_sales_control(
            self.interface.get_type_amount(), self.interface.get_current_control(),
            self.interface.get_n_dist(), self.interface.get_initial_totalizer(),
            self.interface.get_final_totalizer(), self.interface.get_initial_folio(),
            self.interface.get_final_folio()
        )
        self.interface.showDataFrame(
            (sales_control_data.get("df1"), sales_control_data.get("df2"))
        )
        self.interface.set_data_entries(sales_control_data.get("sales_data"))
