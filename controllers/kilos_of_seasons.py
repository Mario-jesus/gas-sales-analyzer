# -*- coding: utf-8 -*-
from interfaces import KilosOfSeasonsInterface
from models import KilosOfSeasonsModel
from .base import Base, DataFrame


class KilosOfSeasonsController(Base):

    interface: KilosOfSeasonsInterface
    model: KilosOfSeasonsModel

    def __init__(self, master, theme: dict, columns: dict | None = None, dataframe: DataFrame | None = None) -> None:
        super().__init__(master, KilosOfSeasonsModel, KilosOfSeasonsInterface, theme, columns, dataframe)

    def handdle_action(self) -> None:
        dataframe, total_services = self.model.analyze_kilos_of_seasons(
            self.interface.get_current_client(),
            self.interface.get_current_id_boom(),
            self.interface.get_current_group()
        )
        self.interface.showDataFrame(dataframe)
        self.interface.set_total_services(total_services)
