# -*- coding: utf-8 -*-
from .base import Base
from typing import Callable
from tkinter import Event
from tkinter.ttk import Combobox

class AnalyzeQuantityServicesInterface(Base):

    __attribute_combobox_services = "combobox_services"
    __attribute_combobox_n_dist = "combobox_n_dist"
    __attribute_combobox_group = "combobox_group"
    __attribute_total_services = "total_services"

    def __init__(self, master, theme: dict) -> None:
        super().__init__(master, theme, "Analizar cantidad de servicios")

    def __clean_entries(self):
        getattr(self, self.__attribute_total_services).delete(0, "end")

    def _reset(self) -> None:
        super()._reset()
        self.__clean_entries()

    def clear_results(self) -> None:
        super().clear_results()
        self.__clean_entries()

    def create_combobox_n_dist(self, dists: list):
        if len(dists) > 1: dists.insert(0, "TODOS")
        self.create_combobox(self.fr_row1, self.__attribute_combobox_n_dist, dists, 13)

    def update_combobox_n_dist(self, dists: list) -> None:
        if len(dists) > 1: dists.insert(0, "TODOS")
        combobox_n_dist: Combobox = getattr(self, self.__attribute_combobox_n_dist)
        combobox_n_dist.config(values=dists)
        combobox_n_dist.current(0)

    def set_total_services(self, value: str | int) -> None:
        self.__clean_entries()
        getattr(self, self.__attribute_total_services).insert(0, value)

    def get_current_service(self) -> str:
        return getattr(self, self.__attribute_combobox_services).get()

    def get_current_n_dist(self) -> str:
        return getattr(self, self.__attribute_combobox_n_dist).get()

    def get_current_group(self) -> bool:
        return bool(getattr(self, self.__attribute_combobox_group).current())

    def add_change_event_combobox_services(self, on_service_change: Callable[[Event], None]) -> None:
        getattr(self, self.__attribute_combobox_services).bind("<<ComboboxSelected>>", on_service_change)

    def row1(self) -> None:
        super().row1()
        self.create_combobox(self.fr_row1, self.__attribute_combobox_group, [
            "NO AGRUPAR", "AGRUPAR"
        ], 13)
        self.create_combobox(self.fr_row1, self.__attribute_combobox_services, [
            "PORTATIL", "ESTACIONARIO", "C. UNIDAD"
        ], 13)

    def row3(self) -> None:
        super().row3()
        self.create_entry(self.fr_row3, self.__attribute_total_services, "Total de servicios:")
