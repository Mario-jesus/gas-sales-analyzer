# -*- coding: utf-8 -*-
from .base import Base


class AnalyzePaymentMethodInterface(Base):

    __attribute_summatory = "summatory"
    __attribute_counts = "counts"
    __attribute_billings = "billings"
    __attribute_cmb_payment_method = "cmb_payment_method"
    __attribute_cmb_distribuitors = "cmb_distribuitors"
    __attribute_cmb_group = "cmb_group"
    # (label shown, payment id code); the order here is the order in the combobox.
    __payment_method_options: list[tuple[str, str]] = [
        ("TODO", "TODOS"),
        ("EFECTIVO", "EF"),
        ("DEBITO", "TD"),
        ("CREDITO", "TC"),
        ("TRANSFERENCIA", "TE"),
        ("ANTICIPO", "AA"),
        ("CHEQUE", "CH"),
    ]
    __group_options: list[tuple[str, str | None]] = [
        ("NO AGRUPAR", None),
        ("POR FORMA DE PAGO", "forma_p"),
        ("POR DISTRIBUIDOR", "desc_dist"),
        ("POR DISTRIBUIDOR Y CLIENTE", "desc_dist_client"),
    ]

    def __init__(self, master, theme: dict) -> None:
        super().__init__(master, theme, "Analizar forma de pago", "1000x600")

    def create_combobox_distribuitors(self, dists: list):
        dists.insert(0, "TODOS")
        self.create_combobox(self.fr_row1, self.__attribute_cmb_distribuitors, dists, 25)

    def get_current_payment_method(self) -> str:
        """Payment id code (column "ID. F.P") of the selected option."""
        return self.__payment_method_options[getattr(self, self.__attribute_cmb_payment_method).current()][1]

    def get_current_distribuitor(self) -> str:
        return getattr(self, self.__attribute_cmb_distribuitors).get()

    def get_group_by(self) -> str | None:
        """Model column key to group by, or None to list the rows without grouping."""
        return self.__group_options[getattr(self, self.__attribute_cmb_group).current()][1]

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

    def clear_results(self) -> None:
        super().clear_results()
        self.__clean_entries()

    def row1(self) -> None:
        super().row1()
        self.create_combobox(self.fr_row1, self.__attribute_cmb_group, [label for label, _ in self.__group_options], 26)
        self.create_combobox(self.fr_row1, self.__attribute_cmb_payment_method, [label for label, _ in self.__payment_method_options], 13)

    def row3(self) -> None:
        super().row3()
        self.create_entry(self.fr_row3, self.__attribute_summatory, "Sumatoria de servicios", self_padx=40, child_side="top")
        self.create_entry(self.fr_row3, self.__attribute_counts, "Conteo de servicios", self_padx=40, child_side="top")
        self.create_entry(self.fr_row3, self.__attribute_billings, "Servicios que facturan", self_padx=40, child_side="top")
