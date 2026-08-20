# -*- coding: utf-8 -*-
from .types import DataFrameType
from pandas import DataFrame

class AnalyzeInvoicesModel:

    _columns: DataFrameType

    def __init__(self, columns, dataframe: DataFrame) -> None:
        self._columns = columns
        self.df = dataframe

    def analyze_invoices(self, current_invoice: int):
        c_nota, c_vfinal_f, c_coment_v, n_client, desc_tipo_v, c_forma_p, n_dist = self._columns["nota"], self._columns["venta_f_f"], self._columns["coment_v"], self._columns["nombre_cliente"], self._columns["desc_tipo_v"], self._columns["forma_p"], self._columns["n_dist"]
        if current_invoice == 0:
            out = self.df[["Fila", c_nota, n_dist, n_client, c_vfinal_f, desc_tipo_v, c_forma_p, c_coment_v]][
                (
                    (
                        (self.df[c_coment_v].str.contains("FACTURA", na=False, case=False) == True) |
                        (self.df[c_coment_v].str.contains("(?<![A-Z])FACT(?![A-Z])", na=False, case=False) == True)
                    ) & ~(
                        (self.df[c_coment_v].str.contains("NO FACTURA", na=False, case=False) == True) |
                        (self.df[c_coment_v].str.contains("NO FACT(?![A-Z])", na=False, case=False) == True)
                    )
                ) & (self.df[c_vfinal_f] >= 2000) & (
                    (self.df[desc_tipo_v] == "CONTADO") & (self.df[c_forma_p] == "EFECTIVO") |
                    (self.df[desc_tipo_v] == "CREDITO")
                )
            ]
        else:
            out = self.df[["Fila", c_nota, n_dist, n_client, c_vfinal_f, desc_tipo_v, c_forma_p, c_coment_v]][
                ((self.df[c_coment_v].str.contains("NO FACTURA", na=False, case=False) == True) |
                (self.df[c_coment_v].str.contains("NO FACT(?![A-Z])", na=False, case=False) == True)) &
                (self.df[c_vfinal_f] >= 2000) & (self.df[desc_tipo_v] == "CONTADO") & (self.df[c_forma_p] == "EFECTIVO")]

        return out
