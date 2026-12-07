# -*- coding: utf-8 -*-
from .base import Base


class KilosOfSeasonsInterface(Base):

    __attribute_combobox_n_client = "combobox_n_client"
    __attribute_combobox_id_boom = "combobox_id_boom"
    __attribute_combobox_group = "combobox_group"
    __attribute_total_services = "total_services"

    def __init__(self, master, theme: dict) -> None:
        super().__init__(master, theme, "Kilos de estaciones")

    def __clean_entries(self):
        getattr(self, self.__attribute_total_services).delete(0, "end")

    def _reset(self) -> None:
        super()._reset()
        self.__clean_entries()

    def clear_results(self) -> None:
        super().clear_results()
        self.__clean_entries()

    def set_total_services(self, value: str | int) -> None:
        self.__clean_entries()
        getattr(self, self.__attribute_total_services).insert(0, value)

    def get_current_client(self) -> str:
        return getattr(self, self.__attribute_combobox_n_client).get()

    def get_current_id_boom(self) -> str:
        return getattr(self, self.__attribute_combobox_id_boom).get()

    def get_current_group(self) -> bool:
        return bool(getattr(self, self.__attribute_combobox_group).current())

    def row1(self) -> None:
        super().row1()
        self.create_combobox(self.fr_row1, self.__attribute_combobox_group, [
            "NO AGRUPAR", "AGRUPAR"
        ], 13)
        self.create_combobox(self.fr_row1, self.__attribute_combobox_n_client, [
            "TODOS", "0090007", "0071260", "0071261", "0071249", "0014595", "0000002"
        ], 13)
        self.create_combobox(self.fr_row1, self.__attribute_combobox_id_boom, [
            "TODOS", "0F1", "0F2", "006", "409", "565", "704", "743", "805", "821"
        ], 13)

    def row3(self) -> None:
        super().row3()
        self.create_entry(self.fr_row3, self.__attribute_total_services, "Total de servicios:")
