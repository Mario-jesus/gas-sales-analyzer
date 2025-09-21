# -*- coding: utf-8 -*-
from .base import Base


class AnalyzePaymentMethodInterface(Base):

    __attribute_summatory = "summatory"
    __attribute_counts = "counts"
    __attribute_billings = "billings"
    __attribute_cmb_payment_method = "cmb_payment_method"
    __attribute_cmb_distribuitors = "cmb_distribuitors"
    __attribute_cmb_group = "cmb_group"

    def __init__(self, master, theme: dict) -> None:
        super().__init__(master, theme, "Analizar forma de pago", "1000x600")

    def create_combobox_distribuitors(self, dists: list):
        dists.insert(0, "TODOS")
        self.create_combobox(self.fr_row1, self.__attribute_cmb_distribuitors, dists, 25)

    def get_current_payment_method(self) -> str:
        options = ["TODOS", "EF", "TC", "TD", "TE", "CH", "AA"]
        cmb = getattr(self, self.__attribute_cmb_payment_method).current()
        return options[cmb]

    def get_current_distribuitor(self) -> str:
        return getattr(self, self.__attribute_cmb_distribuitors).get()

    def get_is_group(self) -> bool:
        return bool(getattr(self, self.__attribute_cmb_group).current())

    def set_data_entries(self, data: dict) -> None:
        """
        Parameters
        ----------
        data : dict
        data.summatory : str
        data.counts : str
        data.billings : str
        """
        self.__clean_entries()
        getattr(self, self.__attribute_summatory).insert(0, data.get("summatory"))
        getattr(self, self.__attribute_counts).insert(0, data.get("counts"))
        getattr(self, self.__attribute_billings).insert(0, data.get("billings"))

    def __clean_entries(self):
        getattr(self, self.__attribute_summatory).delete(0, "end")
        getattr(self, self.__attribute_counts).delete(0, "end")
        getattr(self, self.__attribute_billings).delete(0, "end")

    def _reset(self) -> None:
        super()._reset()
        self.__clean_entries()

    def row1(self) -> None:
        super().row1()
        self.create_combobox(self.fr_row1, self.__attribute_cmb_group, ["NO AGRUPAR", "AGRUPAR"], 13)
        self.create_combobox(self.fr_row1, self.__attribute_cmb_payment_method, ["TODO", "EFECTIVO", "CREDITO", "DEBITO", "TRANSFERENCIA", "CHEQUE", "ANTICIPO"], 13)

    def row3(self) -> None:
        super().row3()
        self.create_entry(self.fr_row3, self.__attribute_summatory, "Sumatoria de servicios", self_padx=40, child_side="top")
        self.create_entry(self.fr_row3, self.__attribute_counts, "Conteo de servicios", self_padx=40, child_side="top")
        self.create_entry(self.fr_row3, self.__attribute_billings, "Servicios que facturan", self_padx=40, child_side="top")
