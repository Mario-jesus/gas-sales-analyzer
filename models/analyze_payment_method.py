# -*- coding: utf-8 -*-
from pandas import DataFrame, pivot_table
from numpy import nan
from .types import DataFrameType


class AnalyzePaymentMethodModel:

    __filtered_df: DataFrame | None = None

    def __init__(self, columns, dataframe) -> None:
        self.__cols: DataFrameType = columns
        self.df: DataFrame = dataframe
        self.__create_invoice_column()

    def __create_invoice_column(self) -> None:
        if not isinstance(self.df, DataFrame): return
        self.df['Factura'] = nan
        self.df['Factura'][(
            (
                (self.df[self.__cols['coment_v']].str.contains("FACTURA", na=False, case=False) == True) |
                (self.df[self.__cols['coment_v']].str.contains("(?<![A-Z])FACT(?![A-Z])", na=False, case=False) == True)
            ) &
            (
                (self.df[self.__cols['coment_v']].str.contains("NO FACTURA", na=False, case=False) != True) |
                (self.df[self.__cols['coment_v']].str.contains("NO FACT(?![A-Z])", na=False, case=False) != True)
            )
        )] = "FACTURA"
        self.df['Factura'][self.df['Factura'].isnull() == True] = "NO"

    def __set_filtered_dataframe(self, idfp: str, dist: str) -> None:
        dataframe = self.df[
            [
                'Fila', self.__cols['nota'], self.__cols['nombre_cliente'],
                self.__cols['forma_p'], self.__cols['idfp'], self.__cols['venta_f_f'],
                self.__cols['desc_tipo_v'], self.__cols['desc_dist'],
                'Factura'
            ]
        ][
            (self.df[self.__cols['idfp']].isnull() != True) &
            (self.df[self.__cols['n_dist']].isnull() != True)
        ]
        if dist == "TODOS" and idfp == "TODOS":
            pass
        elif dist == "TODOS":
            dataframe = dataframe[self.df[self.__cols['idfp']] == idfp]
        elif idfp == "TODOS":
            dataframe = dataframe[self.df[self.__cols['desc_dist']] == dist]
        else:
            dataframe = dataframe[
                (self.df[self.__cols['idfp']] == idfp) &
                (self.df[self.__cols['desc_dist']] == dist)
            ]
        self.__filtered_df = dataframe

    def _payment_method_data(self) -> tuple[DataFrame, dict[str, int | float]]:
        if self.__filtered_df is None:
            self.__set_filtered_dataframe("TODOS", "TODOS")
        sum: float = round(self.__filtered_df[self.__cols['venta_f_f']].sum(), 2)
        cnts: int = self.__filtered_df['Fila'].count()
        bill: int = self.__filtered_df['Factura'][self.__filtered_df['Factura'] == 'FACTURA'].count()
        return (self.__filtered_df, {'summatory': sum, 'counts': cnts, 'billings': bill})

    def _grouped_payment_method_data(self) -> tuple[DataFrame, dict[str, int | float]]:
        if self.__filtered_df is None:
            self.__set_filtered_dataframe("TODOS", "TODOS")
        out: DataFrame = pivot_table(
            data=self.__filtered_df,
            index=[self.__cols['forma_p']],
            values=[self.__cols['venta_f_f']],
            aggfunc=['sum', 'count']
        ).reset_index()
        out.columns = ['Forma de pago', 'Sumatoria', 'Conteos']
        fac = self.__filtered_df[
            self.__filtered_df["Factura"] == "FACTURA"
        ].groupby(
            self.__cols['forma_p']
        )["Factura"].count().reset_index()
        out["Facturan"] = nan
        for fp in out["Forma de pago"].to_list():
            out["Facturan"][out["Forma de pago"] == fp] = fac["Factura"][fac[self.__cols['forma_p']] == fp]
        out = out.fillna(0)
        out["Facturan"] = out["Facturan"].astype(int)
        sum: float = round(out["Sumatoria"].sum(), 2)
        cnts: int = out["Conteos"].sum()
        bill: int = out["Facturan"].sum()
        return (out, {"summatory": sum, "counts": cnts, "billings": bill})

    def get_list_dist(self) -> list[str]:
        return self.df[self.__cols['desc_dist']].dropna().unique().tolist()

    def analyze_paymentmethod(self, idfp: str, dist: str, group: bool) -> tuple[DataFrame, dict[str, int | float]]:
        self.__set_filtered_dataframe(idfp, dist)
        return self._grouped_payment_method_data() if group else self._payment_method_data()
