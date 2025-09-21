# -*- coding: utf-8 -*-
from interfaces import SettingInterface
from models import SettingModel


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
        if dataframe is not None:
           self.validate_dataframe() 

    def open(self) -> None:
        self.__file_path = self.model.askopendataframe()
        if self.__file_path is not None:
            self.validate_dataframe()

    def update(self) -> None:
        self.model.update_file(
            self.interface.get_sheet_data(),
            self.interface.get_entries_data()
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
