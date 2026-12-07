# -*- coding: utf-8 -*-
from .base import Base, DataFrame, Frame, create_table


class SalesControlInterface(Base):

    __attribute_combobox_type_amount = "combobox_type_amount"
    __attribute_n_dist = "combobox_n_dist"
    __attribute_totalizer_frame = "totalizer_frame"
    __attribute_folio_frame = "folio_frame"
    __attribute_liters = "liters"
    __attribute_kilos = "kilos"
    __attribute_amount = "amount"

    def __init__(self, master, theme: dict) -> None:
        self.__background_color = theme.get("background_color")
        super().__init__(master, theme, "Control diario de ventas", "1230x640")

    def __clean_entries(self):
        getattr(self, self.__attribute_liters).delete(0, "end")
        getattr(self, self.__attribute_kilos).delete(0, "end")
        getattr(self, self.__attribute_amount).delete(0, "end")

    def clear_results(self) -> None:
        super().clear_results()
        self.table1 = create_table(self.fr_table1, DataFrame())
        self.table1.show()
        self.__clean_entries()

    def _reset(self) -> None:
        super()._reset()
        self.table1 = create_table(self.fr_table1, DataFrame())
        self.table1.show()
        getattr(self, self.__attribute_n_dist).delete(0, "end")
        getattr(self, f"initial_{self.__attribute_totalizer_frame}").delete(0, "end")
        getattr(self, f"final_{self.__attribute_totalizer_frame}").delete(0, "end")
        getattr(self, f"initial_{self.__attribute_folio_frame}").delete(0, "end")
        getattr(self, f"final_{self.__attribute_folio_frame}").delete(0, "end")
        self.__clean_entries()

    def get_type_amount(self) -> int:
        return getattr(self, self.__attribute_combobox_type_amount).current()

    def get_n_dist(self) -> str:
        return getattr(self, self.__attribute_n_dist).get()

    def get_current_control(self) -> int:
        return getattr(self, f"cmb_{self.__attribute_totalizer_frame}").current()

    def get_initial_totalizer(self) -> str:
        return getattr(self, f"initial_{self.__attribute_totalizer_frame}").get()

    def get_final_totalizer(self) -> str:
        return getattr(self, f"final_{self.__attribute_totalizer_frame}").get()

    def get_initial_folio(self) -> str:
        return getattr(self, f"initial_{self.__attribute_folio_frame}").get()

    def get_final_folio(self) -> str:
        return getattr(self, f"final_{self.__attribute_folio_frame}").get()

    def showDataFrame(self, dataframes: tuple) -> None:
        super().showDataFrame(dataframes[0])
        self.table1 = create_table(self.fr_table1, dataframes[1])
        self.table1.show()
        self.table1.redraw()

    def set_data_entries(self, data: dict) -> None:
        """
        Parameters
        ----------
        data : dict
        data.liters : float
        data.kilos : float
        data.amount : float
        """
        def _set_data_entry(entry: str, value: float) -> None:
            getattr(self, entry).insert(0, value)
            getattr(self, entry).config(fg="#007700" if -0.1 <= value <= 0.1 else "#FF0000")

        self.__clean_entries()
        _set_data_entry(self.__attribute_liters, data.get("liters"))
        _set_data_entry(self.__attribute_kilos, data.get("kilos"))
        _set_data_entry(self.__attribute_amount, data.get("amount"))

    def row1(self) -> None:
        super().row1()
        self.create_combobox(self.fr_row1, self.__attribute_combobox_type_amount, ["Extraer importe", "Extraer todo"], 15)
        self.create_entry(self.fr_row1, self.__attribute_n_dist, "No. Dist:")
        self.create_sale_control_frame(self.fr_row1, self.__attribute_totalizer_frame, "ridge", options=["General", "Control al 8", "Control al 16"])
        self.create_sale_control_frame(self.fr_row1, self.__attribute_folio_frame, "groove", title="Folios")

    def row2(self):
        super().row2()
        self.fr_table1 = Frame(self.display, bg=self.__background_color)
        self.fr_table1.pack(fill="both", expand=True, padx=10, side="left")
        self.table1 = create_table(self.fr_table1, DataFrame())
        self.table1.show()

    def row3(self) -> None:
        super().row3()
        self.create_entry(self.fr_row3, self.__attribute_liters, "Litros", child_side="top")
        self.create_entry(self.fr_row3, self.__attribute_kilos, "Kilos", child_side="top")
        self.create_entry(self.fr_row3, self.__attribute_amount, "Importes", child_side="top")
