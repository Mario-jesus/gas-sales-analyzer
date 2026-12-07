# -*- coding: utf-8 -*-
from pickle import dump, load
from os import path
from .types import SheetDataType, DataFrameType, FileDataType, ThemeLiteralType, FileDataLiteralType


class File:

    __filename = "setting.config"
    __theme: ThemeLiteralType | None = None
    __ciphered_login_data: None = None
    __sale_prices: dict = {}
    __sheet_data: SheetDataType = {'start_header': 7, 'sheet_name': 'Hoja1'}
    __columns: DataFrameType = {
        'nota': '# Nota Entreg.', 'desc_dist': 'Descripción del Distribuidor',
        'precio': 'Precio de Venta', 'venta_f_f': 'Vta. Final a Facturar',
        'coment_v': 'Comentario sobre la Venta', 'desc_tipo_v': 'Descripc. Tipo de Vta.',
        'idfp': 'ID. F.P', 'vls_c': 'Vales de Cortesia', 'vls_d': 'Vales Con Denominación',
        'nombre_cliente': 'Nombre del Cliente', 'forma_p': 'Forma de Pago', 'iva': '% IVA',
        'kilos': 'Kilos', 'litros': 'Litros', 'n_dist': 'No. Dist',
        'descuento': 'Descuento Otorgado', 'no_client': 'No. Cliente', 'id_bom': 'ID. Bom',
        'servicio': 'Tipo de Servicio', 'cilindro': 'Cilindro Portatil'
    }

    def __init__(self) -> None:
        self.__load_file()

    def __load_file(self) -> None:
        if path.exists(self.__filename):
            with open(self.__filename, "rb") as FILE:
                data: FileDataType = load(FILE)
                self.__sheet_data = data.get("sheet_data", self.__sheet_data)
                self.__columns = data.get("columns", self.__columns)
                self.__theme = data.get("theme", self.__theme)
                self.__ciphered_login_data = data.get("ciphered_login_data", self.__ciphered_login_data)
                # Optional; configs saved before sale prices existed do not have it.
                self.__sale_prices = data.get("sale_prices", self.__sale_prices)
        else:
            self.__dump_file()

    def __dump_file(self) -> None:
        with open(self.__filename, "wb") as FILE:
            dump({
                "sheet_data": self.__sheet_data,
                "columns": self.__columns,
                "theme": self.__theme,
                "ciphered_login_data": self.__ciphered_login_data,
                "sale_prices": self.__sale_prices
            }, FILE)

    def get_data(self, key: FileDataLiteralType = None) -> (FileDataType | SheetDataType | DataFrameType | str | None):
        if key is None:
            return {
                "sheet_data": self.__sheet_data,
                "columns": self.__columns,
                "theme": self.__theme,
                "ciphered_login_data": self.__ciphered_login_data,
                "sale_prices": self.__sale_prices
            }
        if key == "sheet_data":
            return self.__sheet_data
        elif key == "columns":
            return self.__columns
        elif key == "theme":
            return self.__theme
        elif key == "ciphered_login_data":
            return self.__ciphered_login_data
        elif key == "sale_prices":
            return self.__sale_prices
        else:
            return None

    def set_data(self, data: FileDataType) -> None:
        for key, value in data.items():
            if key == "sheet_data":
                self.__sheet_data = value
            elif key == "columns":
                self.__columns = value
            elif key == "theme":
                self.__theme = value
            elif key == "ciphered_login_data":
                self.__ciphered_login_data = value
            elif key == "sale_prices":
                self.__sale_prices = value
        self.__dump_file()
