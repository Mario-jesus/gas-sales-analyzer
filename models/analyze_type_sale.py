# -*- coding: utf-8 -*-
from .types import DataFrameType
from pandas import DataFrame


class AnalyzeTypeSaleModel:

    def __init__(self, columns: DataFrameType, dataframe: DataFrame) -> None:
        self._columns = columns
        self.df = dataframe

    def analyze_type_sale(self, current_iva: int, current_type_sale: str):
        # Obtener los nombres de las columnas a utilizar
        (n_dist, desc_tipo_v, c_litros, c_kilos, c_iva, c_precio, c_desc, n_nota, c_vfinal_f, n_client, c_forma_p, c_coment_v, c_servicio, c_desc_dist, c_cilindro) = (self._columns["n_dist"], self._columns["desc_tipo_v"], self._columns["litros"], self._columns["kilos"], self._columns["iva"], self._columns["precio"], self._columns["descuento"], self._columns["nota"], self._columns["venta_f_f"], self._columns["nombre_cliente"], self._columns["forma_p"], self._columns["coment_v"], self._columns["servicio"], self._columns["desc_dist"], self._columns["cilindro"])
        # hacer una copia del data frame y obtener el iva
        df_temp: DataFrame = self.df.copy()
        df_temp[c_coment_v][df_temp[c_coment_v].str.contains("nan", na=False, case=False) == True] = ""
        iva = 8 if current_iva == 0 else 16

        # Filtrar los datos para tener los de un solo distribuidor
        if current_type_sale == "ESTACIONES":
            df = df_temp[((df_temp[c_servicio] == "C. UNIDAD") | (df_temp[c_servicio] == "C. PORTATIL")) & (df_temp[c_iva] == iva)]
        else:
            df = df_temp[(df_temp[c_servicio] == current_type_sale) & (df_temp[c_iva] == iva)]

        # Hecer las operaciones con el df y agregar las nuevas columnas
        if current_type_sale == "PORTATIL":
            df_cal = round(df[c_vfinal_f] / df[c_kilos], 2)
        else:
            df_cal = round(df[c_vfinal_f] / df[c_litros], 2)
        df_diferencia = df[c_precio] - df_cal
        df["OPERACION"] = df_cal
        df["DIFERENCIA"] = df_diferencia

        # Separa los valores con diferencias
        out = df[["Fila", n_nota, c_servicio, c_iva, c_kilos, c_litros, c_vfinal_f, c_precio, "OPERACION", "DIFERENCIA", c_desc, c_cilindro, c_desc_dist, n_client, n_dist, desc_tipo_v, c_forma_p, c_coment_v]][df["DIFERENCIA"] != 0]

        # Retornar los datos
        return out
