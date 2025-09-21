# -*- coding: utf-8 -*-
from .types import DataFrameType
from pandas import DataFrame


class AnalyzeVatModel:

    def __init__(self, columns: DataFrameType, dataframe: DataFrame) -> None:
        self._columns = columns
        self.df = dataframe

    def analyze_vat(self, sale_price: float, current_vat: int):
        # Obtener el nombre de las columnas
        cnota, civa, cprecio, c_desc_dist = self._columns["nota"], self._columns["iva"], self._columns["precio"], self._columns["desc_dist"]
        # Filtrar las columnas donde el precio de venta tenga el iva incorrecto
        result = self.df[["Fila", cnota, c_desc_dist, civa, cprecio]][(self.df[cprecio] == sale_price) & (self.df[civa] != current_vat)]

        return result
