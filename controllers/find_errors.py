# -*- coding: utf-8 -*-
from interfaces import FindErrorsInterface
from models import FindErrorsModel
from .base import Base, DataFrame


class FindErrorsController(Base):

    interface: FindErrorsInterface
    model: FindErrorsModel

    def __init__(self, master, theme: dict, columns: dict | None = None, dataframe: DataFrame | None = None) -> None:
        super().__init__(master, FindErrorsModel, FindErrorsInterface, theme, columns, dataframe)

    def handdle_action(self):
        self.interface.showDataFrame(self.model.analizar(
            self.interface.get_combobox_current()
        ))
