# -*- coding: utf-8 -*-
from tkinter import Event
from interfaces import AnalyzeQuantityServicesInterface
from models import AnalyzeQuantityServicesModel
from .base import Base, DataFrame

class AnalyzeQuantityServicesController(Base):

    interface: AnalyzeQuantityServicesInterface
    model: AnalyzeQuantityServicesModel

    def __init__(self, master, theme: dict, columns: dict | None = None, dataframe: DataFrame | None = None) -> None:
        super().__init__(master, AnalyzeQuantityServicesModel, AnalyzeQuantityServicesInterface, theme, columns, dataframe)
        self._create_widgets_and_events()

    def _create_widgets_and_events(self) -> None:
        self._create_combobox_n_dist()
        self.interface.add_change_event_combobox_services(self._on_service_change)

    def _create_combobox_n_dist(self) -> None:
        try:
            self.interface.create_combobox_n_dist(self.model.get_dists().get(self.interface.get_current_service()))
        except:
            pass

    def _on_service_change(self, event: Event) -> None:
        try:
            combobox_services = event.widget
            current_service = combobox_services.get()
            self.interface.update_combobox_n_dist(self.model.get_dists().get(current_service))
        except:
            pass

    def handdle_action(self) -> None:
        dataframe, total_services = self.model.analyze_quantity_services(
            self.interface.get_current_service(),
            self.interface.get_current_n_dist(),
            self.interface.get_current_group()
        )
        self.interface.showDataFrame(dataframe)
        self.interface.set_total_services(total_services)
