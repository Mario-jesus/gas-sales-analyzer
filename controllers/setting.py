# -*- coding: utf-8 -*-
from interfaces import SettingInterface
from models import SettingModel
from models.sale_prices import parse_sale_prices


class SettingController:

    __file_path = None
    interface: SettingInterface
    model: SettingModel
    df = None

    def __init__(self, master, theme: dict, columns: dict, sheet_data: dict, dataframe=None) -> None:
        self.interface = SettingInterface(master, theme)
        self.model = SettingModel(sheet_data, columns, dataframe)
        self.interface.btn_update.config(command=self.update)
        # Establecer los datos del archivo 'setting.conf' en las entradas del GUI
        self.interface.set_sheet_data(sheet_data)
        self.interface.set_entries_data(columns)
        self.interface.set_sale_prices(self.model.get_sale_prices())
        if dataframe is not None:
           self.validate_dataframe() 

    def open(self) -> None:
        self.__file_path = self.model.askopendataframe()
        if self.__file_path is not None:
            self.validate_dataframe()

    def update(self) -> None:
        try:
            sale_prices = parse_sale_prices(self.interface.get_sale_prices())
        except ValueError as error:
            # Nothing is saved until every typed price is valid.
            self.interface.show_error(str(error))
            return
        self.model.update_file(
            self.interface.get_sheet_data(),
            self.interface.get_entries_data(),
            sale_prices
        )
        self.validate_dataframe()

    def destroy(self) -> None:
        self.interface.destroy()

    def validate_dataframe(self) -> None:
        if self.__file_path is not None:
            is_open = self.model.open(self.__file_path)
            self.interface.set_sheet_name_status(is_open)
        self.interface.set_entries_status(self.model.evaluate_dataframe_columns())
        self.df = self.model.get_dataframe()
