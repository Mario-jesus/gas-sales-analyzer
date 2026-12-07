# -*- coding: utf-8 -*-
from tkinter import filedialog, messagebox
from pandas import read_excel, to_numeric, DataFrame
from os import path
from .types import DataFrameType, SheetDataType
from .file import File
from .sale_prices import load_sale_prices


class SettingModel:

    def __init__(self, sheet_data, columns, dataframe: DataFrame = None) -> None:
        self.__sheet_data: SheetDataType = sheet_data
        self.__cols: DataFrameType = columns
        self.df = dataframe

    def __format_dataframe(self) -> None:
        if not isinstance(self.df, DataFrame): return
        # Fucionar los encabezados
        self.df.columns = [' '.join(map(str, col)) if not str(col[1]).startswith('Unnamed:') else col[0] for col in self.df.columns]
        # Crear la columna de ID (Fila en hoja de calculo)
        self.df.index += self.__sheet_data.get('start_header') + 2
        self.df.index.name = "Fila"
        self.df = self.df.rename_axis("Fila").reset_index()
        # Convertir columna no cliente de int a string
        if self.__cols['no_client'] in self.df.columns and str(self.df[self.__cols['no_client']].dtype) == "float64":
            self.df[self.__cols['no_client']] = self.df[self.__cols['no_client']].fillna(0)
            self.df[self.__cols['no_client']] = self.df[self.__cols['no_client']].astype(int)
            self.df[self.__cols['no_client']] = self.df[self.__cols['no_client']].astype(str)
            self.df[self.__cols['no_client']] = self.df[self.__cols['no_client']].apply(lambda x: x.zfill(7) if len(x) < 7 else x)
        # Convertir columna no de nota de flotante a tipo string
        if self.__cols['nota'] in self.df.columns and str(self.df[self.__cols['nota']].dtype) == "float64":
            self.df[self.__cols['nota']] = self.df[self.__cols['nota']].fillna(0)
            self.df[self.__cols['nota']] = self.df[self.__cols['nota']].astype(int)
            self.df[self.__cols['nota']] = self.df[self.__cols['nota']].astype(str)
            self.df[self.__cols['nota']] = self.df[self.__cols['nota']].apply(lambda x: x.zfill(7) if len(x) < 7 else x)
        # Convertir columna no distribuidor de flotante a tipo string
        if self.__cols["n_dist"] in self.df.columns and str(self.df[self.__cols["n_dist"]].dtype) == "float64":
            self.df[self.__cols["n_dist"]] = self.df[self.__cols["n_dist"]].fillna(0)
            self.df[self.__cols["n_dist"]] = self.df[self.__cols["n_dist"]].astype(int)
            self.df[self.__cols["n_dist"]] = self.df[self.__cols["n_dist"]].astype(str)
        # Establecer los tipos de datos para ciertas columnas
        # Missing columns are reported later by evaluate_dataframe_columns, so only convert the ones present.
        if self.__cols["coment_v"] in self.df.columns:
            self.df[self.__cols["coment_v"]] = self.df[self.__cols["coment_v"]].astype(str)
        if self.__cols["venta_f_f"] in self.df.columns:
            # Text cells (e.g. "PENDIENTE") become empty so comparisons and sums keep working.
            self.df[self.__cols["venta_f_f"]] = to_numeric(self.df[self.__cols["venta_f_f"]], errors="coerce")

    def get_dataframe(self) -> (DataFrame | None):
        return self.df

    def askopendataframe(self) -> (str | None):
        file = filedialog.askopenfilename(title="Abrir", filetypes=(("Archivo de excel", "*.xlsx"), ("Todos los ficheros", "*.*")))
        if isinstance(file, str) and path.exists(file):
            return file

    def open(self, file_path: str) -> bool:
        # Never keep the previous file: if this one cannot be read, there is no data to analyze.
        self.df = None
        if not isinstance(file_path, str) or not path.exists(file_path):
            return False
        try:
            self.df = read_excel(
                file_path, sheet_name=self.__sheet_data.get("sheet_name"),
                header=[self.__sheet_data.get("start_header") - 1, self.__sheet_data.get("start_header")],
            )
        except Exception:
            # Missing sheet, invalid header rows or a file that is not a valid Excel workbook.
            self.df = None
            return False
        self.__format_dataframe()
        return True

    @staticmethod
    def get_sale_prices() -> dict:
        return load_sale_prices()

    def update_file(self, sheet_data: dict, columns_data: dict, sale_prices: dict) -> None:
        File().set_data({"sheet_data": sheet_data, "columns": columns_data, "sale_prices": sale_prices})
        self.__sheet_data = sheet_data
        self.__cols = columns_data
        messagebox.showinfo("Configuración", "La información se ha actualizado correctamente . . .")

    def evaluate_dataframe_columns(self) -> dict[str, bool]:
        df_columns = self.df.columns if isinstance(self.df, DataFrame) else []
        validations = {name: True if column in df_columns else False for name, column in self.__cols.items()}
        if not all(validations.values()):
            self.df = None
        return validations
